"""UTC validation service. The sole writer of the private paper report directory."""

import json
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

from .execution import ACCOUNTS
from .handoff import DIRECTORY, RULES, VERSION, finish_validation, path_for
from .history import DAY, digest, reader
from .validation_replay import replay
from .validation_stats import PLAN, START, SCENARIOS, VARIANTS, evaluate, sharpe
from .workload import deployment
from .archive_replay import manifest, prepare, merge

GRACE = 15 * 60000
METHOD = digest(PLAN, *[Path(__file__).with_name(name).read_text(encoding="utf-8")
                        for name in ("validator.py", "validation_stats.py", "validation_replay.py",
                                     "archive_replay.py", "history_plan.json")])
STUDY = digest(VERSION, METHOD)
SCOPES = [(a, r) for a in ACCOUNTS for r in RULES]


def store(path):
    db = sqlite3.connect(path)
    db.execute("pragma journal_mode=WAL")
    db.executescript("""
        create table if not exists daily(study text,day integer,account text,rule text,
            body text,primary key(study,day,account,rule));
        create table if not exists checkpoint(study text primary key,day integer,cursor integer,states text);
        create table if not exists reports(study text,cutoff integer,account text,rule text,
            body text, primary key(study,cutoff,account,rule));
    """)
    return db


def accumulate(db, history, research, cutoff):
    checkpoint = db.execute("select day,cursor,states from checkpoint where study=?", (STUDY,)).fetchone()
    day, cursor, encoded = checkpoint or (START, 0, "[]")
    states = {(a, r, k): s for a, r, k, s in json.loads(encoded)}
    if day > cutoff or cutoff - day > 34:
        raise ValueError("history outside retention or clock regression")
    while day < cutoff:
        rows, cursor = replay(history, research, day, states, cursor)
        if set(rows) != set(SCOPES):
            raise ValueError("partial replay")
        encoded = json.dumps([[*key, value] for key, value in states.items()], allow_nan=False)
        with db:
            db.executemany("insert into daily values(?,?,?,?,?)", [
                (STUDY, day, a, r, json.dumps(row, allow_nan=False)) for (a, r), row in rows.items()])
            db.execute("insert or replace into checkpoint values(?,?,?,?)", (STUDY, day+1, cursor, encoded))
        day += 1


def trial_population(history):
    previous = Path(__file__).with_name("registry.jsonl")
    trials = []
    for line in previous.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("role") == "base" and row.get("event") == "variant":
            trials.append(row["metrics"]["sharpe"])
    for rows in history.values():
        for variant in VARIANTS:
            ratio = sharpe([r[variant]["net"] for r in rows])
            if rows:
                trials.append(ratio if ratio is not None else 0.0)
    return trials


def generate(db, cutoff, stamp, archive_key=None):
    history = {key: [] for key in SCOPES}
    for a, r, body in db.execute("select account,rule,body from daily where study=? and day<? order by day",
                                  (STUDY, cutoff)):
        row = json.loads(body)
        if row["day"] != START + len(history[a, r]):
            raise ValueError("non-contiguous evidence")
        history[a, r].append(row)
    if any(len(rows) != cutoff-START for rows in history.values()):
        raise ValueError("missing daily evidence")
    for key, rows in history.items():
        # A needs both daily closes. C needs a full trailing funding window.
        # Exclude only the initial warm-up. Subsequent holes remain failures.
        if key[1] in ("A", "C"):
            first = next((i for i, row in enumerate(rows)
                          if not row.get("warmup") and row["decisions"] > 0), len(rows))
            history[key] = rows[first:]
    warmup = {key: cutoff-START-len(rows) for key,rows in history.items()}
    provenance = merge(db, archive_key, history)
    trials = trial_population(history)
    reports = {}
    for (account, rule), rows in history.items():
        stats = evaluate(rule, rows, trials)
        reports[account, rule] = dict(
            account=account, rule=rule, version=VERSION, method=METHOD,
            scope="USDC-observed-books", completed=stamp, expires=(cutoff+1)*DAY + GRACE + 3600000,
            dataset=digest(STUDY, account, rule, archive_key, rows),
            start_day=rows[0]["day"] if rows else cutoff, end_exclusive=cutoff,
            archive=provenance[account,rule], current_start=START+warmup[account,rule],
            warmup_days=warmup[account,rule],
            scenarios_declared=SCENARIOS, planned_trials=len(SCOPES)*len(SCENARIOS),
            verified_days=sum(r["verified"] for r in rows),
            decisions=sum(r["decisions"] for r in rows),
            minimum_coverage=min((r["coverage"] for r in rows), default=None), **stats)
    with db:
        db.executemany("insert into reports values(?,?,?,?,?)", [
            (digest(STUDY, archive_key), cutoff, a, r, json.dumps(report, allow_nan=False))
            for (a, r), report in reports.items()])
    return reports


def refresh(db, history, research, stamp, root=DIRECTORY):
    cutoff = max(START, (stamp-GRACE)//DAY)
    archive_key = prepare(db, manifest())
    reports = {(a, r): json.loads(body) for a, r, body in db.execute(
        "select account,rule,body from reports where study=? and cutoff=?", (digest(STUDY, archive_key), cutoff))}
    if set(reports) != set(SCOPES):
        accumulate(db, history, research, cutoff)
        reports = generate(db, cutoff, stamp, archive_key)
    for (a, r), report in reports.items():
        path = path_for(root, a, r)
        if not path.exists() or path.read_bytes() != json.dumps(report, sort_keys=True).encode():
            finish_validation(root, report)
    return reports


def withdraw(root, stamp):
    for account, rule in SCOPES:
        finish_validation(root, dict(account=account, rule=rule, version=VERSION, method=METHOD,
            scope="USDC-observed-books", completed=stamp, expires=stamp, stage_reached="BACKTEST",
            evidence={}, error="validation unavailable"))


def main():
    while True:
        stamp = time.time_ns() // 1000000
        try:
            with closing(store("/data/validation.sqlite")) as db, \
                 closing(reader("/history/history.sqlite")) as history, \
                 closing(reader("/research/research.sqlite")) as research:
                refresh(db, history, research, stamp)
            Path("/tmp/heartbeat").touch()
        except Exception as exc:
            print("validation unavailable", type(exc).__name__, flush=True)
            withdraw(DIRECTORY, stamp)
        time.sleep(20)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        obj = deployment("validation", "quantcore.validator", *sys.argv[1:], [
            ("observations", "/srv/quant/live/observations", "/observations", True),
            ("history", "/srv/quant/live/paper-history", "/history", True),
            ("research", "/srv/quant/live/paper-rules", "/research", True),
            ("state", "/srv/quant/live/validation", "/data", False),
            ("reports", "/srv/quant/live/paper-validation", "/validation", False),
        ])
        worker = obj["spec"]["template"]["spec"]["containers"][0]
        worker["resources"]["limits"]["memory"] = "1Gi"
        worker["readinessProbe"]["exec"]["command"][-1] = (
            "import os,time; assert time.time()-os.stat('/tmp/heartbeat').st_mtime<1800")
        print(json.dumps(obj))
    else:
        main()
