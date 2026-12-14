"""Isolated forward paper experiments. No upstream accounts or trading credentials."""

import json
import logging
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from mission_feed import now
from profit_rules import MIN
from profit_study import advance, fingerprint, initial, public
from profit_tape import Clock, Tape

BODY = None
LOG = logging.getLogger(__name__)


def restore(db, t, digest):
    db.execute(
        "create table if not exists checkpoint(id integer primary key, data text)"
    )
    db.execute("create table if not exists audit(t integer primary key, data text)")
    row = db.execute("select data from checkpoint where id=1").fetchone()
    if row:
        d = json.loads(row[0])
        if d["sha"] != digest:
            raise ValueError("Frozen protocol changed. Use a new study volume.")
        return d
    d = initial(t, digest)
    save(db, d, {"protocol": digest})
    return d


def save(db, d, record):
    with db:
        db.execute(
            "insert or replace into checkpoint values(1,?)",
            (json.dumps(d, allow_nan=False),),
        )
        if record:
            db.execute(
                "insert or replace into audit values(?,?)",
                (d["updated"], json.dumps(record, allow_nan=False)),
            )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/profit":
            return self.send_error(404)
        body = BODY
        if not body:
            return self.send_error(503)
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "private, no-store")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def run():
    global BODY
    db = sqlite3.connect("/data/profit.db")
    clock = Clock()
    clock.sync()
    threading.Thread(target=clock.refresh, daemon=True).start()
    state = restore(db, clock.read(), fingerprint())
    tape = Tape()
    tape.start_all()
    server = ThreadingHTTPServer(("0.0.0.0", 8770), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    last = 0
    while True:
        t = clock.read()
        if t <= state["updated"]:
            time.sleep(0.2)
            continue
        synced = 0 <= now() - clock.synced < 3600000
        q = tape.snapshot(t, t - MIN) if synced else {}
        signal = advance(state, t, q)
        w = state["current"]
        if t - last >= 5000 or signal:
            spot = sum(s.startswith("@") for s in q)
            status = {
                "spot": spot,
                "linear": len(q) - spot,
                "gap": spot < 8 or len(q) - spot < 8,
                "reconnects": tape.restarts,
                "clock": clock.offset if synced else None,
            }
            sample = None
            if w and (signal or t // MIN != last // MIN):
                sample = {
                    "phase": len(state["completed"]),
                    "signal": signal,
                    "market": w["history"][-1] if w["history"] else None,
                    "values": [
                        [
                            a["gross"],
                            a["maker"],
                            a["taker"],
                            a["funding"],
                            a["slip"],
                            a.get("floating", 0),
                            a["fills"],
                            a["closed"],
                        ]
                        for pair in w["accounts"].values()
                        for a in pair
                    ],
                }
            save(db, state, sample)
            BODY = json.dumps(public(state, status), allow_nan=False).encode()
            last = t
        time.sleep(1)


if __name__ == "__main__":
    run()
