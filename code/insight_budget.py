"""One persistent reservation per request, including manual questions."""

import json
import math
import sqlite3
import time
from datetime import UTC, datetime
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path("/run/research")
DB = "/data/intelligence.db"
CAP = 10000000
# Integer micro-euros. Conservative 1.15 EUR per USD includes a conversion and tax buffer.
RATE = 115
LIMITS = {
    "daily": (1500, "low", 8),
    "context": (800, "low", 7),
    "weekly": (3500, "medium", 7),
    "proposal": (3500, "high", 5),
    "critique": (2000, "medium", 7),
    "anomaly": (1200, "low", 8),
    "monthly": (5000, "high", 8),
    "chat": (1800, "low", 10),
}


def month(t):
    return datetime.fromtimestamp(t, UTC).strftime("%Y-%m")


def euro(usd_micro):
    return math.ceil(usd_micro * RATE / 100)


def dump(v):
    return json.dumps(v, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def connect(path=DB):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    return db


def setup(db):
    db.executescript("""
 CREATE TABLE IF NOT EXISTS calls(
 id TEXT PRIMARY KEY,period TEXT,stamp INTEGER,kind TEXT,question TEXT,
 estimate INTEGER,reserved INTEGER,usd INTEGER,charged INTEGER,status TEXT,
 incoming INTEGER,outgoing INTEGER,result TEXT);
 CREATE INDEX IF NOT EXISTS ledger_period ON calls(period);
 CREATE TABLE IF NOT EXISTS state(name TEXT PRIMARY KEY,payload TEXT);
 CREATE TABLE IF NOT EXISTS history(day INTEGER PRIMARY KEY,payload TEXT);
 """)


def get_state(db, k, default=None):
    row = db.execute("SELECT payload FROM state WHERE name=?", (k,)).fetchone()
    return json.loads(row[0]) if row else default


def put(db, k, v):
    db.execute("INSERT OR REPLACE INTO state VALUES(?,?)", (k, dump(v)))


def credentials():
    try:
        cfg = json.loads((ROOT / "provider.json").read_text())
        key = (ROOT / "key").read_text().strip()
        url = urlsplit(cfg["url"])
        if (
            url.scheme == "https"
            and url.hostname
            and not url.username
            and key
            and key.isascii()
            and not any(c.isspace() for c in key)
        ):
            return cfg, key
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


def budget(db, t):
    row = db.execute(
        """SELECT count(*) n,coalesce(sum(reserved),0) held,coalesce(sum(charged),0) spent,
 coalesce(sum(usd),0) usd,coalesce(sum(incoming),0) incoming,coalesce(sum(outgoing),0) outgoing
 FROM calls WHERE period=?""",
        (month(t),),
    ).fetchone()
    return dict(
        row,
        period=month(t),
        remaining=max(0, CAP - row["held"] - row["spent"]),
        cap=CAP,
        rate=RATE / 100,
    )


def estimate(payload):
    # Bound text by UTF-8 bytes plus protocol framing. Allow the 30-minute write rate.
    size = len(dump(payload).encode())
    if size > 24000:
        raise ValueError("Snapshot too large")
    output = payload["max_output_tokens"]
    return euro((size // 3 + 256) * 8 + output * 40), euro(
        (size + 1024) * 10 + output * 40
    )


def reserve(db, t, uid, kind, payload, question=""):
    expected, hold = estimate(payload)
    with db:
        db.execute("BEGIN IMMEDIATE")
        b = budget(db, t)
        if (
            kind == "anomaly"
            and db.execute(
                "SELECT COUNT(*) FROM calls WHERE period=? AND kind='anomaly'",
                (b["period"],),
            ).fetchone()[0]
            >= 10
        ):
            return "rate"
        if b["held"] + b["spent"] + hold > LIMITS[kind][2] * 1000000:
            return "budget"
        if (
            kind == "chat"
            and db.execute(
                "SELECT count(*) FROM calls WHERE kind='chat' AND stamp>?", (t - 60,)
            ).fetchone()[0]
            >= 3
        ):
            return "rate"
        row = db.execute(
            "INSERT OR IGNORE INTO calls(id,period,stamp,kind,question,estimate,reserved,status) VALUES(?,?,?,?,?,?,?,'pending')",
            (uid, b["period"], t, kind, question, expected, hold),
        )
        return "pending" if row.rowcount else "duplicate"


def settle(db, uid, status, usage=None, result=None, free=False):
    # A timeout can still be billable. Keep unresolved reservations through month end.
    usd = charged = incoming = outgoing = None
    if free:
        usd = charged = 0
    if usage is not None:
        incoming = usage["input_tokens"]
        outgoing = usage["output_tokens"]
        details = usage.get("input_tokens_details") or {}
        cached = details.get("cached_tokens", 0)
        writes = details.get("cache_write_tokens", 0)
        if (
            not all(
                type(v) is int and v >= 0 for v in [incoming, outgoing, cached, writes]
            )
            or cached + writes > incoming
        ):
            raise ValueError("Invalid usage")
        usd = math.ceil(
            8 * (incoming - cached - writes)
            + 0.4 * cached
            + 10 * writes
            + 40 * outgoing
        )
        charged = euro(usd)
    with db:
        db.execute(
            """UPDATE calls SET status=?,usd=?,charged=?,incoming=?,outgoing=?,result=?,
  reserved=CASE WHEN ? IS NULL THEN reserved ELSE 0 END WHERE id=? AND status='pending'""",
            (
                status,
                usd,
                charged,
                incoming,
                outgoing,
                dump(result) if result else None,
                charged,
                uid,
            ),
        )


def send(cfg, key, payload):
    url = urlsplit(cfg["url"])
    conn = HTTPSConnection(url.hostname, timeout=85)
    try:
        conn.request(
            "POST",
            url.path,
            body=dump(payload).encode(),
            headers={
                "Authorization": "Bearer " + key,
                "Content-Type": "application/json",
            },
        )
        res = conn.getresponse()
        if res.status != 200:
            return res.status, {}
        return res.status, json.loads(res.read(1000000))
    finally:
        conn.close()


def invoke(db, uid, kind, payload, access, check, question="", transport=send):
    status = reserve(db, int(time.time()), uid, kind, payload, question)
    if status != "pending":
        return status, None
    usage = None
    try:
        code, raw = transport(*access, payload)
        if code != 200:
            status = "HTTP " + str(code)
            settle(db, uid, status, free=code in (400, 401, 403, 404, 422, 429))
            return status, None
        usage = raw.get("usage")
        if not usage:
            raise ValueError("No receipt")
        if raw.get("status") != "completed":
            settle(db, uid, "incomplete", usage)
            return "incomplete", None
        text = next(
            v["text"]
            for item in raw["output"]
            if item["type"] == "message"
            for v in item["content"]
            if v["type"] == "output_text"
        )
        result = check(json.loads(text))
        settle(db, uid, "ok", usage, result)
        return "ok", result
    except (
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        StopIteration,
        HTTPException,
        OSError,
        OverflowError,
    ):
        try:
            settle(db, uid, "invalid" if usage else "uncertain", usage)
        except (ValueError, KeyError, TypeError):
            settle(db, uid, "uncertain")
        return "failed", None
