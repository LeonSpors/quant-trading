"""UTC portfolio replay. Signals use only completed candles and prior wallet ranks."""

import itertools
import math
from statistics import correlation

from risklab_engine import OPS, value
from risklab_report import metrics
from selection_engine import confirmed, update_price
from trail_engine import CASES, account, step

NAMES = ["Bestätigung", "Marktfilter", "Mix", "Mix mit Filter"]
MARKETS = ["BTC Trend", "ETH Gegenbewegung", "Marktpaar", "Paar mit Filter"]
COINS = ("BTC", "ETH")
CASES20 = [CASES[0], CASES[2]]


def market(c, capital, stress, old):
    return {
        "c": c,
        "cash": capital,
        "q": 0.0,
        "px": 0.0,
        "cost": 0.0,
        "trades": 0,
        "fee": ((0.0025 if old else 0.00045) + 0.0004) * (2 if stress else 1),
        "pending": False,
    }


def fresh(old=False, prior=None):
    s = {
        "days": 0,
        "fills": 0,
        "gaps": 0,
        "accounts": [],
        "books": [],
        "queue": {},
        "prices": {},
        "recent": {},
        "vol": {},
        "signals": [],
        "daily": {c: [] for c in COINS},
        "people": 0,
        "regimes": {"Long": 0, "Short": 0, "Pause": 0},
    }
    if prior:
        for k in ("daily", "recent", "prices", "vol"):
            s[k] = prior[k]
    for mode in CASES20:
        for name in MARKETS if old else NAMES + MARKETS:
            for lev in [2, 3] if name in NAMES else [1]:
                idx = None
                legs = []
                if name in NAMES:
                    idx = len(s["accounts"])
                    a = account(mode, lev, False)
                    a["cash"] = 50.0 if name in NAMES[2:] else 100.0
                    s["accounts"].append(a)
                if name not in NAMES[:2]:
                    for c in COINS:
                        solo = name in MARKETS[:2]
                        if solo and not name.startswith(c):
                            continue
                        size = 100.0 if solo else 50.0 if idx is None else 25.0
                        legs.append(market(c, size, mode == CASES[2], old))
                s["books"].append(
                    {
                        "name": name,
                        "lev": lev,
                        "mode": mode,
                        "idx": idx,
                        "legs": legs,
                        "gate": name in [NAMES[1], NAMES[3], MARKETS[3]],
                        "peak": 100.0,
                        "dd": 0.0,
                        "ops": 0.0,
                        "series": [100.0],
                        "blocked": 0,
                    }
                )
    return s


def regime(history):
    if len(history) < 8 or abs(history[-1] - history[-2]) >= 0.05 * history[-2]:
        return 0
    return (history[-1] > history[-8]) - (history[-1] < history[-8])


def direction(c, h):
    if c == "BTC":
        if len(h) < 21:
            return 0
        return (h[-1] > h[-21]) - (h[-1] < h[-21])
    if len(h) < 2:
        return 0
    r = h[-1] / h[-2] - 1
    return -1 if r >= 0.02 else 1 if r <= -0.02 else 0


def rebalance(p, px, desired, volume):
    delta = desired - p["q"]
    amount = abs(delta * px)
    if amount < 1e-8:
        return
    if desired and (amount < 10 or volume < amount * 10):
        return
    cost = amount * (p["fee"] + (0.002 if volume < amount * 10 else 0))
    p["cash"] -= cost
    p["cost"] += cost
    p["q"] = desired
    p["trades"] += 1


def move(p, bar, rate, prior, last):
    if p["q"]:
        funding = p["q"] * p["px"] * rate
        p["cash"] -= funding
        p["cost"] += funding
    if bar:
        o, _, _, close, _ = bar
        p["cash"] += p["q"] * (o - p["px"])
        if p["pending"] and not last:
            target = p["side"] * max(0, p["cash"]) / o
            if target * p["q"] <= 0:
                rebalance(p, o, 0, prior)
                if target:
                    rebalance(p, o, target, prior)
            p["pending"] = False
        p["cash"] += p["q"] * (close - o)
        p["px"] = close
    if last and p["q"]:
        rebalance(p, p["px"], 0, prior if bar else 0)


def mark(b, v):
    b["peak"] = max(b["peak"], v)
    b["dd"] = max(b["dd"], min(1, 1 - v / b["peak"]))


def run(s, start, signals, people, bars, rates, ticks=None, final=False, stride=1):
    side = regime(s["daily"]["BTC"])
    s["regimes"][{0: "Pause", 1: "Long", -1: "Short"}[side]] += 1
    for a in s["accounts"]:
        a["budget"] = max(0, value(a))
    for b in s["books"]:
        for p in b["legs"]:
            x = direction(p["c"], s["daily"][p["c"]])
            p.update(pending=True, side=x if not b["gate"] or x == side else 0)
    for m in range(start, start + 1440, stride):
        last = final and m == start + 1440 - stride
        changes = {(e[0], e[1]): e for e, _, _ in s["queue"].pop(str(m), [])}
        ready = confirmed(s, m, changes)
        filtered = [e for e in ready if e[3] * side > 0]
        for b in s["books"]:
            v = 0.0
            if b["idx"] is not None:
                a = s["accounts"][b["idx"]]
                if b["gate"] and not a["positions"]:
                    b["blocked"] += len(ready) - len(filtered)
                step(
                    a,
                    m,
                    bars,
                    rates,
                    changes,
                    filtered if b["gate"] else ready,
                    (0, 0, 1),
                    s["recent"],
                    ticks,
                    last,
                )
                v = value(a)
            for p in b["legs"]:
                c = p["c"]
                move(p, bars[c].get(m), rates[c].get(m, 0), s["recent"].get(c, 0), last)
                v += p["cash"]
            if m == start + 1440 - stride:
                fee = min(OPS, max(0, v))
                b["ops"] += fee
                if b["idx"] is not None:
                    a["cash"] -= fee
                else:
                    for p in b["legs"]:
                        p["cash"] -= fee / len(b["legs"])
                v -= fee
                b["series"].append(max(0, v))
            mark(b, v)
        for c, series in bars.items():
            update_price(s, c, m, series.get(m))
        for e in signals.get(m, []):
            uid, c, before, after, _, _, _, hours, reset = e
            ok = bool(
                uid in people
                and hours >= 4
                and after
                and (before * after <= 0 or reset)
            )
            if ok and s["recent"].get(c):
                s["signals"].append([m + 6, e, bars[c][m][3]])
            s["queue"].setdefault(str(m + 1), []).append([e, ok, m])
    for c in COINS:
        if not bars[c]:
            raise ValueError("empty day")
        s["daily"][c] = (s["daily"][c] + [bars[c][max(bars[c])][3]])[-21:]
    s["days"] += 1
    s["people"] = len(people)
    s["gaps"] += sum(1440 // stride - len(x) for x in bars.values())


def summarize(s, b):
    v = metrics(b["series"])
    v.pop("months")
    v.pop("goal")
    cost = sum(p["cost"] for p in b["legs"])
    trades = sum(p["trades"] for p in b["legs"])
    if b["idx"] is not None:
        a = s["accounts"][b["idx"]]
        orders = a["journal"] + list(a["positions"].values())
        cost += sum(p["fees"] + p["slip"] + p["funding"] for p in orders)
        trades += len(orders)
    return dict(
        **v,
        name=b["name"],
        lev=b["lev"],
        case=b["mode"],
        ddMax=b["dd"],
        ops=b["ops"],
        gross=v["net"] * 100 + cost + b["ops"],
        cost=cost,
        trades=trades,
        blocked=b["blocked"],
        hit=None
        if v["monthly"] is None
        else bool(v["monthly"] >= 0.0618 and b["dd"] < 0.2),
    )


def snapshot(s):
    rows = [summarize(s, b) for b in s["books"]]
    pairs = []
    for mode in CASES20:
        compare = [
            r
            for r in rows
            if r["case"] == mode and (r["name"] in MARKETS[:2] or r["name"] == NAMES[0])
        ]
        for i, r in enumerate(compare):
            for y in compare[:i]:
                if r["name"] == y["name"]:
                    continue

                def returns(x):
                    curve = x["series"]
                    return [
                        (v - w) / max(w, 0.01) for w, v in itertools.pairwise(curve)
                    ]

                a, b = returns(r), returns(y)
                corr = (
                    correlation(a, b)
                    if len(a) >= 30 and len(set(a)) > 1 and len(set(b)) > 1
                    else None
                )
                pairs.append(
                    {
                        "case": mode,
                        "left": r["name"],
                        "right": y["name"],
                        "lev": y["lev"],
                        "corr": corr
                        if corr is not None and math.isfinite(corr)
                        else None,
                    }
                )
    return {
        **{k: s[k] for k in ("days", "fills", "gaps", "people", "regimes")},
        "rows": rows,
        "pairs": pairs,
    }
