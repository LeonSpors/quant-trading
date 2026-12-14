"""Private discovery collector. No exchange credentials or trading endpoints."""

import hashlib
import json
import socket
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from discovery_rules import DAY, MINUTE, WINDOW
from discovery_study import dump, release, save, setup, tick
from profit_tape import Clock, Tape

DB = "/data/discovery.db"
STATE = {}
LOCK = threading.Lock()


def fingerprint():
    return hashlib.sha256(
        b"".join(
            Path(__file__).with_name(k + ".py").read_bytes().replace(b"\r\n", b"\n")
            for k in (
                "discovery_rules",
                "discovery_study",
                "profit_tape",
                "mission_feed",
                "lab_book",
                "lab_signals",
            )
        )
    ).hexdigest()


def question(data):
    rows = data["periods"][0]["rows"]
    parts = []
    for name, r in zip(
        ("LiqReversal", "Squeeze", "Funding", "SpotLead", "Flow", "CrossCoin"), rows
    ):
        c = r["cells"][2]
        parts.append(
            name
            + " "
            + (str(c["n"]) + "/" + str(round(c["edge"] * 10000)) if c["n"] else "–")
        )
    return (
        "Discovery ETH/Altcoins 15min Entwicklung. Paare/Ø Vorteil in 0,0001 USD netto ggü. zufällig verzögertem Einstieg: "
        + ", ".join(parts)
        + ". Priorisiere eine Hypothese, erkläre Mechanismus, Gegenargument, negative Befunde und nächsten unabhängigen Test. Keine Empfehlung."
    )


def claim(db, data, t):
    if not data or data["gap"] or data["sealed"] or t - data["updated"] > 20000:
        return None
    age = t - data["start"]
    if age < DAY or age >= WINDOW:
        return None
    week = (age - DAY) // (7 * DAY)
    if not any(r["cells"][2]["n"] for r in data["periods"][0]["rows"]):
        return None
    q = question(data).replace("Discovery ", f"Discovery W{week + 1} ")
    if len(q) > 400:
        return None
    if db.execute(
        "INSERT OR IGNORE INTO reviews VALUES(?,?,?,NULL)", (week, t, q)
    ).rowcount:
        return {"week": week, "question": q}
    return None


def collect(db, clock, tape, s):
    global STATE
    restarts = tape.restarts
    published = None
    while True:
        t = clock.read()
        valid = clock.synced and abs(t - clock.synced) < 1200000
        q = tape.snapshot(t, t - MINUTE) if valid else {}
        with db:
            dirty = tick(db, s, t, q, tape.restarts != restarts)
        restarts = tape.restarts
        if dirty or not published:
            published = release(db, s)
        with LOCK:
            STATE = dict(
                **published,
                updated=t,
                start=s["start"],
                sha=s["sha"],
                gaps=s["gaps"],
                missing=s["missing"],
                bars=s["bars"],
                bar=s["bar"],
                live=list(s["prev"].values()),
                breadth=s["breadth"],
                regime=s["regime"],
                gap=not valid
                or len([k for k in q if not k.startswith("@")]) < 6
                or not s["ready"],
                reviews=[
                    {"stamp": a, "question": b, "receipt": json.loads(c) if c else None}
                    for a, b, c in db.execute(
                        "SELECT stamp,body,receipt FROM reviews ORDER BY stamp DESC"
                    )
                ],
            )
        time.sleep(max(0.1, 5 - (clock.read() - t) / 1000))


class Handler(BaseHTTPRequestHandler):
    def send_json(self, v):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "private, no-store")
        self.end_headers()
        self.wfile.write(dump(v).encode())

    def do_GET(self):
        if self.path != "/discovery":
            return self.send_error(404)
        with LOCK:
            data = STATE
        if not data or abs(time.time() * 1000 - data["updated"]) > 30000:
            return self.send_error(503)
        self.send_json(data)

    def do_POST(self):
        if (
            self.path not in ("/review", "/receipt")
            or self.client_address[0] not in socket.gethostbyname_ex("gateway")[2]
        ):
            return self.send_error(403)
        with LOCK:
            data = STATE
        db = sqlite3.connect(DB)
        try:
            with db:
                if self.path == "/review":
                    q = claim(db, data, int(time.time() * 1000))
                else:
                    body = json.loads(
                        self.rfile.read(min(65536, int(self.headers["Content-Length"])))
                    )
                    db.execute(
                        "UPDATE reviews SET receipt=? WHERE week=? AND receipt IS NULL",
                        (dump(body["receipt"]), body["week"]),
                    )
                    q = None
        finally:
            db.close()
        self.send_json(q or {})

    def log_message(self, *args):
        pass


def run():
    clock = Clock()
    clock.sync()
    threading.Thread(target=clock.refresh, daemon=True).start()
    tape = Tape()
    tape.start_all()
    db = sqlite3.connect(DB)
    db.execute("PRAGMA journal_mode=WAL")
    with db:
        s = setup(db, clock.read(), fingerprint())
        s["prev"] = {}
        s["ready"] = False
        save(db, s)
    server = ThreadingHTTPServer(("0.0.0.0", 8772), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    collect(db, clock, tape, s)


if __name__ == "__main__":
    run()
