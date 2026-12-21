"""Replay trusted, frozen observation pairs. Public diagnostic imports have no write path here."""

import hashlib
import json
import sqlite3
import time
from contextlib import closing
from collections import defaultdict, deque
from pathlib import Path

from .backfill import FIRST, END
from .handoff import VERSION
from .primary import REGISTER, B, wallet
from .execution import ACCOUNTS, quote
from .research import groups_at, selection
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


def register(db, key):
    """Commit a real experiment timestamp before any result is computed."""
    with db:
        db.execute("""create table if not exists registrations(
            id text primary key, registered integer, definition text)""")
        db.execute("insert or ignore into registrations values(?,?,?)",
                   (key, time.time_ns()//1000000, digest(REGISTER)))
    stamp, identity = db.execute("select registered,definition from registrations where id=?",
                                 (key,)).fetchone()
    if identity != digest(REGISTER) or not 0 < stamp <= time.time_ns()//1000000:
        raise ValueError("experiment identity")
    return stamp


def roster_valid(h, spec):
    roster = spec.get("roster")
    if (not isinstance(roster, list) or len(roster) != 100
            or not all(isinstance(s, str) and s for s in roster) or len(set(roster)) != 100
            or spec.get("roster_size") != 100 or type(spec.get("roster_known")) is not int
            or not 0 < spec["roster_known"] <= spec["first"]*DAY):
        return False
    sources = set(roster)
    if any(s not in sources for s, in h.execute("select distinct source from signals union select source from rounds")):
        return False
    return not h.execute("""select 1 from signals where receipt is null or event>receipt
        or receipt>confirmed or known<confirmed or event is null or confirmed is null
        or known is null limit 1""").fetchone()


def wallet_decisions(h, day):
    """Rebuild the registered rule at receipt, using prior-day history only."""
    start = day*DAY
    screens, groups = selection(h, start), groups_at(h, start)
    votes = defaultdict(deque)
    for signal, source, coin, kind, side, confirmed, known, price in h.execute(
            """select id,source,coin,kind,side,confirmed,known,price from signals
               where known>=? and known<? order by known,rowid""",
            (start-B["window_ms"]-15000, start+DAY)):
        window = votes[coin]
        while window and window[0]["known"] < known-B["window_ms"]-15000:
            window.popleft()
        event = dict(source=source, coin=coin, kind=kind, side=side, confirmed=confirmed, known=known)
        if known-confirmed <= 15000 and price:
            window.append(event)
        if known < start:
            continue
        for account, capital in ACCOUNTS.items():
            eligible = screens[account]
            edge, cost = eligible.get(source), None
            if not price or known-confirmed > 15000:
                yield account, signal, known, "observation gap", None
                continue
            if source in eligible and kind in B["entry"]:
                book = quote(h, account.split("/")[0]+"/"+coin, known-4000, known)
                if not book:
                    yield account, signal, known, "missing quote", None
                    continue
                bid, ask = [float(x[0][0]) for x in book["levels"]]
                cost = capital*B["max_weight"]*(2*(ask-bid)/(ask+bid)+2*book["rules"]["bps"]/10000)
            target, reason = wallet(event, window, groups, eligible, edge, cost, kind in B["exit"])
            yield account, signal, known, reason, None if target is None else str(target)


def prepare(db, spec, root=INBOX, method="observed-v2"):
    if not spec:
        return None
    key = digest(method, spec)
    registered = register(db, key)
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
            if src is r and bounds[0] is None:
                continue
            if bounds[0] is None or bounds[0] < FIRST*8640 or bounds[1] >= END*8640:
                raise ValueError("archive range")
        if h.execute("select count(*) from entries where signal is null").fetchone()[0]:
            raise ValueError("orphan fill")
        original = r.execute("select 1 from experiments where stamp>0 and stamp<=? and id=?",
                             (registered,digest(REGISTER))).fetchone()
        roster = roster_valid(h, spec)
        while day < spec["end"]:
            events = wallet_decisions(h, day) if roster else ()
            rows, cursor = replay(h, r, day, states, cursor, wallet_rows=events)
            for (account,rule), row in rows.items():
                if not (roster if rule == "B" else original):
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
        with db:
            db.execute("delete from checkpoint where study=?", (key,))
            db.execute("delete from daily where study=?", (key,))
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
