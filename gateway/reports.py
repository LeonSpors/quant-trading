"""Format shared by the read-only gateway and the scheduled result collector."""

import hashlib
import json
import math
from pathlib import Path

RULES = ("Flexibel", "Wallet-Limit", "DD-Bremse", "Bestätigung 2×")
DAY = 86400000
START = 1763424000000
MAX_REPORT = 262144


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read_json(path: Path):
    check(not path.is_symlink() and path.is_file(), "report file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_REPORT + 1)
    check(len(raw) <= MAX_REPORT, "report size")
    return json.loads(raw)


def pack(value):
    payload = json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":"))
    return dict(payload=payload, sha256=hashlib.sha256(payload.encode()).hexdigest())


def unpack(envelope):
    check(
        set(envelope) == {"payload", "sha256"} and isinstance(envelope["payload"], str),
        "report envelope",
    )
    check(
        hashlib.sha256(envelope["payload"].encode()).hexdigest() == envelope["sha256"],
        "report checksum",
    )
    return json.loads(envelope["payload"])


def validated(batch):
    check(set(batch) == {"dashboard", "summary"}, "batch")
    paper = unpack(batch["dashboard"])
    report = batch["summary"]
    check(
        set(report)
        == {
            "checked",
            "start",
            "days",
            "fills",
            "paperDays",
            "forward",
            "archive",
            "extra",
            "walk",
            "sourceHash",
            "paperHash",
        },
        "summary fields",
    )
    check(
        report["start"] == START
        and report["days"] == 392
        and report["paperDays"] == paper["days"]
        and 1 <= paper["days"] <= 365,
        "period",
    )
    check(report["paperHash"] == batch["dashboard"]["sha256"], "mixed reports")
    for field in ("paperHash", "sourceHash"):
        h = report[field]
        check(
            isinstance(h, str)
            and len(h) == 64
            and all(c in "0123456789abcdef" for c in h),
            "digest",
        )
    for key in ("checked", "fills"):
        check(type(report[key]) is int and report[key] > 0, key)
    check(len(report["forward"]) == 2, "studies")
    for study in report["forward"]:
        check(
            set(study) == {"start", "end", "days"}
            and all(type(v) is int for v in study.values()),
            "forward fields",
        )
        check(
            0 <= study["days"] <= 30 and study["end"] - study["start"] == 30 * DAY,
            "forward period",
        )
    check(type(report["walk"]) is int and 0 <= report["walk"] <= 9, "windows")
    for key in ("archive", "extra"):
        check(set(report[key]) == set(RULES), "rule list")
        for r in report[key].values():
            check(
                set(r) == {"net", "closeDD", "trades", "gaps", "scaled"}, "row fields"
            )
            check(
                all(
                    type(r[k]) is int and r[k] >= 0
                    for k in ("trades", "gaps", "scaled")
                ),
                "counts",
            )
            check(
                all(
                    type(r[k]) in (int, float) and math.isfinite(r[k])
                    for k in ("net", "closeDD")
                )
                and 0 <= r["closeDD"] <= 1,
                "metrics",
            )
    return report
