"""Public feed collector, capped replay journal and read-only research API."""

import argparse
import asyncio
import json
import logging
import shutil
import sqlite3
import time
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from lab_book import Book
from market_engine import fresh, initial, prints, pulse, queue
from market_rules import MINUTE, calculate, mid, row, universe
from websockets.asyncio.client import connect

LOG = logging.getLogger(__name__)
CAP = 4 * 1024**3
RESERVE = 8 * 1024**3


def clock():
    return time.time_ns() // 1000000


def encode(value):
    return json.dumps(
        value, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode()


class Session:
    def __init__(self, state, specs):
        self.state = state
        self.specs = specs
        self.books = {s: Book() for s in specs}
        self.tape = {s: {} for s in specs}
        self.prices = {s: [] for s in specs}
        self.radar = {}
        self.last = 0

    def snapshot(self):
        depth = {
            s: [b.stamp, b.update, list(b.bids.items()), list(b.asks.items())]
            for s, b in self.books.items()
            if b.stamp
        }
        return {
            "state": self.state,
            "specs": self.specs,
            "depth": depth,
            "tape": self.tape,
            "prices": self.prices,
            "radar": self.radar,
            "last": self.last,
        }

    @classmethod
    def restore(cls, data):
        session = cls(data["state"], data["specs"])
        session.prices = data["prices"]
        session.radar = data["radar"]
        session.last = data["last"]
        session.tape = {
            s: {int(k): v for k, v in buckets.items()}
            for s, buckets in data["tape"].items()
        }
        for s, (stamp, version, bids, asks) in data["depth"].items():
            b = session.books[s]
            b.stamp, b.update, b.bids, b.asks = stamp, version, dict(bids), dict(asks)
            b.bid, b.ask = max(b.bids), min(b.asks)
        return session

    def handle(self, msg, replay=False):
        if "pulse" in msg:
            self.tick(msg["pulse"], msg["halt"])
            return
        stream, s = msg["topic"].split(".", 1)[0], msg["topic"].split(".")[-1]
        b = self.books[s]
        data = msg["data"]
        if stream == "orderbook":
            if b.apply(msg):
                for a in self.state["accounts"]:
                    a["orders"] = [o for o in a["orders"] if o["symbol"] != s]
            self.state["changes"] += 1
        elif stream == "tickers":
            for key, field in (("openInterest", "oi"), ("fundingRate", "rate")):
                if data.get(key):
                    self.specs[s][field] = float(data[key])
        elif stream == "publicTrade":
            accepted = []
            for trade in data:
                if not replay and not b.unique(trade):
                    continue
                accepted.append(trade)
                self.state["prints"] += 1
                bucket = self.tape[s].setdefault(trade["T"] // 1000, [0.0, 0.0, 0.0])
                bucket[0 if trade["S"] == "Buy" else 1] += float(trade["p"]) * float(
                    trade["v"]
                )
                if b.stamp and abs(trade["T"] - b.stamp) < 3000:
                    prints(self.state, b, trade)
            msg["data"] = accepted
        elif stream == "allLiquidation":
            for liq in data:
                self.state["liquidations"] += 1
                bucket = self.tape[s].setdefault(liq["T"] // 1000, [0.0, 0.0, 0.0])
                bucket[2] += (
                    (1 if liq["S"] == "Buy" else -1) * float(liq["v"]) * float(liq["p"])
                )

    def tick(self, t, halt):
        if self.last and t - self.last > 3000:
            self.state["gaps"] += 1
        self.last = t
        pulse(self.state, t, self.books, self.specs, self.radar, halt)
        if t // 5000 == self.state.get("frame"):
            return
        self.state["frame"] = t // 5000
        self.radar = {}
        for s, b in self.books.items():
            prices = self.prices[s]
            tape = self.tape[s]
            for k in list(tape):
                if k < t // 1000 - 30:
                    del tape[k]
            if not fresh(self.books, s, t):
                if prices:
                    self.state["gaps"] += 1
                prices.clear()
                continue
            prices.append(mid(b))
            del prices[:-61]
            r = row(
                s,
                b,
                self.specs[s],
                [v for k, v in tape.items() if k < t // 1000],
                prices,
            )
            r["stamp"] = b.stamp
            self.radar[s] = r
        picks, regime = calculate(self.radar, self.prices)
        self.state["picks"] = picks
        queue(self.state, picks, t, regime)


def replay(db, start=None):
    if start is None:
        start = db.execute("SELECT max(id) FROM chunks WHERE anchor=1").fetchone()[0]
    session = None
    count = 0
    for anchor, raw in db.execute(
        "SELECT anchor,body FROM chunks WHERE id>=? ORDER BY id", (start,)
    ):
        if anchor and session:
            break
        for line in zlib.decompress(raw).splitlines():
            msg = json.loads(line)
            if "depth" in msg:
                session = Session.restore(msg)
            elif session:
                session.handle(msg, True)
            else:
                raise ValueError("Start at a checkpoint")
            count += 1
    if not session:
        raise ValueError("No recording yet")
    return session.state, count


class Store:
    def __init__(self, path, cap=CAP):
        self.path = path
        self.cap = cap
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=NORMAL;
        CREATE TABLE IF NOT EXISTS chunks(id INTEGER PRIMARY KEY,stamp INTEGER,anchor INTEGER,body BLOB);
        CREATE TABLE IF NOT EXISTS minutes(slot INTEGER PRIMARY KEY,body BLOB);
        CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY,payload BLOB);
        CREATE INDEX IF NOT EXISTS timeline ON minutes(slot);
        CREATE INDEX IF NOT EXISTS anchors ON chunks(anchor,id);
        """)
        found = self.db.execute("SELECT payload FROM ledger WHERE id=1").fetchone()
        self.state = json.loads(found[0]) if found else initial(clock())
        if found and clock() - self.state["updated"] > 10000:
            self.state["gaps"] += 1
        self.total = self.db.execute(
            "SELECT coalesce(sum(length(body)),0) FROM chunks"
        ).fetchone()[0]
        self.buffer = bytearray()
        self.saved = self.anchor = 0
        self.minute = None
        self.recording = False
        self.view = encode({"online": False, "state": self.state, "radar": []})

    def begin(self, session):
        self.buffer = bytearray(encode(session.snapshot()) + b"\n")
        self.anchor = 1

    def save(self, session, t, online=True):
        state = session.state
        free = shutil.disk_usage(self.path.parent).free
        record = free > RESERVE
        minute = t // MINUTE
        radar = list(session.radar.values())
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO ledger VALUES(1,?)", (encode(state),)
            )
            if record and self.buffer and (self.anchor or self.recording):
                body = zlib.compress(self.buffer, 1)
                self.db.execute(
                    "INSERT INTO chunks(stamp,anchor,body) VALUES(?,?,?)",
                    (t, self.anchor, body),
                )
                self.total += len(body)
            while self.total > self.cap:
                rows = list(
                    self.db.execute(
                        "SELECT id,length(body) FROM chunks ORDER BY id LIMIT 12"
                    )
                )
                if not rows:
                    break
                self.db.execute("DELETE FROM chunks WHERE id<=?", (rows[-1][0],))
                self.total -= sum(v for _, v in rows)
            if self.minute != minute and online:
                summary = {
                    "t": t,
                    "radar": radar,
                    "net": [a["net"] for a in state["accounts"]],
                    "regime": state["regime"],
                }
                self.db.execute(
                    "INSERT OR REPLACE INTO minutes VALUES(?,?)",
                    (minute, zlib.compress(encode(summary))),
                )
                self.db.execute(
                    "DELETE FROM minutes WHERE slot<?", (minute - 30 * 1440,)
                )
        first = self.db.execute(
            "SELECT stamp FROM chunks WHERE anchor=1 ORDER BY id LIMIT 1"
        ).fetchone()
        summary = self.db.execute("SELECT min(slot),count(*) FROM minutes").fetchone()
        self.view = encode(
            {
                "online": online,
                "state": state,
                "radar": radar,
                "recording": record,
                "raw": self.total,
                "first": first[0] if first else None,
                "minutes": summary[1],
                "since": summary[0],
                "free": free,
                "cap": self.cap,
                "symbols": list(session.specs),
            }
        )
        self.buffer.clear()
        self.anchor = 0
        if self.minute != minute or not self.total or not self.recording or not record:
            self.begin(session)
        self.recording = record
        self.minute = minute
        self.saved = t


def dashboard(store):
    page = Path(__file__).with_name("market.html").read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ("/market", "/market.html"):
                return self.send_error(404)
            html = self.path.endswith(".html")
            data = page if html else store.view
            self.send_response(200)
            self.send_header(
                "Content-Type",
                ("text/html" if html else "application/json") + "; charset=utf-8",
            )
            self.send_header("Cache-Control", "private, no-store")
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    return Handler


async def run(store, specs):
    state = store.state
    session = Session(state, specs)
    for a in state["accounts"]:
        a.update(orders=[], queued=None)
    store.begin(session)
    start = clock()
    topics = [
        prefix + s
        for s in specs
        for prefix in ("orderbook.50.", "publicTrade.", "allLiquidation.", "tickers.")
    ]
    async with connect(
        "wss://stream.bybit.com/v5/public/linear",
        max_queue=512,
        compression=None,
        open_timeout=10,
        close_timeout=2,
    ) as ws:
        for i in range(0, len(topics), 20):
            await ws.send(json.dumps({"op": "subscribe", "args": topics[i : i + 20]}))
        ping = start
        while True:
            raw = await asyncio.wait_for(ws.recv(), timeout=12)
            msg = json.loads(raw)
            if msg.get("success") is False:
                raise ValueError(msg.get("ret_msg"))
            if not msg.get("topic"):
                continue
            now = clock()
            if abs(now - msg["ts"]) > 10000:
                raise ValueError("Lagged feed")
            session.handle(msg)
            store.buffer.extend(
                (
                    encode(msg)
                    if msg["topic"].startswith("publicTrade")
                    else raw.encode()
                )
                + b"\n"
            )
            if now - session.last < 1000:
                continue
            if now - ping > 15000:
                await ws.send('{"op":"ping"}')
                ping = now
            tick = {"pulse": now, "halt": store.path.with_suffix(".halt").exists()}
            store.buffer.extend(encode(tick) + b"\n")
            session.handle(tick)
            if now - store.saved >= 5000 or len(store.buffer) > 8000000:
                store.save(session, now)
            if now - start > 30000 and len(session.radar) < 20:
                raise ValueError("Incomplete depth feed")
            if now - start >= 6 * 3600000:
                store.save(session, now)
                return


async def collect(store):
    while True:
        try:
            specs = universe(store.state)
            await run(store, specs)
        except Exception:
            LOG.exception("Market feed interrupted")
            store.state["reconnects"] += 1
            store.state["gaps"] += 1
            store.view = encode({"online": False, "state": store.state, "radar": []})
            await asyncio.sleep(10)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=Path("/data/market.sqlite"))
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--checkpoint", type=int)
    args = parser.parse_args()
    if args.replay:
        db = sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)
        db.execute("BEGIN")
        state, count = replay(db, args.checkpoint)
        if args.checkpoint is None:
            current = json.loads(
                db.execute("SELECT payload FROM ledger WHERE id=1").fetchone()[0]
            )
            if current != state:
                raise ValueError("Recording does not match latest ledger")
            print("Ledger verified")
        print(count, state["updated"], [round(a["net"], 6) for a in state["accounts"]])
        return
    logging.basicConfig(level=logging.INFO)
    store = Store(args.db)
    with ThreadingHTTPServer(("0.0.0.0", 8767), dashboard(store)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        asyncio.run(collect(store))


if __name__ == "__main__":
    main()
