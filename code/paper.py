"""Local ETHUSDT paper service. No account credentials or exchange writes."""

import argparse
import json
import logging
import math
import sqlite3
import threading
import time
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import paper_feed as feed
from paper_core import HOUR, Broker, account


def clock():
    return time.time_ns() // 1000000


class Store:
    def __init__(self, path, monthly):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS events (kind TEXT, payload TEXT NOT NULL);
            CREATE INDEX IF NOT EXISTS event_kind ON events(kind);
            CREATE TABLE IF NOT EXISTS samples (slot INTEGER PRIMARY KEY, t INTEGER, equity REAL, net REAL);
            """)
            db.execute(
                "INSERT OR IGNORE INTO state VALUES(1,?)",
                (json.dumps(account(clock(), monthly)),),
            )
            if self.read(db)["monthly"] != monthly:
                raise ValueError("Choose a new database to change operating costs")

    def connect(self):
        return sqlite3.connect(self.path, timeout=10, isolation_level=None)

    @staticmethod
    def read(db):
        return json.loads(
            db.execute("SELECT payload FROM state WHERE id=1").fetchone()[0]
        )

    def snapshot(self):
        with closing(self.connect()) as db, db:
            db.execute("BEGIN")
            state = self.read(db)
            for key in ("orders", "alerts"):
                state[key] = [
                    json.loads(x[0])
                    for x in db.execute(
                        "SELECT payload FROM events WHERE kind=? ORDER BY rowid DESC LIMIT 100",
                        (key,),
                    )
                ][::-1]
            state["series"] = [
                {"t": t, "equity": e, "net": n}
                for t, e, n in db.execute(
                    "SELECT t,equity,net FROM samples WHERE slot >= (SELECT max(slot)-2016 FROM samples) OR slot IN (SELECT MAX(slot) FROM samples GROUP BY slot/288) ORDER BY slot DESC"
                )
            ][::-1]
        return state

    def apply(self, bars, bid, ask, rate, manual, now):
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            s = self.read(db)
            broker = Broker(s, now, bid, ask)
            previous = s["status"]
            broker.step(bars, rate, manual)
            if previous != s["status"]:
                broker.alerts.append("Status · " + s["status"])
            db.execute(
                "UPDATE state SET payload=? WHERE id=1",
                (json.dumps(s, allow_nan=False),),
            )
            db.execute(
                "INSERT OR REPLACE INTO samples VALUES(?,?,?,?)",
                (now // 300000, now, s["equity"], s["net"]),
            )
            db.executemany(
                "INSERT INTO events VALUES('orders',?)",
                [(json.dumps(o),) for o in broker.orders],
            )
            for text in broker.alerts:
                log_alert(db, now, text)

    def offline(self):
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            s = self.read(db)
            if s["status"] != "offline":
                s["status"] = "offline"
                db.execute("UPDATE state SET payload=? WHERE id=1", (json.dumps(s),))
                log_alert(db, clock(), "Daten fehlen · Handel ausgesetzt")


def log_alert(db, now, text):
    logging.getLogger(__name__).info("%s", text)
    db.execute(
        "INSERT INTO events VALUES('alerts',?)",
        (json.dumps({"t": now, "message": text}),),
    )


def sync(store):
    state = store.snapshot()
    now = clock()
    boundary = now // HOUR * HOUR
    since = min(state["last_bar"] or boundary, boundary - 720 * HOUR)
    bars = feed.history(since)
    boundary = bars[-1]["t"] + HOUR
    rate = (
        feed.funding_at(boundary)
        if boundary % (8 * HOUR) == 0 and state["paid"] < boundary and state["position"]
        else 0
    )
    bid, ask = feed.quote()
    store.apply(bars, bid, ask, rate, store.path.with_suffix(".halt").exists(), clock())


def handler(store):
    page = Path(__file__).with_name("paper.html").read_bytes()

    class Dashboard(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ("/", "/state"):
                return self.send_error(404)
            html = self.path == "/"
            data = (
                page if html else json.dumps(store.snapshot(), allow_nan=False).encode()
            )
            self.send_response(200)
            self.send_header(
                "Content-Type",
                ("text/html" if html else "application/json") + "; charset=utf-8",
            )
            self.send_header("Cache-Control", "no-store")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'",
            )
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    return Dashboard


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("data/paper/eth.sqlite3"))
    parser.add_argument("--monthly", type=float, default=1.0)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--halt", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    if args.halt:
        if not args.db.exists():
            parser.error("Unknown paper account")
        args.db.with_suffix(".halt").touch()
        return
    if not math.isfinite(args.monthly) or args.monthly < 0:
        parser.error("Monthly budget must be finite and nonnegative")
    store = Store(args.db, args.monthly)
    if args.once:
        sync(store)
        print(json.dumps(store.snapshot(), ensure_ascii=False))
        return

    def tick():
        try:
            sync(store)
        except Exception:
            logging.getLogger(__name__).exception(
                "Sync failed, retrying on next heartbeat"
            )
            store.offline()

    with ThreadingHTTPServer((args.host, args.port), handler(store)) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        tick()
        feed.listen(tick)


if __name__ == "__main__":
    main()
