"""Replay trusted, frozen observation pairs. Public diagnostic imports have no write path here."""

import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from .backfill import FIRST, END
from .handoff import VERSION
from .primary import REGISTER
from .history import DAY, digest
from .validation_replay import replay
from .validation_stats import START, SCENARIOS

INBOX = Path("/observations")


def frozen(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    db.execute("pragma query_only=ON")
    return db


def manifest(root=INBOX):
    path = root/"manifest.json"
    if not path.exists():
        return None
    data = json.loads(path.read_bytes())
    if (data["version"] != VERSION or data["scope"] != "USDC-observed-books"
            or type(data["first"]) is not int or type(data["end"]) is not int
            or not FIRST <= data["first"] < data["end"] <= END
            or data["end"] > START or data["timing"] != "observed"
            or data["rules"] != "point-in-time" or data["released"] is not True):
        raise ValueError("archive scope")
    for name in ("history", "research"):
        file = root/(name+".sqlite")
        if file.is_symlink() or Path(str(file)+"-wal").exists():
            raise ValueError("mutable observation source")
        data[name+"_identity"] = (file.stat().st_size, file.stat().st_mtime_ns)
    return data


def prepare(db, spec, root=INBOX):
    if not spec:
        return None
    key = digest(spec)
    existing = db.execute("select day,cursor,states from checkpoint where study=?", (key,)).fetchone()
    day, cursor, encoded = existing or (spec["first"], 0, "[]")
    states = {(a,r,k): s for a,r,k,s in json.loads(encoded)}
    if day == spec["end"]:
        return key
    for name in ("history","research"):
        with (root/(name+".sqlite")).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != spec[name]:
                raise ValueError("archive checksum")
    with closing(frozen(root/"history.sqlite")) as h, closing(frozen(root/"research.sqlite")) as r:
        for src in (h, r):
            src.execute("pragma trusted_schema=off")
            bounds = src.execute("select min(slot),max(slot) from books").fetchone()
            if bounds[0] is None or bounds[0] < FIRST*8640 or bounds[1] >= END*8640:
                raise ValueError("archive range")
        if h.execute("select count(*) from entries where signal is null").fetchone()[0]:
            raise ValueError("orphan fill")
        if not r.execute("select 1 from experiments where stamp<=? and id=?",
                         (spec["first"]*DAY,digest(REGISTER))).fetchone():
            raise ValueError("unregistered archive")
        while day < spec["end"]:
            rows, cursor = replay(h, r, day, states, cursor)
            for (account,rule), row in rows.items():
                if rule == "B" and (spec.get("roster_size") != 100 or
                                    type(spec.get("roster_known")) is not int or
                                    spec.get("roster_known", day*DAY+1) > spec["first"]*DAY):
                    row["verified"] = False
                row["flat"] = all(not (s["ledger"]["positions"] or s["pending"] or s["carry"])
                                  for s in (states[account,rule,k] for k in SCENARIOS))
            encoded = json.dumps([[*k, v] for k,v in states.items()], allow_nan=False)
            with db:
                db.executemany("insert into daily values(?,?,?,?,?)", [
                    (key,day,a,rule,json.dumps(row,allow_nan=False)) for (a,rule),row in rows.items()])
                db.execute("insert or replace into checkpoint values(?,?,?,?)", (key,day+1,cursor,encoded))
            day += 1
    if manifest(root) != spec:
        raise ValueError("archive changed")
    return key


def merge(db, key, scopes):
    """Join distinct chronological samples only across a flat boundary."""
    info = {k: dict(credited=0, status="no observation archive") for k in scopes}
    if not key:
        return info
    for (account,rule), current in scopes.items():
        days = [json.loads(row[0]) for row in db.execute(
            "select body from daily where study=? and account=? and rule=? order by day",
            (key,account,rule))]
        first = next((i for i,d in enumerate(days) if not d["warmup"]), len(days))
        days = days[first:]
        if not days or not days[-1]["flat"] or any(not r["verified"] or not r["causal"] for r in days):
            info[account,rule]["status"] = "incomplete observation archive"
            continue
        if (days[0]["day"] < FIRST or days[-1]["day"] >= END or
                days[-1]["day"] >= (current[0]["day"] if current else START) or
                any(b["day"] != a["day"]+1 for a,b in zip(days,days[1:]))):
            raise ValueError("overlap or gap")
        scopes[account,rule] = days + current
        info[account,rule] = dict(credited=len(days),status="observed development only",
                                 first=days[0]["day"],end=days[-1]["day"]+1)
    return info
