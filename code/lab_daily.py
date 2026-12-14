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

from lab_research import BASE, TARGET, features, search, signal
from lab_signals import DAY, QUARTER

LOG = logging.getLogger(__name__)
MINUTE = 60000
SCHEMA = """
CREATE TABLE IF NOT EXISTS reports(day INTEGER PRIMARY KEY,payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS studies(day INTEGER PRIMARY KEY,payload TEXT NOT NULL);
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
    return {
        "day": day,
        "complete": complete,
        "minutes": len(rows),
        "ranking": ranking,
        "pairs": pairs,
        "hits": sum(a["hit"] for a in ranking),
    }


def recent(db, limit=30):
    return [
        json.loads(r[0])
        for r in db.execute(
            "SELECT payload FROM reports ORDER BY day DESC LIMIT ?", (limit,)
        )
    ]


def reasons(study, days, changed):
    best = study["candidates"][0]
    day = study["end"] // DAY
    blocked = []
    if (
        len(days) < 7
        or any(
            not r["complete"] or r["day"] != day - 1 - i for i, r in enumerate(days[:7])
        )
        or changed > (day - 7) * DAY
    ):
        blocked.append("Sieben vollständige Tage mit derselben Strategie fehlen")
    else:
        rates = [
            math.prod(
                1 + next(a["daily"] for a in r["ranking"] if a["id"] == key)
                for r in days[:7]
            )
            for key in ("1M", "1T")
        ]
        if sum(rates) / 2 >= (1 + TARGET) ** 7:
            blocked.append("Paar 1 erreicht das Wochenziel")
    if best["train"]["entries"] < 15 or best["test"]["entries"] < 10:
        blocked.append("Zu wenige Einstiege")
    if (
        best["train"]["net"] <= 0
        or best["full"]["net"] <= 0
        or best["stress"]["net"] <= 0
    ):
        blocked.append("Verlust im Training, Gesamt- oder Stresstest")
    if best["test"]["daily"] < TARGET:
        blocked.append("Test unter 0,2 % täglich")
    if best["test"]["net"] <= study["incumbent"]["test"]["net"]:
        blocked.append("Bestehende Strategie im Test mindestens gleich gut")
    if max(best[k]["dd"] for k in ("full", "train", "test", "stress")) >= 0.15:
        blocked.append("Drawdown ab 15 %")
    return blocked


def adapt(db, model, now, halt):
    if not model or model["at"] // QUARTER != now // QUARTER:
        return
    s = db.state
    pair = db.lab.accounts[:2]
    day = now // DAY
    if (
        not halt
        and all(
            a["status"] == "running"
            and not a["qty"]
            and not a["pending"]
            and not a["halt"]
            and a["until"] <= now
            and a["decision"] == day
            for a in pair
        )
        and s.get("changed", 0) < (day - 7) * DAY
    ):
        row = db.db.execute(
            "SELECT payload FROM studies WHERE day=?", (day,)
        ).fetchone()
        if row:
            study = json.loads(row[0])
            if not study["blocked"] and study["incumbent"]["rule"] == s.get(
                "active", BASE
            ):
                new = study["candidates"][0]["rule"]
                s.update(active=new, changed=now)
                for a in pair:
                    a["name"] = f"{new['kind']} · {new['length']} × 4h"
                    db.lab.event(
                        a,
                        now,
                        "Strategiewechsel",
                        previous=study["incumbent"]["rule"],
                        rule=new,
                    )
    if "active" in s and model.get("rule") != s["active"]:
        model["choices"][0] = signal(
            s["active"], {k: features(p) for k, p in model["prices"].items()}
        )
        model["rule"] = s["active"]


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
        or db.execute("SELECT 1 FROM studies WHERE day=?", (day,)).fetchone()
    ):
        return
    study = run(day * DAY, s.get("active", BASE))
    study["blocked"] = reasons(study, recent(db, 7), s.get("changed", 0))
    with db:
        db.execute(
            "INSERT OR IGNORE INTO studies VALUES(?,?)",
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
            "SELECT payload FROM studies ORDER BY day DESC LIMIT 1"
        ).fetchone()
        history = recent(db)
        return {
            "today": report(db, s["accounts"], now // DAY, now),
            "days": history,
            "active": s.get("active", BASE),
            "changed": s.get("changed"),
            "updated": s["updated"],
            "connected": s["connected"],
            "study": json.loads(row[0]) if row else None,
            "target": TARGET,
            "runs": db.execute("SELECT count(*) FROM studies").fetchone()[0],
            "trials": db.execute(
                "SELECT sum(json_array_length(payload,'$.candidates')) FROM studies"
            ).fetchone()[0]
            or 0,
        }
