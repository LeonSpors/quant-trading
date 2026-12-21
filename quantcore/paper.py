"""Private paper service. Only local observations and validated targets enter."""

import json
import sys
import time
import zlib
from decimal import Decimal
from pathlib import Path

from .execution import ACCOUNTS, apply, balance, ledger, quote, reconcile
from .history import DAY, digest, reader
from .handoff import MOUNT, RULES, approved, validations
from .primary import C
from p28.feeds import COINS
from .workload import deployment


def now():
    return time.time_ns() // 1000000


def settle(db, history, account, stamp):
    """Use recorded inventory at funding time even if a position has since closed."""
    since = db.execute("select min(stamp) from events where account=?", (account,)).fetchone()[0]
    if since is None:
        return
    for stream, due, known, rate in history.execute(
            "select stream,due,known,rate from payments where due>=? and known<=? and stream like ?",
            (since, stamp, account.split("/")[0] + "/%")):
        ident = digest("funding", stream, due)
        if db.execute("select 1 from settlements where account=? and id=?", (account, ident)).fetchone():
            continue
        sizes = {}
        for raw, decision in db.execute("select request,decision from events where account=? and stamp<?",
                                        (account, due)):
            result = json.loads(decision)
            if result["reason"] != "filled":
                continue
            e = json.loads(zlib.decompress(raw))
            if e["stream"] == stream:
                sizes[e["rule"]] = sizes.get(e["rule"], Decimal(0)) + Decimal(result["quantity"])
        if any(sizes.values()):
            book = history.execute("""select depth from books where stream=? and slot between ? and ?
                and received<=? and quoted>=? order by slot desc limit 1""",
                (stream, due // 10000 - 2, due // 10000, due, due - 20000)).fetchone()
            if not book:
                return False
            bids, asks = json.loads(zlib.decompress(book[0]))
            mid = (Decimal(bids[0][0]) + Decimal(asks[0][0])) / 2
            for rule, size in sizes.items():
                if size:
                    apply(db, dict(account=account, id=digest(ident, rule), rule=rule, stream=stream,
                                   ledger=stamp, rate=rate, settlement=str(mid), due=due,
                                   inventory=str(size), known=known))
        with db:
            db.execute("insert into settlements values(?,?)", (account, ident))
    return True


def protect(db, history, account, stamp, research=None, grants=None):
    positions = balance(db, account)["positions"]
    for key, p in positions.items():
        rule, stream = key.split("/", 1)
        if stream.endswith("/spot"):
            continue
        stop = p.get("stop")
        if rule == "C":
            other = positions[key + "/spot"]
            stop = stop or other.get("stop")
            due = p["opened"] + C["holding_hours"] * 3600000
            if stamp >= due:
                stop = stop or due
        if not stop and grants is not None and (account, rule) not in grants:
            apply(db, dict(account=account, rule=rule, stream=stream, ledger=stamp,
                           id=digest("withdrawn", key, p["opened"]), withdrawn=True))
            continue
        after = max(p["marked"], stop or 0)
        after = max(after, stamp - 4000)
        book = quote(history, stream, after, stamp)
        if not book:
            continue
        event = dict(id=digest(key, book["time"], stop), rule=rule, account=account,
                     stream=stream, ledger=stamp, book=book, confirmed=after)
        if rule == "C":
            event["spot"] = quote(research, stream + "/spot", after, stamp)
            if not event["spot"]:
                continue
        if stop:
            event.update(target="0", paused=True)
        apply(db, event)


def process(db, history, research, request, stamp, paused, grants):
    account, rule, stream = (request[k] for k in ("account", "rule", "stream"))
    ident = digest(account, rule, stream, request["signal"])
    if db.execute("select 1 from events where account=? and id=?", (account, ident)).fetchone():
        return
    fields = ("account", "rule", "stream", "confirmed", "target", "reference", "source",
              "event", "receipt", "signal", "validation", "rates")
    e = {k: request.get(k) for k in fields}
    e.update(id=ident, ledger=stamp, paused=paused)

    def reject(reason):
        return apply(db, dict(e, rejected=reason))

    grant = grants.get((account, rule))
    if not grant or e["validation"] != grant[0]:
        return reject("validation unavailable")
    if not (grant[1] <= e["confirmed"] <= stamp and
            0 <= e["event"] <= e["receipt"] <= e["confirmed"]):
        return reject("signal clocks")
    if stamp - e["confirmed"] > 15000:
        return reject("observation gap")
    venue, coin = stream.split("/", 1)
    if venue != account.split("/")[0] or coin not in RULES[rule].get("assets", COINS):
        return reject("instrument")
    pos = balance(db, account)["positions"].get(rule + "/" + stream)
    target = Decimal(e["target"])
    if not target.is_finite() or not Decimal(e["reference"]).is_finite() or Decimal(e["reference"]) <= 0:
        return reject("invalid target")
    if rule == "B" and (not e["source"] or (pos and (target or pos.get("source") != e["source"]))):
        return reject("occupied or unrelated source")
    if not target and not pos:
        return reject("no position")
    if rule == "C" and (pos or target >= 0):
        return reject("occupied or invalid pair")
    book = quote(history, stream, e["confirmed"], stamp)
    if not book:
        return
    if rule == "C":
        e["spot"] = quote(research, stream + "/spot", e["confirmed"], stamp)
        if not e["spot"]:
            return
    else:
        if abs(target) > Decimal(str(RULES[rule]["max_weight"])):
            return reject("weight")
        price = max(Decimal(side[0][0]) for side in book["levels"])
        equity = Decimal(balance(db, account)["equity"])
        e["target"] = str(target * max(0, min(ACCOUNTS[account], equity)) / price)
    return apply(db, dict(e, book=book))


def cycle(db, history, stamp, research, grants):
    cursor = db.execute("select seq from delivery").fetchone()[0]
    rows = research.execute("select rowid,body from outbox where rowid>? order by rowid limit 500",
                            (cursor,)).fetchall()
    requests = []
    for seq, body in rows:
        try:
            r = json.loads(body)
            if (r["account"] not in ACCOUNTS or r["rule"] not in RULES
                    or not all(type(r[k]) is int for k in ("event", "receipt", "confirmed"))
                    or not all(isinstance(r[k], str) for k in ("signal", "stream", "validation"))
                    or "/" not in r["stream"] or r["confirmed"] > stamp + 1000
                    or not isinstance(r["rates"], list)
                    or any(not Decimal(str(x)).is_finite()
                           for x in [r["target"], r["reference"], *r["rates"]])):
                raise ValueError("invalid intent")
            requests.append((seq, r))
        except (ValueError, KeyError, TypeError, ArithmeticError, RecursionError):
            with db:
                db.execute("insert or ignore into invalid_delivery values(?,?)", (seq, stamp))
            requests.append((seq, None))
    day = stamp // DAY
    for account in ACCOUNTS:
        last = db.execute("select max(stamp) from events where account=?", (account,)).fetchone()[0]
        if last is not None and last // DAY < day:
            prior = last // DAY
            if not db.execute("select 1 from reports where account=? and day=?", (account, prior)).fetchone():
                reconcile(db, account, prior)
        protect(db, history, account, stamp, research, grants)
        paused = settle(db, history, account, stamp) is False
        previous = db.execute("select result from reports where account=? order by day desc limit 1",
                              (account,)).fetchone()
        paused |= bool(previous and not json.loads(previous[0])["reconciled"])
        for seq, request in requests:
            if request is None or request["account"] != account:
                continue
            if request["confirmed"] <= stamp:
                process(db, history, research, request, stamp, paused, grants)
    for seq, r in requests:
        if r is None:
            cursor = seq
            continue
        ident = digest(r["account"], r["rule"], r["stream"], r["signal"])
        if not db.execute("select 1 from events where account=? and id=?", (r["account"], ident)).fetchone():
            break
        cursor = seq
    if rows:
        with db:
            db.execute("update delivery set seq=?", (cursor,))


def open_ledger(path):
    db = ledger(path)
    db.execute("create table if not exists delivery(seq integer primary key)")
    db.execute("create table if not exists invalid_delivery(seq integer primary key,stamp integer)")
    with db:
        db.execute("insert into delivery select 0 where not exists(select 1 from delivery)")
    db.execute("create table if not exists settlements(account text,id text,primary key(account,id))")
    for account in ACCOUNTS:
        reconcile(db, account)
    return db


def main():
    db = open_ledger("/data/paper.sqlite")
    history = reader("/history/history.sqlite")
    research = reader("/rules/research.sqlite")
    while True:
        stamp = now()
        cycle(db, history, stamp, research, validations(stamp))
        active = history.execute("select count(distinct stream) from books where slot>=?",
                                 (stamp // 10000 - 3,)).fetchone()[0]
        if active == 14:
            Path("/tmp/heartbeat").touch()
        time.sleep(0.5)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        print(json.dumps(deployment("paper-sim", "quantcore.paper", *sys.argv[1:], [
            MOUNT,
            ("history", "/srv/quant/live/paper-history", "/history", True),
            ("rules", "/srv/quant/live/paper-rules", "/rules", True),
            ("ledger", "/srv/quant/live/paper-sim", "/data", False),
        ])))
    else:
        main()
