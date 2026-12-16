"""Private, read-only analysis of a completed archive, independent replay storage."""

import hashlib
import json
import threading
import time
import traceback
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from history import ROOT, space
from history_wallet import DAY, FIRST, MIN, connect, download, manifest
from mirror import load, store
from mirror_data import cohort, collect, events, funding, save_day, schema
from risklab_engine import new, run
from risklab_report import daily, report

state = {}
guard = threading.Lock()
ledger = b""


def publish(**values):
    with guard:
        state.update(values, stamp=int(time.time() * 1000))


def snapshot(s):
    global ledger
    ledger = b"".join(
        (json.dumps({"mode": a["mode"], **p}, separators=(",", ":")) + "\n").encode()
        for a in s["accounts"]
        for p in a["journal"]
    )
    publish(replay=report(s))


def track(db, s, people):
    positions = [
        {"position": p} for a in s["accounts"] for p in a["positions"].values()
    ]
    pending = [
        (row[0], True)
        for key, rows in s["queue"].items()
        if not key.startswith("d")
        for row in rows
    ]
    return events(db, {"accounts": positions, "pending": pending}, people)


def replay(db, legs, digest):
    schema(db)
    if load(db, "plan") not in (digest, None):
        raise ValueError("protocol changed")
    store(db, "plan", digest)
    s = load(db, "risk") or new()
    snapshot(s)
    if s["days"] >= 365:
        return
    file = ROOT / "fills.parquet"
    for row in manifest()[s["days"] :]:
        start = time.monotonic()
        index = s["days"]
        day = FIRST + DAY * index
        file.unlink(missing_ok=True)
        space()
        publish(stage="Funding")
        rates = funding(day)
        people = cohort(db, day)
        publish(stage="Download")
        download(row, file, space)
        publish(stage="Positionen")
        bars, n = collect(db, file, day)
        batch = track(db, s, people)
        s["legs"] = [c[: index + 1] for c in legs]
        publish(stage="Simulation")
        run(s, day // MIN, batch, people, bars, rates, index == 364)
        s["wallets"] = len(people)
        s["fills"] += n
        db.execute("begin")
        save_day(db, day, file)
        s["seconds"] = round(time.monotonic() - start)
        store(db, "risk", s)
        db.execute("commit")
        file.unlink()
        snapshot(s)
        time.sleep(2)


def worker():
    while True:
        try:
            publish(stage="Archiv", error=None)
            with urllib.request.urlopen("http://mirror:8775/mirror", timeout=10) as r:
                history = json.load(r)["history"]
            result, legs = daily(history)
            digest = hashlib.sha256(
                json.dumps(legs).encode()
                + b"".join(
                    p.read_bytes() for p in sorted(Path(__file__).parent.glob("*.py"))
                )
            ).hexdigest()
            publish(daily=result, digest=digest, start=FIRST)
            with connect(ROOT) as db:
                replay(db, legs, digest)
            publish(stage="Fertig")
            return
        except Exception as exc:  # noqa: BLE001 - retry from the committed day
            traceback.print_exc()
            publish(error=type(exc).__name__)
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
        elif self.path == "/risklab":
            with guard:
                data = state.copy()
            raw = json.dumps(data, allow_nan=False, separators=(",", ":")).encode()
        elif self.path == "/risk-trades":
            raw = ledger
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header(
            "Content-Type",
            "application/x-ndjson"
            if self.path == "/risk-trades"
            else "application/json",
        )
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    threading.Thread(target=worker, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", 8776), Handler).serve_forever()
