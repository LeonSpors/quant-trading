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
from .archive_replay import manifest, prepare, merge, register
from .development_sources import CACHE, VENUES, inputs, streams
from .development import windows, simulate

GRACE = 15 * 60000
METHOD = digest(PLAN, *[Path(__file__).with_name(name).read_text(encoding="utf-8")
                        for name in ("validator.py", "validation_stats.py", "validation_replay.py",
                                     "archive_replay.py", "history_plan.json", "DEVELOPMENT.md",
                                     "development.py", "development_sources.py")])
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


def credit(history, provenance, markets, registration):
    for venue in VENUES:
        for rule in ("A", "C"):
            prepared = windows(markets, venue, rule)
            for account in ACCOUNTS:
                if not account.startswith(venue+"/"):
                    continue
                key = account, rule
                if provenance[key]["credited"] or not prepared[0]:
                    continue
                rows = simulate(markets, account, rule, prepared)
                current = history[key]
                if rows[-1]["day"] >= (current[0]["day"] if current else START):
                    raise ValueError("overlapping history")
                if not registration or not rows[-1]["flat"]:
                    raise ValueError("unregistered or open boundary")
                history[key] = rows + current
                provenance[key] = dict(status="daily development model", credited=len(rows),
                    first=rows[0]["day"], end=rows[-1]["day"]+1, registered=registration,
                    gaps=rows[-1]["day"]+1-rows[0]["day"]-len(rows),
                    halted_days=sum(r["base"]["halted"] for r in rows),
                    samples=sum(markets[s][3] for s in streams(venue)
                                if rule == "C" or not s.endswith("/spot")))


def generate(db, cutoff, stamp, archive_key=None, markets=None, experiment=None, registration=None):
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
    if markets:
        credit(history, provenance, markets, registration)
    trials = trial_population(history)
    reports = {}
    for (account, rule), rows in history.items():
        stats = evaluate(rule, rows, trials, provenance[account,rule]["credited"])
        modeled = provenance[account,rule]["status"] == "daily development model"
        reports[account, rule] = dict(
            account=account, rule=rule, version=VERSION, method=METHOD,
            scope="USDC-daily-development" if modeled else "USDC-observed-books",
            completed=stamp, expires=(cutoff+1)*DAY + GRACE + 3600000,
            dataset=digest(STUDY, account, rule, experiment, rows),
            start_day=rows[0]["day"] if rows else cutoff, end_exclusive=cutoff,
            archive=provenance[account,rule], current_start=START+warmup[account,rule],
            warmup_days=warmup[account,rule],
            scenarios_declared=SCENARIOS, planned_trials=len(SCOPES)*len(SCENARIOS),
            verified_days=sum(r["verified"] for r in rows),
            decisions=sum(r["decisions"] for r in rows),
            minimum_coverage=min((r["coverage"] for r in rows), default=None), **stats)
    with db:
        db.executemany("insert into reports values(?,?,?,?,?)", [
            (digest(STUDY, experiment), cutoff, a, r, json.dumps(report, allow_nan=False))
            for (a, r), report in reports.items()])
    return reports


def refresh(db, history, research, stamp, root=DIRECTORY, markets=None):
    cutoff = max(START, (stamp-GRACE)//DAY)
    archive_key = prepare(db, manifest(), method=STUDY)
    experiment = digest(STUDY, archive_key, markets)
    registration = register(db, experiment)
    reports = {(a, r): json.loads(body) for a, r, body in db.execute(
        "select account,rule,body from reports where study=? and cutoff=?", (digest(STUDY, experiment), cutoff))}
    if set(reports) != set(SCOPES):
        accumulate(db, history, research, cutoff)
        reports = generate(db, cutoff, max(stamp, registration), archive_key, markets, experiment, registration)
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
                refresh(db, history, research, stamp, markets=inputs(Path("/development"), CACHE))
            Path("/tmp/heartbeat").touch()
        except Exception as exc:
            print("validation unavailable", type(exc).__name__, flush=True)
            withdraw(DIRECTORY, stamp)
        time.sleep(20)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        obj = deployment("validation", "quantcore.validator", *sys.argv[1:], [
            ("development", "/srv/quant/live/development", "/development", True),
            ("archive", "/srv/quant/live/market-archive", "/archive", True),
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
