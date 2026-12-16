"""One disposable process per archive day, one prospective paper account."""

import hashlib
import json
import subprocess
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from history import ROOT, read, space, write
from history_wallet import DAY, FIRST, MIN, connect, download, manifest
from mirror import load, store
from mirror_data import (
    COINS,
    cohort,
    collect,
    collect_live,
    funding,
    info,
    save_day,
    schema,
)
from risklab import track
from trail_engine import fresh, run, snapshot, tick_lookup

LENGTH = 30
status = {}
mutex = threading.Lock()


def publish(**values):
    with mutex:
        status.update(values, stamp=int(time.time() * 1000))


def digest():
    return hashlib.sha256(
        b"".join(p.read_bytes() for p in sorted(Path(__file__).parent.glob("*.py")))
    ).hexdigest()


def verify(db):
    schema(db)
    policy = digest()
    if load(db, "policy") not in (None, policy):
        raise ValueError("protocol changed")
    store(db, "policy", policy)


def historical(db, s, row, path):
    start = time.monotonic()
    index = s["days"]
    day = FIRST + DAY * index
    path.unlink(missing_ok=True)
    space()
    rates = funding(day)
    people = cohort(db, day)
    download(row, path, space)
    bars, n = collect(db, path, day)
    events = track(db, {**s, "accounts": s["accounts"] + s["legs"]}, people)
    run(s, day // MIN, events, people, bars, rates, tick_lookup(db), index == 364)
    s["fills"] += n
    db.execute("begin")
    save_day(db, day, path)
    s["seconds"] = round(time.monotonic() - start)
    store(db, "archive", s)
    db.execute("commit")
    path.unlink()


def candles(day):
    bars = {}
    for c in COINS:
        data = info(
            type="candleSnapshot",
            req={
                "coin": c,
                "interval": "1m",
                "startTime": day,
                "endTime": day + DAY - 1,
            },
        )
        bars[c] = {
            x["t"] // MIN: [float(x[k]) for k in ("o", "h", "l", "c")]
            + [float(x["o"]) * float(x["v"])]
            for x in data
            if day <= x["t"] < day + DAY
        }
        if not bars[c] or max(bars[c]) - min(bars[c]) < 1400:
            raise ValueError("insufficient candle history")
    return bars


def lock_forward(db, now):
    f = load(db, "forward")
    if f:
        return f
    people = cohort(db, FIRST + 365 * DAY)
    if not people:
        raise ValueError("empty cohort")
    start = (now // DAY + 1) * DAY
    f = {
        "start": start,
        "end": start + LENGTH * DAY,
        "people": people,
        "state": fresh(True),
    }
    f["hash"] = hashlib.sha256(
        json.dumps([digest(), start, people], sort_keys=True).encode()
    ).hexdigest()
    store(db, "forward", f)
    return f


def public_forward(f):
    book = f["state"]
    return {
        "start": f["start"],
        "end": f["end"],
        "hash": f["hash"],
        "days": book["days"],
        "wallets": len(f["people"]),
        "result": snapshot(book) if book["days"] == LENGTH else None,
    }


def advance(db, f, now):
    s = f["state"]
    if s["days"] >= LENGTH:
        return False
    day = f["start"] + s["days"] * DAY
    prev = db.execute("select max(start_ms) from windows").fetchone()[0]
    at = day if prev is None else prev + 15 * MIN
    if at < day + DAY:
        if now < at + 20 * MIN:
            return False
        collect_live(db, at, f["people"])
        return True
    db.execute("create or replace temp view fills as select * from live")
    events = track(db, s, f["people"])
    run(
        s,
        day // MIN,
        events,
        f["people"],
        candles(day),
        funding(day),
        None,
        s["days"] == LENGTH - 1,
    )
    s["fills"] += db.execute("select count(*) from live").fetchone()[0]
    db.execute("begin")
    store(db, "forward", f)
    db.execute("delete from live")
    db.execute("commit")
    return True


def child():
    with connect(ROOT) as db:
        verify(db)
        s = load(db, "archive") or fresh()
        if s["days"] < 365:
            rows = read(ROOT / "manifest.gz")
            historical(db, s, rows[s["days"]], ROOT / "source.parquet")


def worker():
    retries = 0
    while True:
        try:
            space()
            with connect(ROOT) as db:
                verify(db)
                s = load(db, "archive") or fresh()
                publish(archive=snapshot(s), digest=digest(), start=FIRST)
                done = s["days"] == 365
                del s
                if done:
                    f = lock_forward(db, int(time.time() * 1000))
                    while True:
                        publish(
                            stage="Fertig"
                            if f["state"]["days"] == LENGTH
                            else "Forward-Test",
                            forward=public_forward(f),
                            error=None,
                        )
                        if f["state"]["days"] == LENGTH:
                            return
                        if not advance(db, f, int(time.time() * 1000)):
                            time.sleep(120)
            if not (ROOT / "manifest.gz").exists():
                write(ROOT / "manifest.gz", manifest())
            publish(stage="Archiv", error=None)
            subprocess.run(
                [sys.executable, "-B", "-u", __file__, "day"], check=True, timeout=1200
            )
        except Exception as exc:  # noqa: BLE001 - retry from the committed day
            traceback.print_exc()
            retries += 1
            publish(error=type(exc).__name__, retries=retries)
            time.sleep(120)


class Handler(BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True

    def do_GET(self):
        if self.path == "/health":
            raw = b'{"ok":true}'
        elif self.path == "/trailing":
            with mutex:
                data = status.copy()
            raw = json.dumps(data, allow_nan=False, separators=(",", ":")).encode()
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    if sys.argv[1:] == ["day"]:
        child()
    else:
        threading.Thread(target=worker, daemon=True).start()
        ThreadingHTTPServer(("0.0.0.0", 8777), Handler).serve_forever()
