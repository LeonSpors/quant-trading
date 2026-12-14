"""Append-only observations. Released samples and day-level paired sign tests."""

import json
import math
from collections import defaultdict

from discovery_rules import (
    DAY,
    HORIZONS,
    MINUTE,
    NAMES,
    RULES,
    WINDOW,
    advance,
    event,
    features,
    signals,
)


def dump(v):
    return json.dumps(v, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def setup(db, t, sha):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY,body TEXT);
    CREATE TABLE IF NOT EXISTS tape(t INTEGER PRIMARY KEY,body TEXT);
    CREATE TABLE IF NOT EXISTS events(t INTEGER,i INTEGER,symbol TEXT,side INTEGER,regime TEXT,delay INTEGER,PRIMARY KEY(t,i));
    CREATE TABLE IF NOT EXISTS outcomes(t INTEGER,i INTEGER,h INTEGER,leg INTEGER,result TEXT,PRIMARY KEY(t,i,h,leg));
    CREATE INDEX IF NOT EXISTS by_account ON outcomes(i,h,leg,t);
    CREATE TABLE IF NOT EXISTS reviews(week INTEGER PRIMARY KEY,stamp INTEGER,body TEXT,receipt TEXT);
    """)
    row = db.execute("SELECT body FROM state WHERE id=1").fetchone()
    if row:
        s = json.loads(row[0])
        if s["sha"] != sha:
            raise ValueError("Frozen experiment changed")
        return s
    s = {
        "start": t,
        "sha": sha,
        "last": 0,
        "bar": 0,
        "prev": {},
        "active": [],
        "next": [0] * 6,
        "pnl": [[0.0, 0.0] for _ in NAMES],
        "gaps": 0,
        "missing": 0,
        "bars": 0,
        "breadth": None,
        "regime": "Start",
        "ready": False,
    }
    save(db, s)
    return s


def save(db, s):
    db.execute("INSERT OR REPLACE INTO state VALUES(1,?)", (dump(s),))


def tick(db, s, t, q, reset=False):
    if t <= s["last"]:
        return False
    start = s["start"]
    if reset or (s["last"] and t - s["last"] > 15000):
        s["gaps"] += 1
        s["prev"] = {}
        s["ready"] = False
    s["last"] = t
    dirty = False
    for e in s["active"][:]:
        for j, leg in enumerate(e["legs"]):
            pnl = s["pnl"][e["i"]]
            capital = 100 + pnl[j] - 12 * (t - start) / (365 * DAY)
            for h, r in advance(leg, t, q.get(e["symbol"]), e["side"], capital):
                db.execute(
                    "INSERT INTO outcomes VALUES(?,?,?,?,?)",
                    (e["t"], e["i"], h, j, dump(r) if r else None),
                )
                if h == 15 and r:
                    pnl[j] += r["net"]
                dirty = True
        if all(l["h"] == len(HORIZONS) for l in e["legs"]):
            s["active"].remove(e)
    if t // MINUTE > s["bar"] // MINUTE:
        old = s["prev"] if abs(t - s["bar"] - MINUTE) <= 10000 else {}
        rows = features(t, q, old)
        picks, breadth, regime = signals(rows)
        ready = bool(
            old and rows.get("BTCUSDT", {}).get("move") is not None and len(rows) >= 6
        )
        if not ready:
            s["missing"] += 1
        s.update(
            bar=t,
            bars=s["bars"] + 1,
            prev=rows,
            breadth=breadth,
            regime=regime,
            ready=ready,
        )
        db.execute(
            "INSERT INTO tape VALUES(?,?)",
            (
                t,
                dump(
                    {"rows": rows, "regime": regime, "breadth": breadth, "ready": ready}
                ),
            ),
        )
        for i, pick in enumerate(picks):
            if not ready or not pick or t < s["next"][i]:
                continue
            if any(
                0 < boundary - t <= 80 * MINUTE
                for boundary in (start + WINDOW, start + 2 * WINDOW)
            ):
                continue
            e = event(i, t, pick, regime)
            db.execute(
                "INSERT INTO events VALUES(?,?,?,?,?,?)",
                (t, i, e["symbol"], e["side"], regime, e["delay"]),
            )
            s["active"].append(e)
            s["next"][i] = t + 80 * MINUTE
        dirty = True
    save(db, s)
    return dirty


def inference(daily):
    # Exact two-sided sign test and Wilson interval for the positive day share.
    values = [v for v in daily.values() if v != 0]
    n = len(values)
    k = sum(v > 0 for v in values)
    if not n:
        return {"days": 0, "p": None, "interval": None}
    z = 1.96
    center = (k + z * z / 2) / (n + z * z)
    width = z * math.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    prob = None
    if n >= 10:
        tail = sum(math.comb(n, j) for j in range(min(k, n - k) + 1)) / 2**n
        prob = min(1.0, 2 * tail * len(NAMES) * len(HORIZONS))
    return {"days": n, "p": prob, "interval": [center - width, center + width]}


def cell(pairs):
    days = defaultdict(float)
    for t, a, b in pairs:
        days[t // DAY] += a["net"] - b["net"]
    n = len(pairs)
    return dict(
        n=n,
        edge=sum(days.values()) / n if n else None,
        gross=sum(a["gross"] for _, a, _ in pairs) / n if n else None,
        net=sum(a["net"] for _, a, _ in pairs) / n if n else None,
        mae=min((a["mae"] for _, a, _ in pairs), default=None),
        **inference(days),
    )


def account(records, ops):
    vals = [r for r in records if r]
    sums = {
        k: sum(r[k] for r in vals) for k in ("gross", "fees", "slip", "funding", "net")
    }
    equity = peak = 100
    dd = 0
    for r in vals:
        equity += r["net"]
        peak = max(peak, equity)
        dd = max(dd, 1 - equity / peak)
    return dict(
        **sums,
        ops=ops,
        balance=equity - ops,
        closed=len(vals),
        missing=len(records) - len(vals),
        dd=dd,
    )


def period(db, name, start, end):
    buckets = [[] for _ in NAMES]
    for t, i, regime, h, a, b in db.execute(
        """SELECT e.t,e.i,e.regime,a.h,a.result,b.result FROM events e
    LEFT JOIN outcomes a ON e.t=a.t AND e.i=a.i AND a.leg=0
    LEFT JOIN outcomes b ON e.t=b.t AND e.i=b.i AND b.h=a.h AND b.leg=1
    WHERE e.t>=? AND e.t<? ORDER BY e.t""",
        (start, end),
    ):
        buckets[i].append(
            (t, regime, h, json.loads(a) if a else None, json.loads(b) if b else None)
        )
    counts = dict(
        db.execute(
            "SELECT i,count(*) FROM events WHERE t>=? AND t<? GROUP BY i", (start, end)
        )
    )
    ops = 12 * (end - start) / (365 * DAY)
    rows = []
    for i, items in enumerate(buckets):
        cells = []
        for horizon in HORIZONS:
            pairs = [(t, a, b) for t, _, h, a, b in items if h == horizon and a and b]
            cells.append(cell(pairs))
        regimes = {
            r: cell(
                [(t, a, b) for t, v, h, a, b in items if h == 15 and r == v and a and b]
            )
            for r in ("Trend", "Seitwärts", "Stress")
        }
        books = []
        for j in (0, 1):
            records = [
                json.loads(r) if r else None
                for (r,) in db.execute(
                    "SELECT result FROM outcomes WHERE t>=? AND t<? AND i=? AND h=15 AND leg=? ORDER BY t",
                    (start, end, i, j),
                )
            ]
            books.append(account(records, ops))
        rows.append(
            {
                "name": NAMES[i],
                "rule": RULES[i],
                "signals": counts.get(i, 0),
                "cells": cells,
                "regimes": regimes,
                "book": books[0],
                "control": books[1],
            }
        )
    recent = [
        {
            "t": t,
            "name": NAMES[i],
            "symbol": s,
            "side": side,
            "regime": regime,
            "delay": delay,
        }
        for t, i, s, side, regime, delay in db.execute(
            "SELECT * FROM events WHERE t>=? AND t<? ORDER BY t DESC LIMIT 20",
            (start, end),
        )
    ]
    return {"name": name, "start": start, "end": end, "rows": rows, "recent": recent}


def release(db, s):
    t = s["last"] + 1
    start = s["start"]
    cut = start + WINDOW
    unlock = cut + WINDOW
    sealed = cut <= t < unlock
    training = period(db, "Entwicklung", start, min(cut, t))
    periods = [training]
    if t >= unlock:
        periods.extend(
            [period(db, "Blindtest", cut, unlock), period(db, "Gesamt", start, t)]
        )
    return {
        "periods": periods,
        "sealed": sealed,
        "cut": cut,
        "unlock": unlock,
        "horizons": HORIZONS,
    }
