"""Independent paired spot books with five prospective latency scenarios."""

import json
import math
from collections import defaultdict

from smart_rules import DAY, DELAYS, NAMES, RULES, WINDOW

HOUR = 3600000


def dump(v):
    return json.dumps(v, allow_nan=False, separators=(",", ":"), ensure_ascii=False)


def setup(db, t, digest):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY,body TEXT);
    CREATE TABLE IF NOT EXISTS wallets(id TEXT PRIMARY KEY,first INTEGER,last INTEGER,n INTEGER);
    CREATE TABLE IF NOT EXISTS profiles(id TEXT PRIMARY KEY,stamp INTEGER,body TEXT);
    CREATE TABLE IF NOT EXISTS audit(day INTEGER,id TEXT,stamp INTEGER,score REAL,grade TEXT,net REAL,PRIMARY KEY(day,id));
    CREATE TABLE IF NOT EXISTS ledger(t INTEGER,i INTEGER,j INTEGER,leg INTEGER,result TEXT,PRIMARY KEY(t,i,j,leg));
    CREATE TABLE IF NOT EXISTS signals(t INTEGER,i INTEGER,body TEXT,PRIMARY KEY(t,i));
    CREATE TABLE IF NOT EXISTS reviews(week INTEGER PRIMARY KEY,stamp INTEGER,body TEXT,receipt TEXT);
    """)
    row = db.execute("SELECT body FROM state WHERE id=1").fetchone()
    if row:
        s = json.loads(row[0])
        if s["sha"] != digest:
            raise ValueError("Protocol changed")
        return s
    s = {
        "start": t,
        "sha": digest,
        "active": [],
        "next": [0] * 12,
        "capital": [[[100.0, 100.0] for _ in DELAYS] for _ in NAMES],
        "frozen": None,
        "interruptions": 0,
        "last": t,
    }
    save(db, s)
    return s


def save(db, s):
    db.execute("INSERT OR REPLACE INTO state VALUES(1,?)", (dump(s),))


def begin(db, s, t, i, f, other):
    if (
        not other
        or any(e["i"] == i for e in s["active"])
        or s["next"][i] > t
        or any(
            0 < boundary - t <= 70 * 60000
            for boundary in (s["start"] + WINDOW, s["start"] + 2 * WINDOW)
        )
    ):
        return False
    s["next"][i] = t + 70 * 60000
    record = {"t": t, "i": i, "source": f, "control": other}
    db.execute("INSERT INTO signals VALUES(?,?,?)", (t, i, dump(record)))
    record["legs"] = [[{}, {}] for _ in DELAYS]
    s["active"].append(record)
    return True


def execute(leg, t, after, quote, capital):
    selling = "entry" in leg
    when = after + HOUR if selling else after
    if t < when:
        return None
    if t - when > 120000:
        return {"missing": True}
    if t - when > 15000:
        if not selling:
            return {"missing": True}
        leg["gap"] = True
    if not quote:
        return None
    book, step, minimum, minqty = quote
    if not when <= book.stamp <= t or t - book.stamp > 4000:
        return None
    mid = (book.bid + book.ask) / 2
    qty = (
        leg["qty"]
        if selling
        else math.floor(min(50, 0.5 * capital) / book.ask / step) * step
    )
    if qty <= 0 or qty < minqty or qty * book.bid < minimum:
        if selling:
            leg["gap"] = True
            return None
        return {"missing": True}
    price = book.sweep(-qty if selling else qty)
    if not price:
        return None
    price *= 0.9999 if selling else 1.0001
    if not selling:
        leg.update(entry=t, qty=qty, price=price, mid=mid)
        return None
    gross = qty * (mid - leg["mid"])
    fees = 0.001 * qty * (price + leg["price"])
    slip = gross - qty * (price - leg["price"])
    return dict(
        **leg,
        exit=t,
        close=price,
        gross=gross,
        fees=fees,
        slip=slip,
        net=gross - slip - fees,
    )


def advance(db, s, t, books, latest):
    dirty = False
    for e in s["active"][:]:
        for j, legs in enumerate(e["legs"]):
            for k, leg in enumerate(legs):
                if leg.get("done"):
                    continue
                source = e["control" if k else "source"]
                c = source["coin"]
                after = e["t"] + DELAYS[j] * 1000
                balances = s["capital"][e["i"]][j]
                opened = "entry" in leg
                r = execute(
                    leg,
                    t,
                    after,
                    books.get(c),
                    balances[k] - 12 * (t - s["start"]) / (365 * DAY),
                )
                if not opened and "entry" in leg:
                    dirty = True
                if r is None:
                    continue
                if not r.get("missing"):
                    balances[k] += r["net"]
                    r["lag"] = r["entry"] - source["time"]
                    r["basis"] = r["price"] / source["price"] - 1
                    ref = latest.get(c)
                    if ref and 0 <= t - ref[0] <= 15000:
                        r["reference"] = ref[1] / source["price"] - 1
                db.execute(
                    "INSERT INTO ledger VALUES(?,?,?,?,?)",
                    (e["t"], e["i"], j, k, dump(r)),
                )
                leg["done"] = True
                dirty = True
        if all(l.get("done") for pair in e["legs"] for l in pair):
            s["active"].remove(e)
    return dirty


def book(rows, ops):
    good = [r for r in rows if not r.get("missing")]
    total = {k: sum(r[k] for r in good) for k in ("gross", "fees", "slip", "net")}
    peak = balance = 100.0
    dd = 0
    for r in good:
        balance += r["net"]
        peak = max(peak, balance)
        dd = max(dd, 1 - balance / peak)
    return dict(
        **total,
        closed=len(good),
        ops=ops,
        balance=balance - ops,
        dd=dd,
        missing=sum(bool(r.get("missing") or r.get("gap")) for r in rows),
    )


def stats(items, ops):
    primary = book([p[0] for p in items.values() if 0 in p], ops)
    control = book([p[1] for p in items.values() if 1 in p], ops)
    days = defaultdict(float)
    sample = []
    for stamp, p in items.items():
        if len(p) < 2 or any(x.get("missing") or x.get("gap") for x in p.values()):
            continue
        days[stamp // DAY] += p[0]["net"] - p[1]["net"]
        sample.append(p[0])
    n = len(sample)
    count = sum(v != 0 for v in days.values())
    positive = sum(v > 0 for v in days.values())
    p = None
    if count >= 10:
        p = min(
            1.0,
            120
            * (
                sum(
                    math.comb(count, k)
                    for k in range(min(positive, count - positive) + 1)
                )
                / 2**count
            ),
        )

    def avg(key):
        a = [x[key] for x in sample if key in x]
        return sum(a) / len(a) if a else None

    return {
        "book": primary,
        "control": control,
        "n": n,
        "edge": sum(days.values()) / n if n else None,
        "lag": avg("lag"),
        "basis": avg("basis"),
        "ref": avg("reference"),
        "days": count,
        "p": p,
    }


def period(db, start, end, name):
    groups = defaultdict(lambda: defaultdict(dict))
    for t, i, j, k, r in db.execute(
        "SELECT * FROM ledger WHERE t>=? AND t<? ORDER BY t", (start, end)
    ):
        groups[i, j][t][k] = json.loads(r)
    counts = dict(
        db.execute(
            "SELECT i,count(*) FROM signals WHERE t>=? AND t<? GROUP BY i", (start, end)
        )
    )
    ops = 12 * (end - start) / (365 * DAY)
    rows = [
        {
            "name": n,
            "rule": RULES[i],
            "count": counts.get(i, 0),
            "delays": [stats(groups[i, j], ops) for j in range(5)],
        }
        for i, n in enumerate(NAMES)
    ]
    recent = [
        json.loads(r[0])
        for r in db.execute(
            "SELECT body FROM signals WHERE t>=? AND t<? ORDER BY t DESC LIMIT 20",
            (start, end),
        )
    ]
    return {"name": name, "start": start, "end": end, "rows": rows, "recent": recent}


def release(db, s, t):
    start = s["start"]
    cut = start + WINDOW
    unlock = cut + WINDOW
    periods = [period(db, start, min(t, cut), "Entwicklung")]
    if t >= unlock:
        periods.extend(
            [period(db, cut, unlock, "Blindtest"), period(db, start, t, "Gesamt")]
        )
    return {
        "periods": periods,
        "cut": cut,
        "unlock": unlock,
        "sealed": cut <= t < unlock,
        "delays": DELAYS,
    }
