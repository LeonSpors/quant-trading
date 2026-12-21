"""Trusted validation outputs and durable, account-specific paper intents."""

import hashlib
import json
import math
import os
import re
import tempfile
from pathlib import Path

from .execution import ACCOUNTS
from .history import digest
from .lifecycle import checks, advance
from .primary import REGISTER

DIRECTORY = Path("/validation")
MOUNT = ("validation", "/srv/quant/live/paper-validation", str(DIRECTORY), True)
RULES = {r["id"]: r for r in REGISTER["variants"]}
STAGES = ("RESEARCH", "BACKTEST", "VALIDATION")


def version():
    h = hashlib.sha256()
    for name in ("primaries.json", "history_plan.json", "primary.py", "research.py", "execution.py",
                 "history.py", "paper.py", "handoff.py", "lifecycle.py"):
        h.update(Path(__file__).with_name(name).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


VERSION = version()


def approved(evidence, rule=None):
    if not isinstance(evidence, dict):
        return False
    for stage in STAGES:
        for check in checks(stage, rule):
            x = evidence.get(check.key)
            if type(check.limit) is bool:
                if x is not True:
                    return False
            elif type(x) not in (float, int) or not -1e100 < x < 1e100 or not math.isfinite(x):
                return False
            elif check.key in ("days", "trades", "variants_declared", "min_market_closures") and type(x) is not int:
                return False
            elif check.key in ("positive_years", "largest_symbol_share", "neighbours_positive",
                               "prob_drawdown_within_limit") or check.key.endswith("_probability"):
                if not 0 <= x <= 1:
                    return False
            elif check.key == "max_drawdown" and x > 0:
                return False
            if rule in ("A", "C") and check.key == "largest_symbol_share" and x < .5:
                return False
        if advance(stage, evidence, rule) == stage:
            return False
    return True


def path_for(root, account, rule):
    if account not in ACCOUNTS or rule not in RULES:
        raise ValueError("unregistered validation scope")
    return root / (account.replace("/", "-") + "-" + rule + ".json")


def finish_validation(root, report):
    """Validator output hook. Replace even a prior success on a failed rerun."""
    dest = path_for(root, report["account"], report["rule"])
    report = dict(report)
    if "stage_reached" not in report:
        report["stage_reached"] = "PAPER" if approved(report.get("evidence"), report["rule"]) else "VALIDATION"
    with tempfile.NamedTemporaryFile(dir=root, mode="w", delete=False) as f:
        try:
            data = json.dumps(report, allow_nan=False, sort_keys=True)
        except (TypeError, ValueError):
            data = "{}"
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.chmod(f.name, 0o644)
    os.replace(f.name, dest)


def validation_scope(report):
    evidence = report["evidence"]
    archive = report.get("archive", {})
    historical = archive.get("credited", 0)
    if not historical:
        return report["scope"] == "USDC-observed-books" and not evidence.get("development_days")
    days = evidence["days"]
    split = days*7//10
    valid = report["validation"]
    if (type(days) is not int or type(historical) is not int or not 0 < historical <= split
            or evidence["development_days"] != historical or evidence["unseen_days"] != days-historical
            or valid["days"] != days-split or not 0 < valid["net"] < math.inf
            or "paper_days" in evidence):
        return False
    if archive["status"] == "daily development model":
        return (report["scope"] == "USDC-daily-development" and report["rule"] in ("A","C")
                and archive["halted_days"] == 0 and 0 < archive["registered"] <= report["completed"])
    return report["scope"] == "USDC-observed-books" and archive["status"] == "observed development only"


def validations(stamp, root=DIRECTORY):
    results = {}
    for account in ACCOUNTS:
        for rule in RULES:
            try:
                raw = path_for(root, account, rule).read_bytes()
                report = json.loads(raw)
                if (report["account"] == account and report["rule"] == rule
                        and report["version"] == VERSION and report["stage_reached"] == "PAPER"
                        and validation_scope(report)
                        and re.fullmatch("[0-9a-f]{64}", report["dataset"])
                        and type(report["completed"]) is int and type(report["expires"]) is int
                        and 0 < report["completed"] <= stamp < report["expires"]
                        and approved(report["evidence"], rule)):
                    results[account, rule] = (hashlib.sha256(raw).hexdigest(), report["completed"])
            except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
                continue
    return results


def enqueue(db, grants, account, rule, stream, signal, confirmed, target, reference,
            event=None, receipt=None, source=None, rates=()):
    grant = grants.get((account, rule))
    if not grant or target is None or confirmed < grant[1]:
        return
    request = dict(account=account, rule=rule, stream=stream, signal=signal,
                   confirmed=confirmed, target=str(target), reference=str(reference),
                   event=confirmed if event is None else event,
                   receipt=confirmed if receipt is None else receipt,
                   source=source, rates=rates, validation=grant[0])
    db.execute("insert or ignore into outbox values(?,?,?)",
               (digest(account, rule, stream, signal), confirmed, json.dumps(request, allow_nan=False)))
