"""One disposable process per archive day, paired paper trials."""

import datetime as dt
import hashlib
import json
import subprocess
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import history_wallet as wallet
import regime_past
from history import ROOT, read, space, write
from history_wallet import DAY, FIRST, MIN, connect, download, manifest
from mirror import load, store
from mirror_data import (
    cohort,
    collect,
    collect_live,
    funding,
    info,
    save_day,
)
from regime_engine import fresh, run, snapshot
from selection import tracked
from trail import candles, digest, mutex, publish, status, verify
from trail_engine import tick_lookup

LENGTH = 30


EXTRA = 27
TOTAL = 365 + EXTRA
REVISION = "62c3c9408a9bcac3de26227aa2d14018480ea4d8"


def sources():
    original = manifest()
    index = (
        wallet.ROOT.replace("/datasets/", "/api/datasets/")
        + "/tree/"
        + REVISION
        + "/fills_perp/hyperliquid"
    )
    res = wallet.requests.get(index, timeout=40)
    res.raise_for_status()
    rows = sorted(res.json(), key=lambda x: x["path"])
    if len(rows) != TOTAL or any(
        x["lfs"]["oid"] != y["lfs"]["oid"] for x, y in zip(original, rows)
    ):
        raise ValueError("archive revision")
    for i, row in enumerate(rows):
        day = dt.datetime.fromtimestamp((FIRST + i * DAY) / 1000, dt.UTC).date()
        if not row["path"].endswith(f"_{day}.parquet"):
            raise ValueError("date")
    return rows


def historical(db, s, row, path):
    start = time.monotonic()
    index = s["days"] + (365 if s.get("extra") else 0)
    day = FIRST + DAY * index
    path.unlink(missing_ok=True)
    space()
    rates = funding(day)
    people = cohort(db, day)
    # Only the disposable child resolves the pinned extended archive.
    wallet.REV = REVISION
    download(row, path, space)
    bars, n = collect(db, path, day)
    events = tracked(db, s, people)
    run(
        s,
        day // MIN,
        events,
        people,
        bars,
        rates,
        tick_lookup(db),
        index in (364, TOTAL - 1),
    )
    s["fills"] += n
    db.execute("begin")
    save_day(db, day, path)
    s["seconds"] = round(time.monotonic() - start)
    store(db, "extra" if s.get("extra") else "archive", s)
    db.execute("commit")
    path.unlink()


def lock_forward(db, now):
    f = load(db, "forward")
    if f:
        return f
    people = {u: p for u, p in cohort(db, FIRST + TOTAL * DAY).items() if p[2] >= 4}
    if not people:
        raise ValueError("empty cohort")
    start = (now // DAY + 1) * DAY
    f = {
        "start": start,
        "end": start + LENGTH * DAY,
        "people": people,
        "state": fresh(),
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
        if now < at + 25 * MIN:
            return False
        collect_live(db, at, f["people"])
        return True
    db.execute("create or replace temp view fills as select * from live")
    if not s["days"]:
        for coin in s["daily"]:
            rows = info(
                type="candleSnapshot",
                req={
                    "coin": coin,
                    "interval": "1d",
                    "startTime": day - 21 * DAY,
                    "endTime": day - 1,
                },
            )
            closes = {x["t"]: float(x["c"]) for x in rows}
            s["daily"][coin] = [closes[t] for t in range(day - 21 * DAY, day, DAY)]
    events = tracked(db, s, f["people"])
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
        index = s["days"]
        if index == 365:
            s = load(db, "extra") or dict(fresh(prior=s), extra=True)
            index += s["days"]
        if index < TOTAL:
            rows = read(ROOT / "manifest.gz")
            historical(db, s, rows[index], ROOT / "source.parquet")


def worker():
    retries = 0
    while True:
        try:
            space()
            with connect(ROOT) as db:
                verify(db)
                s = load(db, "archive") or fresh()
                publish(archive=snapshot(s), digest=digest(), start=FIRST)
                extra = load(db, "extra")
                done = bool(extra and extra["days"] == EXTRA)
                publish(
                    extraDays=extra["days"] if extra else 0,
                    extra=snapshot(extra) if done else None,
                )
                del extra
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
                write(ROOT / "manifest.gz", sources())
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
        elif self.path == "/regime":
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
        threading.Thread(target=regime_past.worker, daemon=True).start()
        ThreadingHTTPServer(("0.0.0.0", 8779), Handler).serve_forever()
