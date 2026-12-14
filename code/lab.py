"""Private, read-only browser view over a continuously running paper experiment."""

import argparse
import json
import logging
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import evolution
import lab_daily
from lab_book import Book, match
from lab_engine import Lab, initial
from lab_signals import QUARTER, SYMBOLS, refresh
from websockets.sync.client import connect

LOG = logging.getLogger(__name__)


def clock():
    return time.time_ns() // 1000000


class Database:
    def __init__(self, path):
        self.path = path
        path.parent.mkdir(exist_ok=True, parents=True)
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS current(id INTEGER PRIMARY KEY,payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events(payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS points(slot INTEGER PRIMARY KEY,t INTEGER,values_json TEXT);
        """)
        self.db.executescript(lab_daily.SCHEMA)
        row = self.db.execute("SELECT payload FROM current WHERE id=1").fetchone()
        self.state = (
            json.loads(row[0])
            if row
            else {
                "accounts": initial(clock()),
                "messages": 0,
                "prints": 0,
                "trials": 0,
                "hits": 0,
                "updated": 0,
                "books": {},
                "connected": False,
            }
        )
        self.lab = Lab(self.state["accounts"])
        self.disconnect("Neustart")

    def disconnect(self, why):
        for a in self.lab.accounts:
            self.lab.cancel(a, clock(), why)
        self.state.update(connected=False, books={}, probe=None, model_at=0)
        self.save()

    def save(self):
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO current VALUES(1,?)",
                (json.dumps(self.state, allow_nan=False),),
            )
            self.db.executemany(
                "INSERT INTO events VALUES(?)",
                [(json.dumps(e),) for e in self.lab.events],
            )
            if self.state["connected"]:
                t = self.state["updated"]
                if any(a["last"] != t for a in self.lab.accounts):
                    self.db.execute(
                        "INSERT OR IGNORE INTO gaps VALUES(?)", (t // 60000,)
                    )
                else:
                    self.db.execute("DELETE FROM gaps WHERE slot=?", (t // 60000,))
                self.db.execute(
                    "INSERT OR REPLACE INTO points VALUES(?,?,?)",
                    (t // 60000, t, json.dumps([a["net"] for a in self.lab.accounts])),
                )
        self.lab.events.clear()


def snapshot(path):
    db = sqlite3.connect(path)
    try:
        db.execute("BEGIN")
        state = json.loads(
            db.execute("SELECT payload FROM current WHERE id=1").fetchone()[0]
        )
        state["events"] = [
            json.loads(r[0])
            for r in db.execute(
                "SELECT payload FROM events ORDER BY rowid DESC LIMIT 200"
            )
        ]
        state["series"] = [
            [t, *json.loads(v)]
            for t, v in db.execute(
                "SELECT t,values_json FROM points WHERE slot >= (SELECT max(slot)-1440 FROM points) OR slot IN (SELECT MAX(slot) FROM points GROUP BY slot/60) ORDER BY slot"
            )
        ]
        return state
    finally:
        db.close()


def dashboard(path):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/favicon.ico":
                self.send_response(204)
                self.end_headers()
                return
            if self.path == "/journal":
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson")
                self.send_header(
                    "Content-Disposition", "attachment; filename=journal.jsonl"
                )
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                db = sqlite3.connect(path)
                try:
                    for row in db.execute("SELECT payload FROM events ORDER BY rowid"):
                        self.wfile.write(row[0].encode() + b"\n")
                finally:
                    db.close()
                return
            if self.path not in ("/", "/state", "/research", "/research.html"):
                return self.send_error(404)
            html = self.path in ("/", "/research.html")
            data = (
                Path(__file__)
                .with_name("lab.html" if self.path == "/" else "research.html")
                .read_bytes()
                if html
                else json.dumps(
                    snapshot(path) if self.path == "/state" else lab_daily.view(path)
                ).encode()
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

    return Handler


def run_stream(db, pool):
    flow = evolution.Flow()
    books = {s: Book() for s in SYMBOLS}
    lab, state = db.lab, db.state
    future = model = None
    next_refresh = last_save = last_tick = 0
    last_ping = time.monotonic()
    with connect(
        "wss://stream.bybit.com/v5/public/linear",
        open_timeout=10,
        close_timeout=2,
        max_queue=512,
    ) as ws:
        ws.send(
            json.dumps(
                {
                    "op": "subscribe",
                    "args": [
                        topic + s
                        for s in SYMBOLS
                        for topic in ("orderbook.50.", "publicTrade.")
                    ],
                }
            )
        )
        while True:
            msg = json.loads(ws.recv(timeout=8))
            if msg.get("success") is False:
                raise ValueError(msg["ret_msg"])
            topic = msg.get("topic", "")
            if not topic:
                continue
            now = int(msg["ts"])
            if abs(now - clock()) > 6000:
                raise ValueError("Stale public stream")
            sym = topic.split(".")[-1]
            book = books[sym]
            state["messages"] += 1
            if topic.startswith("orderbook"):
                if book.apply(msg):
                    for a in lab.accounts:
                        if a["symbol"] == sym:
                            lab.cancel(a, now, "Snapshot")
                    if sym == "ETHUSDT":
                        state["probe"] = None
            elif topic.startswith("publicTrade"):
                for trade in msg["data"]:
                    if (
                        not book.unique(trade)
                        or not book.stamp
                        or abs(trade["T"] - book.stamp) > 4000
                    ):
                        continue
                    state["prints"] += 1
                    flow.add(sym, trade)
                    lab.prints(trade)
                    if state.get("probe") and sym == "ETHUSDT":
                        probe = state["probe"]
                        if match(probe, trade):
                            state["hits"] += 1
                            state["last_hit"] = {"order": probe, "trade": trade}
                            state["probe"] = None
            mono = time.monotonic()
            if mono - last_ping > 15:
                ws.send('{"op":"ping"}')
                last_ping = mono
            if mono - last_tick < 0.25:
                continue
            last_tick = mono
            if future and future.done():
                try:
                    model = future.result()
                    next_refresh = 0
                except Exception:
                    LOG.exception("Signal refresh failed")
                    next_refresh = mono + 15
                future = None
            if (
                (not model or model["at"] // QUARTER != now // QUARTER)
                and not future
                and mono >= next_refresh
            ):
                future = pool.submit(refresh, now, min(a["paid"] for a in lab.accounts))
            if any(not b.stamp or now - b.stamp > 12000 for b in books.values()):
                if mono - last_save > 15 and last_save:
                    raise ValueError("Missing depth")
                if not last_save:
                    last_save = mono
                continue
            if now < state["updated"]:
                continue
            state.update(
                connected=True,
                updated=now,
                books={
                    s: [b.bid, b.ask, b.bids[b.bid], b.asks[b.ask], b.stamp]
                    for s, b in books.items()
                },
            )
            if model:
                state["model_at"] = model["at"]
            # Separate queue probe, excluded from account performance.
            if (
                not state["trials"] or now // 60000 > state.get("probe_minute", 0)
            ) and not state["probe"]:
                eth = books["ETHUSDT"]
                if now - eth.stamp < 1500:
                    state["probe"] = eth.post(
                        "ETHUSDT",
                        0.01 if state["trials"] % 2 == 0 else -0.01,
                        now,
                        30000,
                        0.01,
                    )
                    state["trials"] += 1
                    state["probe_minute"] = now // 60000
            if state["probe"] and now >= state["probe"]["expires"]:
                state["probe"] = None
            halt = db.path.with_suffix(".halt").exists()
            if (
                model
                and model["at"] // QUARTER == now // QUARTER
                and model.get("checked") != now // 60000
            ):
                evolution.adapt(db, model, now, halt, flow, books)
                model["checked"] = now // 60000
            lab.tick(now, books, model, halt)
            if lab.events or mono - last_save > 3:
                db.save()
                last_save = mono


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=Path("data/lab/ledger.sqlite"))
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    db = Database(args.db)
    with (
        ThreadingHTTPServer((args.host, 8766), dashboard(args.db)) as http,
        ThreadPoolExecutor(1) as pool,
    ):
        Thread(target=lab_daily.worker, args=(args.db,), daemon=True).start()
        Thread(target=http.serve_forever, daemon=True).start()
        while True:
            try:
                run_stream(db, pool)
            except Exception:
                LOG.exception("Stream interrupted")
                db.disconnect("Verbindungsabbruch")
                time.sleep(3)


if __name__ == "__main__":
    main()
