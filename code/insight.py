"""Private, read-only research input with a separate paper ledger."""

import json
import re
import socket
import sqlite3
import threading
import time
import uuid
from contextlib import closing
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from insight_budget import (
    budget,
    connect,
    credentials,
    dump,
    estimate,
    get_state,
    invoke,
    put,
    setup,
)
from insight_paper import (
    CHOICES,
    DAY,
    ETH,
    advance,
    new_state,
    propose,
    public_quote,
    view,
)
from insight_research import clean, packet, payload, schedule, snapshot, totals
from lab_signals import request

QUEUE = threading.Lock()
TAPE = threading.Lock()


def now():
    return int(time.time())


def recent(db):
    items = []
    for r in db.execute("SELECT * FROM calls ORDER BY stamp DESC,rowid DESC LIMIT 50"):
        v = dict(r)
        if v["result"]:
            v["result"] = json.loads(v["result"])
        items.append(v)
    return items


def report(db, t):
    s = get_state(db, "sample")
    ledger = get_state(db, "paper", new_state())
    b = budget(db, t)
    start = get_state(db, "start", 0)
    api = (
        db.execute(
            "SELECT coalesce(sum(usd),0) FROM calls WHERE stamp>=?", (start,)
        ).fetchone()[0]
        / 1e6
    )
    paper = view(ledger, api)
    calls = recent(db)
    memory = [
        {
            "stamp": row["stamp"],
            "kind": row["kind"],
            "finding": json.loads(row["result"])["finding"],
        }
        for row in db.execute(
            "SELECT * FROM calls WHERE status='ok' AND kind NOT IN ('chat','context') ORDER BY stamp DESC LIMIT 40"
        )
    ]
    access = credentials()
    quote = None
    if s and t - s["time"] < 180 and access:
        data = packet(db, "chat", s, ledger, "?" * 400)
        try:
            expected, hold = estimate(payload(access[0], "chat", data))
            quote = {"expected": expected, "hold": hold}
        except ValueError:
            pass
    return {
        "updated": t * 1000,
        "configured": bool(access),
        "start": start,
        "budget": b,
        "quote": quote,
        "calls": calls,
        "memory": memory,
        "paper": paper,
        "context": get_state(db, "context"),
        "sample": s and s["time"],
        "gap": not s or t - s["time"] >= 180 or t - ledger["last"] > 90,
        "apiUSD": api,
        "platform": sum(a["operational"] for a in paper["accounts"]) - api,
        "summary": totals(s) if s else None,
    }


def analyze(db, kind, uid, access, s, question="", candidate=None):
    ledger = get_state(db, "paper", new_state())
    data = packet(db, kind, s, ledger, candidate if kind == "critique" else question)
    body = payload(access[0], kind, data)
    try:
        estimate(body)
    except ValueError:
        return "size"
    status, result = invoke(
        db, uid, kind, body, access, lambda v: clean(kind, v), question
    )
    if result and kind in ("daily", "context") and uid == f"context-{now() // 43200}":
        with db:
            put(
                db,
                "context",
                dict(
                    time=now(),
                    **{k: result[k] for k in ("regime", "exposure", "allow")},
                ),
            )
    if kind == "critique" and result:
        with TAPE, db:
            state = get_state(db, "paper", new_state())
            propose(
                state,
                now(),
                {k: candidate[k] for k in CHOICES},
                candidate["title"],
                result["approve"],
            )
            put(db, "paper", state)
    return status


def tasks(db, t, s):
    # A second, separate request sees only the proposed rule and market conditions.
    pending = db.execute("""SELECT id,result FROM calls AS c WHERE kind='proposal' AND status='ok'
 AND NOT EXISTS(SELECT 1 FROM calls AS r WHERE r.id='check-'||c.id)
 ORDER BY stamp LIMIT 1""").fetchone()
    if pending:
        yield "critique", "check-" + pending[0], json.loads(pending[1])
    for kind, uid in schedule(t, s):
        if not db.execute("SELECT 1 FROM calls WHERE id=?", (uid,)).fetchone():
            yield kind, uid, None


def research():
    with closing(connect()) as db:
        while True:
            try:
                s = snapshot()
                t = now()
                with db:
                    put(db, "sample", s)
                    db.execute(
                        "INSERT OR REPLACE INTO history VALUES(?,?)",
                        (t // DAY, dump(totals(s))),
                    )
                access = credentials()
                if access and not QUEUE.locked():
                    with QUEUE:
                        for kind, uid, candidate in tasks(db, t, s):
                            status = analyze(
                                db, kind, uid, access, s, candidate=candidate
                            )
                            if status not in ("budget", "size", "duplicate", "rate"):
                                break
            except (
                OSError,
                ValueError,
                TypeError,
                KeyError,
                IndexError,
                sqlite3.Error,
                HTTPException,
            ) as exc:
                print("Research paused", type(exc).__name__)
            time.sleep(60)


def paper_loop():
    spec = None
    expiry = 0
    with closing(connect()) as db:
        while True:
            try:
                if now() >= expiry:
                    spec = request("instruments-info", ETH)[0]
                    expiry = now() + 3600
                quote = public_quote(spec, now())
                with TAPE, db:
                    state = get_state(db, "paper", new_state())
                    advance(state, quote, get_state(db, "context"))
                    put(db, "paper", state)
            except (
                OSError,
                ValueError,
                TypeError,
                KeyError,
                IndexError,
                sqlite3.Error,
                HTTPException,
            ) as exc:
                print("Paper data unavailable", type(exc).__name__)
            time.sleep(15)


def manual(db, q):
    if (
        not isinstance(q, str)
        or not 1 <= len(q.strip()) <= 400
        or re.search(r"sk-[A-Za-z0-9_-]{12,}", q)
    ):
        return "invalid"
    if not QUEUE.acquire(blocking=False):
        return "busy"
    try:
        access = credentials()
        if not access:
            return "offline"
        s = get_state(db, "sample")
        if not s or now() - s["time"] >= 180:
            return "stale"
        return analyze(db, "chat", uuid.uuid4().hex, access, s, q.strip())
    finally:
        QUEUE.release()


class Handler(BaseHTTPRequestHandler):
    def emit(self, status, body):
        self.send_response(status)
        self.send_header("Cache-Control", "private, no-store")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(dump(body).encode())

    def do_GET(self):
        if self.path != "/intelligence":
            return self.send_error(404)
        with closing(connect()) as db:
            self.emit(200, report(db, now()))

    def do_POST(self):
        if self.path != "/ask":
            return self.send_error(404)
        if self.client_address[0] not in socket.gethostbyname_ex("gateway")[2]:
            return self.send_error(403)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 2048:
                raise ValueError
            q = json.loads(self.rfile.read(n))["question"]
            with closing(connect()) as db:
                status = manual(db, q)
        except (ValueError, TypeError, KeyError):
            status = "invalid"
        self.emit(200 if status == "ok" else 400, {"status": status})

    def log_message(self, *args):
        pass


def run():
    with closing(connect()) as db:
        setup(db)
        with db:
            if not get_state(db, "start"):
                put(db, "start", now())
        with db:
            db.execute("UPDATE calls SET status='uncertain' WHERE status='pending'")
    for target in [research, paper_loop]:
        threading.Thread(target=target, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", 8771), Handler).serve_forever()


if __name__ == "__main__":
    run()
