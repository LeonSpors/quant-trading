"""UTC reports and guarded, paired paper strategy changes."""

import json
import logging
import math
import os
import sqlite3
import time
from contextlib import closing
from datetime import UTC, datetime
from urllib.parse import urlencode
from urllib.request import urlopen

from evolution import annotate, search
from lab_research import TARGET
from lab_signals import DAY

LOG = logging.getLogger(__name__)
MINUTE = 60000
SCHEMA = """
CREATE TABLE IF NOT EXISTS reports(day INTEGER PRIMARY KEY,payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS studies(day INTEGER PRIMARY KEY,payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS tournaments(day INTEGER PRIMARY KEY,payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS gaps(slot INTEGER PRIMARY KEY);
"""


def state(db):
    return json.loads(
        db.execute("SELECT payload FROM current WHERE id=1").fetchone()[0]
    )


def report(db, accounts, day, now):
    start = day * DAY
    end = start + DAY
    first = start // MINUTE
    rows = list(
        db.execute(
            "SELECT slot,values_json FROM points WHERE slot BETWEEN ? AND ? ORDER BY slot",
            (first - 1, first + 1439),
        )
    )
    prior = json.loads(rows.pop(0)[1]) if rows and rows[0][0] == first - 1 else None
    gap = db.execute(
        "SELECT 1 FROM gaps WHERE slot BETWEEN ? AND ? LIMIT 1",
        (first - 1, first + 1439),
    ).fetchone()
    complete = bool(now >= end and prior and len(rows) == 1440 and not gap)
    points = [json.loads(r[1]) for r in rows]
    events = [
        json.loads(r[0])
        for r in db.execute(
            "SELECT payload FROM events WHERE json_extract(payload,'$.t')>=? AND json_extract(payload,'$.t')<?",
            (start, end),
        )
    ]
    ranking = []
    for i, a in enumerate(accounts):
        base = (
            prior[i]
            if prior
            else 100
            if start <= a["started"]
            else points[0][i]
            if points
            else None
        )
        values = [p[i] for p in points]
        peak = base or 0
        dd = 0
        for v in values:
            peak = max(peak, v)
            dd = max(dd, 1 - v / max(0.01, peak))
        orders = [e for e in events if e["id"] == a["id"]]
        daily = values[-1] / base - 1 if values and base and base > 0 else None
        ranking.append(
            {
                "id": a["id"],
                "net": values[-1] if values else None,
                "daily": daily,
                "dd": dd,
                "hit": bool(complete and daily is not None and daily >= TARGET),
                "fees": sum(e.get("fee", 0) for e in orders),
                "funding": sum(e.get("amount", 0) for e in orders),
                "fills": sum("fee" in e for e in orders),
                "limits": sum(e["reason"] == "Limit" for e in orders),
            }
        )
    pairs = []
    for m, t in zip(ranking[::2], ranking[1::2]):
        diff = m["daily"] - t["daily"] if None not in (m["daily"], t["daily"]) else None
        pairs.append(
            {"pair": m["id"][0], "edge": diff, "saving": t["fees"] - m["fees"]}
        )
    ranking.sort(
        key=lambda a: a["daily"] if a["daily"] is not None else -math.inf, reverse=True
    )
    return annotate(
        {
            "day": day,
            "complete": complete,
            "minutes": len(rows),
            "ranking": ranking,
            "pairs": pairs,
            "hits": sum(a["hit"] for a in ranking),
        },
        events,
    )


def recent(db, limit=30):
    return [
        json.loads(r[0])
        for r in db.execute(
            "SELECT payload FROM reports ORDER BY day DESC LIMIT ?", (limit,)
        )
    ]


def notify(result):
    if os.getenv("LAB_TELEGRAM") != "1":
        return
    date = datetime.fromtimestamp(result["day"] * 86400, UTC).date()
    lines = [
        f"Paper · {date} UTC · "
        + (f"{result['hits']}/10 im Ziel" if result["complete"] else "Unvollständig")
    ]
    lines.extend(
        f"{a['id']} {a['daily']:+.3%}"
        for a in result["ranking"]
        if a["daily"] is not None
    )
    try:
        body = urlencode(
            {"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": "\n".join(lines)}
        ).encode()
        with urlopen(
            "https://api.telegram.org/bot"
            + os.environ["TELEGRAM_BOT_TOKEN"]
            + "/sendMessage",
            body,
            timeout=10,
        ) as response:
            if not json.load(response)["ok"]:
                raise ValueError()
    except (OSError, ValueError, KeyError):
        LOG.warning("Daily notification failed")


def cycle(db, now, run=search):
    day = now // DAY
    s = state(db)
    last = db.execute("SELECT max(day) FROM reports").fetchone()[0]
    for d in range(
        last + 1 if last is not None else s["accounts"][0]["started"] // DAY, day
    ):
        result = report(db, s["accounts"], d, now)
        with db:
            added = db.execute(
                "INSERT OR IGNORE INTO reports VALUES(?,?)",
                (d, json.dumps(result, allow_nan=False)),
            ).rowcount
        if added and d == day - 1:
            notify(result)
    if (
        now % DAY < 5 * MINUTE
        or db.execute("SELECT 1 FROM tournaments WHERE day=?", (day,)).fetchone()
    ):
        return
    prev = db.execute(
        "SELECT payload FROM tournaments WHERE day=?", (day - 1,)
    ).fetchone()
    inherited = json.loads(prev[0])["candidates"][:2] if prev else []
    study = run(day * DAY, s.get("slots", {}), recent(db, 30), inherited)
    with db:
        db.execute(
            "INSERT OR IGNORE INTO tournaments VALUES(?,?)",
            (day, json.dumps(study, allow_nan=False)),
        )


def worker(path):
    while True:
        try:
            with closing(sqlite3.connect(path)) as db:
                cycle(db, int(time.time() * 1000))
        except Exception:
            LOG.exception("Daily research failed, retrying")
        time.sleep(60)


def view(path):
    with closing(sqlite3.connect(path)) as db:
        db.execute("BEGIN")
        s = state(db)
        now = int(time.time() * 1000)
        row = db.execute(
            "SELECT payload FROM tournaments ORDER BY day DESC LIMIT 1"
        ).fetchone()
        history = recent(db)
        return {
            "today": report(db, s["accounts"], now // DAY, now),
            "days": history,
            "slots": s.get("slots", {}),
            "regime": s.get("regime"),
            "accounts": [
                {
                    k: a[k]
                    for k in ("id", "name", "qty", "status", "detail", "pending", "net")
                }
                for a in s["accounts"]
            ],
            "changes": [
                json.loads(r[0])
                for r in db.execute(
                    "SELECT payload FROM events WHERE json_extract(payload,'$.reason')='Strategiewechsel' AND json_extract(payload,'$.id') LIKE '%M' ORDER BY rowid DESC LIMIT 20"
                )
            ],
            "archive": [
                {
                    "day": day,
                    "plans": json.loads(raw),
                    "trials": count,
                    "regime": market,
                }
                for day, raw, count, market in db.execute(
                    "SELECT day,json_extract(payload,'$.plans'),json_array_length(payload,'$.candidates'),json_extract(payload,'$.regime') FROM tournaments ORDER BY day DESC LIMIT 14"
                )
            ],
            "prior_trials": db.execute(
                "SELECT sum(json_array_length(payload,'$.candidates')) FROM studies"
            ).fetchone()[0]
            or 0,
            "updated": s["updated"],
            "connected": s["connected"],
            "study": json.loads(row[0]) if row else None,
            "target": TARGET,
            "runs": db.execute("SELECT count(*) FROM tournaments").fetchone()[0],
            "trials": db.execute(
                "SELECT sum(json_array_length(payload,'$.candidates')) FROM tournaments"
            ).fetchone()[0]
            or 0,
        }
