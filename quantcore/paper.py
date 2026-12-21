"""Private paper service. Only local observations and validated targets enter."""

import json
import sys
import time
import zlib
from decimal import Decimal
from pathlib import Path

from .execution import ACCOUNTS, apply, balance, ledger, quote, reconcile
from .history import DAY, digest, reader
from .lifecycle import review
from .workload import deployment


def now():
    return time.time_ns() // 1000000


def approved(evidence):
    return all(r["passed"] for stage in ("RESEARCH", "BACKTEST", "VALIDATION")
               for r in review(stage, evidence))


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


def protect(db, history, account, stamp):
    for key, p in balance(db, account)["positions"].items():
        rule, stream = key.split("/", 1)
        stop = p.get("stop")
        after = max(p["marked"], stop or 0)
        after = max(after, stamp - 4000)
        book = quote(history, stream, after, stamp)
        if not book:
            continue
        event = dict(id=digest(key, book["time"], stop), rule=rule, account=account,
                     stream=stream, ledger=stamp, book=book, confirmed=after)
        if stop:
            event.update(target="0", paused=True)
        apply(db, event)


def process(db, history, request, stamp, paused):
    keys = ("account", "rule", "stream", "confirmed", "target", "reference",
            "event", "receipt", "signal")
    e = {k: request[k] for k in keys}
    if not e["event"] <= e["receipt"] <= e["confirmed"] <= stamp:
        raise ValueError("invalid signal clocks")
    book = quote(history, e["stream"], e["confirmed"], stamp)
    if not book and stamp - e["confirmed"] < 15000:
        return
    return apply(db, dict(e, id=digest(e["signal"], e["rule"], e["stream"]),
                          ledger=stamp, book=book, paused=paused))


def cycle(db, history, stamp, requests):
    day = stamp // DAY
    for account in ACCOUNTS:
        last = db.execute("select max(stamp) from events where account=?", (account,)).fetchone()[0]
        if last is not None and last // DAY < day:
            prior = last // DAY
            if not db.execute("select 1 from reports where account=? and day=?", (account, prior)).fetchone():
                reconcile(db, account, prior)
        protect(db, history, account, stamp)
        paused = settle(db, history, account, stamp) is False
        previous = db.execute("select result from reports where account=? order by day desc limit 1",
                              (account,)).fetchone()
        paused |= bool(previous and not json.loads(previous[0])["reconciled"])
        for request in requests:
            if request["account"] == account and approved(request["evidence"]):
                process(db, history, request, stamp, paused)


def open_ledger(path):
    db = ledger(path)
    db.execute("create table if not exists settlements(account text,id text,primary key(account,id))")
    for account in ACCOUNTS:
        reconcile(db, account)
    return db


def main():
    db = open_ledger("/data/paper.sqlite")
    history = reader("/history/history.sqlite")
    inbox = Path("/rules/targets.json")
    while True:
        stamp = now()
        requests = json.loads(inbox.read_text()) if inbox.exists() else []
        cycle(db, history, stamp, requests)
        active = history.execute("select count(distinct stream) from books where slot>=?",
                                 (stamp // 10000 - 3,)).fetchone()[0]
        if active == 14:
            Path("/tmp/heartbeat").touch()
        time.sleep(0.5)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        print(json.dumps(deployment("paper-sim", "quantcore.paper", *sys.argv[1:], [
            ("history", "/srv/quant/live/paper-history", "/history", True),
            ("rules", "/srv/quant/live/paper-rules", "/rules", True),
            ("ledger", "/srv/quant/live/paper-sim", "/data", False),
        ])))
    else:
        main()
