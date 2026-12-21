"""Isolated observation process. Public market endpoints only."""

import json
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path

from p28.feeds import COINS, VENUES, INFO, bybit, funding, instruments, read
from .history import DAY, archive, reader, snapshot, sync

PERIOD = 10000
STREAMS = tuple(v + "/" + c for v in VENUES for c in COINS)
ROOT = Path("/data")


def now():
    return time.time_ns() // 1000000


def setup(db):
    db.executescript("""
        create table if not exists books(
            stream text, slot integer, quoted integer, received integer, depth blob,
            primary key(stream,slot)) without rowid;
        create index if not exists expiry on books(slot);
        create table if not exists counts(
            stream text, day integer, n integer, primary key(stream,day));
        create table if not exists rules(
            stream text, known integer, parameters text, primary key(stream,known));
        create table if not exists payments(
            stream text, due integer, known integer, rate text, primary key(stream,due));
    """)


def fetch(stream):
    venue, coin = stream.split("/")
    if stream not in STREAMS:
        raise ValueError("unknown contract")
    if venue == "Bybit":
        symbol = coin + "PERP"
        x = bybit("orderbook?category=linear&limit=10&symbol=" + symbol)
        if x["s"] != symbol:
            raise ValueError("wrong contract")
        return x["ts"], now(), [x["b"], x["a"]]
    x = read(INFO, dict(type="l2Book", coin=coin))
    if x["coin"] != coin:
        raise ValueError("wrong asset")
    return x["time"], now(), [[[r["px"], r["sz"]] for r in side[:10]] for side in x["levels"]]


def record(db, stream, quoted, received, depth):
    if not 0 <= received - quoted < 4000:
        return False
    bids, asks = depth
    if not bids or not asks or Decimal(bids[0][0]) >= Decimal(asks[0][0]):
        return False
    for side, direction in ((bids, -1), (asks, 1)):
        last = None
        for price, size in side:
            p, q = Decimal(price), Decimal(size)
            if not (p.is_finite() and q.is_finite() and min(p, q) > 0):
                return False
            if last is not None and (p - last) * direction <= 0:
                return False
            last = p
    slot = received // PERIOD
    encoded = zlib.compress(json.dumps(depth, separators=(",", ":")).encode())
    if not db.execute("insert or ignore into books values(?,?,?,?,?)",
                      (stream, slot, quoted, received, encoded)).rowcount:
        return False
    db.execute("""insert into counts values(?,?,1)
        on conflict(stream,day) do update set n=n+1""", (stream, received // DAY))
    return True


def coverage(db, day):
    counts = dict(db.execute("select stream,n from counts where day=?", (day,)))
    return {s: counts.get(s, 0) / (DAY // PERIOD) for s in STREAMS}


def refresh(db):
    rules = instruments()
    stamp = now()
    with db:
        for stream, spec in rules.items():
            body = json.dumps(dict(spec, fee_source="paper assumption"), sort_keys=True)
            db.execute("insert or ignore into rules values(?,?,?)", (stream, stamp, body))
    for stream, spec in rules.items():
        interval = spec["interval"]
        latest = (stamp - 120000) // interval * interval
        last = db.execute("select max(due) from payments where stream=?", (stream,)).fetchone()[0]
        for due in range((last + interval) if last else latest, latest + 1, interval):
            try:
                rate = funding(stream, due)
            except Exception:
                print("funding unavailable", stream, flush=True)
                break
            with db:
                db.execute("insert into payments values(?,?,?,?)", (stream, due, now(), rate))


def metadata():
    db = archive(ROOT / "history.sqlite")
    while True:
        try:
            refresh(db)
        except Exception as exc:
            print("metadata unavailable", type(exc).__name__, flush=True)
        time.sleep(300)


def main():
    from threading import Thread
    db = archive(ROOT / "history.sqlite")
    setup(db)
    src = reader("/legacy/tracking.sqlite")
    Thread(target=metadata, daemon=True).start()
    with ThreadPoolExecutor(max_workers=14) as pool:
        slot = 0
        requests = {}
        while True:
            current = now() // PERIOD
            if current > slot:
                slot = current
                state = json.loads(src.execute("select body from snapshots where id='p48'").fetchone()[0])
                with db:
                    snapshot(db, state["accounts"] + state["analysis"]["p54"]["accounts"], now())
                    db.execute("delete from books where slot<?", (slot - 35 * DAY // PERIOD,))
                for key in STREAMS:
                    if key not in requests:
                        requests[key] = pool.submit(fetch, key)
            for key, job in list(requests.items()):
                if job.done():
                    del requests[key]
                    try:
                        result = job.result()
                    except Exception:
                        continue
                    with db:
                        record(db, key, *result)
            if not sync(db, src):
                active = db.execute("select count(distinct stream) from books where slot>=?",
                                    (slot - 3,)).fetchone()[0]
                rules = db.execute("select count(distinct stream) from rules where known>?",
                                   (now() - 900000,)).fetchone()[0]
                if active == rules == len(STREAMS):
                    Path("/tmp/heartbeat").touch()
                time.sleep(0.25)


if __name__ == "__main__":
    main()
