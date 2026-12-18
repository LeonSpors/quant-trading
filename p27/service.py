"""Single writer. No exchange order methods or signing wallets."""

import json
import sqlite3
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock, Thread

from .accounts import VENUES, balance, instruments, quote, valid
from .core import initial, market, revise, step, MAX_AGE


def clock():
    return time.time_ns() // 1000000


class Engine:
    def __init__(self, path):
        self.lock = Lock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.executescript("""
        pragma journal_mode=WAL;
        pragma synchronous=FULL;
        create table if not exists snapshots (venue text primary key, body text not null);
        create table if not exists journal (seq integer primary key, kind text, body text not null);
        create index if not exists kinds on journal(kind,seq);
        create table if not exists ticks (venue text,stamp integer,body text, primary key(venue,stamp));
        """)
        self.links = {}
        self.errors = {}
        with self.db:
            for v in VENUES:
                if not self.get(v):
                    wallets = [initial(v, n) for n in (120, 200)]
                    self.save(v, dict(accounts=wallets, history=[], gaps=0, quote=None))
                    for a in wallets:
                        self.record("revision", a)

    def get(self, v):
        row = self.db.execute(
            "select body from snapshots where venue=?", (v,)
        ).fetchone()
        return json.loads(row[0]) if row else None

    def save(self, v, d):
        self.db.execute(
            "insert or replace into snapshots values(?,?)", (v, json.dumps(d))
        )

    def record(self, k, x):
        self.db.execute(
            "insert into journal(kind,body) values(?,?)", (k, json.dumps(x))
        )

    def apply(self, v, q, now):
        with self.lock, self.db:
            d = self.get(v)
            frame = market(d["history"], q, now)
            d["gaps"] += int(frame[0])
            d["quote"] = q
            for a in d["accounts"]:
                event = step(a, frame, q[0])
                if event:
                    self.record("trade", event)
            self.db.execute("insert into ticks values(?,?,?)", (v, q[0], json.dumps(q)))
            self.save(v, d)
            self.errors.pop(v, None)

    def change(self, cmd):
        with self.lock, self.db:
            valid(isinstance(cmd, dict))
            for v in VENUES:
                d = self.get(v)
                for a in d["accounts"]:
                    if a["id"] == cmd.get("id"):
                        revise(a, cmd)
                        self.record("revision", dict(a, stamp=clock()))
                        self.save(v, d)
                        return
            raise ValueError()

    def view(self):
        with self.lock:
            now = clock()
            sources = []
            for v, details in VENUES.items():
                d = self.get(v)
                q = d["quote"]
                sources.append(
                    dict(
                        d,
                        **details,
                        venue=v,
                        link=self.links.get(v),
                        fresh=bool(
                            q and 0 <= now - q[0] <= MAX_AGE and not self.errors.get(v)
                        ),
                    )
                )

            def recent(kind):
                return [
                    json.loads(row[0])
                    for row in self.db.execute(
                        "select body from journal where kind=? order by seq desc limit 100",
                        (kind,),
                    )
                ]

            return dict(
                now=now,
                paper=True,
                venues=sources,
                trades=recent("trade"),
                revisions=recent("revision"),
            )


def collect(engine, v):
    check = 0
    while True:
        start = time.monotonic()
        try:
            if start >= check:
                instruments(v)
                check = start + 3600
            q = quote(v)
            # Buffer small positive clock skew, never consume a future observation.
            lead = q[0] - clock()
            if 0 < lead <= 2000:
                time.sleep(lead / 1000)
            engine.apply(v, q, clock())
        except Exception as exc:
            with engine.lock:
                engine.errors[v] = True
            print(v, "feed unavailable", type(exc).__name__, flush=True)
        time.sleep(max(1, 10 - (time.monotonic() - start)))


def observe(engine):
    while True:
        for v in VENUES:
            try:
                result = dict(usdc=balance(v), stamp=clock())
            except FileNotFoundError:
                result = None
            except Exception:
                result = dict(error=True)
            with engine.lock:
                engine.links[v] = result
        time.sleep(120)


class Handler(BaseHTTPRequestHandler):
    def handle_api(self):
        if self.path != "/paper":
            return self.send_error(404)
        if self.command == "POST":
            try:
                size = int(self.headers.get("Content-Length", 0))
                valid(
                    0 < size <= 1024
                    and self.headers.get("Content-Type") == "application/json"
                )
                self.server.engine.change(json.loads(self.rfile.read(size)))
            except (TypeError, ValueError, KeyError):
                return self.send_error(409)
        data = json.dumps(self.server.engine.view(), allow_nan=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = handle_api

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    import fcntl

    guard = open("/data/writer.lock", "a")
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
    engine = Engine("/data/paper.sqlite")
    server = ThreadingHTTPServer(("0.0.0.0", 8790), Handler)
    server.engine = engine
    for v in VENUES:
        Thread(target=collect, args=(engine, v), daemon=True).start()
    Thread(target=observe, args=(engine,), daemon=True).start()
    server.serve_forever()
