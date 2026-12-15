"""Minute replay. Strategy decisions consume the preceding completed minute only."""

import math
import os
from collections import defaultdict

RULES = [
    "Full Copy",
    "Proportional Copy",
    "Swing Copy",
    "Conviction Copy",
    "Profitable Exit",
    "Konsens",
]
HOLDS = [0, 240, 720, 1440, 4320, 10080]
VENUES = ["Bybit EU", "Hyperliquid"]
DAY_MIN = 1440


def settings():
    def read(key, default):
        x = float(os.getenv(key, default))
        if not 0 <= x <= 100:
            raise ValueError(key)
        return x

    return {
        "bybitMaker": read("EU_MAKER_BP", 25),
        "bybitTaker": read("EU_TAKER_BP", 25),
        "hyperMaker": read("HL_MAKER_BP", 1.5),
        "hyperTaker": read("HL_TAKER_BP", 4.5),
        "slip": read("SLIPPAGE_BP", 4),
        "gas": read("HL_TRANSFER_USD", 0),
        "annual": read("ANNUAL_USD", 12),
    }


def initial():
    return {
        "accounts": [
            {
                "venue": v,
                "lev": l,
                "rule": r,
                "hold": h,
                "balance": 100.0,
                "peak": 100.0,
                "dd": 0.0,
                "gross": 0.0,
                "fees": 0.0,
                "slip": 0.0,
                "funding": 0.0,
                "ops": 0.0,
                "gas": 0.0,
                "entries": 0,
                "closed": 0,
                "shorts": 0,
                "miss": 0,
                "forced": 0,
                "resizes": 0,
                "duration": 0,
                "turnover": 0.0,
                "position": None,
                "curve": [],
            }
            for v in VENUES
            for l in ([1] if v == VENUES[0] else [1, 2, 3])
            for r in RULES
            for h in HOLDS
        ],
        "pending": [],
        "votes": {},
        "events": 0,
        "gaps": 0,
        "latest": [],
    }


def mark(a, px):
    p = a["position"]
    pnl = p["qty"] * (px - p["mark"])
    a["gross"] += pnl
    a["balance"] += pnl
    p["mark"] = px


def trade(a, qty, px, volume, config):
    if config.get("free"):
        return
    hl = a["venue"] == VENUES[1]
    value = abs(qty) * px
    fee = value * config["hyperTaker" if hl else "bybitTaker"] / 10000
    slippage = value * (config["slip"] + (20 if volume < value * 10 else 0)) / 10000
    a["fees"] += fee
    a["slip"] += slippage
    a["turnover"] += value
    a["balance"] -= fee + slippage


def close(a, m, px, volume, book, reason):
    p = a["position"]
    mark(a, px)
    trade(a, p["qty"], px, volume, book["config"])
    a["closed"] += 1
    a["duration"] += m - p["start"]
    a["balance"] = max(0.0, a["balance"])
    book["latest"].append(
        [
            m * 60000,
            a["venue"],
            a["lev"],
            a["rule"],
            a["hold"],
            p["coin"],
            p["side"],
            m - p["start"],
            reason,
            a["balance"] - p["before"],
        ]
    )
    book["latest"] = book["latest"][-25:]
    a["position"] = None


def flags(event, book, ids, m):
    uid, c, before, after, usd, _profit, median, hours, reset = event
    side = 1 if after > 0 else -1
    votes = book["votes"].setdefault(c, {})
    votes[uid] = [m, side if after else 0]
    if uid not in ids or not after or (before * after > 0 and not reset):
        return []
    voters = sum(
        1 for u, (t, s) in votes.items() if u in ids and m - t <= 60 and s == side
    )
    return [
        RULES[i]
        for i, yes in enumerate(
            [
                True,
                True,
                hours >= 4,
                median > 0 and usd >= 3 * median,
                True,
                voters >= 3,
            ]
        )
        if yes
    ]


def run_day(book, start, events, ids, markets, rates, config, final=False):
    """start and event keys are epoch minutes. Bars are open, high, low, close, turnover."""
    book["config"] = config
    accounts = book["accounts"]
    for a in accounts:
        if not a["curve"] and a["venue"] == VENUES[1]:
            a["gas"] = config["gas"]
            a["balance"] -= a["gas"]
    # Only prior-minute volume is known at execution. Liquidity is checked before entry.
    recent = book.setdefault("liquidity", {})
    for m in range(start, start + DAY_MIN):
        ready = book["pending"]
        book["pending"] = []
        changes = {(e[0], e[1]): e for e, _ in ready}
        choices = defaultdict(list)
        for e, rules in ready:
            for rule in rules:
                choices[rule].append(e)
        for a in accounts:
            v = a["venue"]
            hl = v == VENUES[1]
            p = a["position"]
            rule = a["rule"]
            if p:
                c = p["coin"]
                bar = markets[v][c].get(m)
                volume = recent.get(v + c, 0)
                if hl and m % 60 == 0:
                    cost = p["qty"] * p["mark"] * rates[c][m]
                    a["funding"] += cost
                    a["balance"] -= cost
                change = changes.get((p["uid"], c))
                if a["hold"]:
                    if m >= p["start"] + a["hold"]:
                        p["exit"] = "Zeit"
                elif change:
                    after = change[3]
                    if after * p["side"] <= 0 or change[8]:
                        p["exit"] = "Quelle"
                    elif (
                        rule == RULES[4]
                        and change[5] > 0
                        and abs(after) < abs(change[2])
                    ):
                        p["exit"] = "Gewinn"
                    elif rule == RULES[1]:
                        p["target"] = min(1.0, abs(after) / p["unit"])
                if not bar or not bar[4]:
                    if final and m == start + DAY_MIN - 1:
                        close(a, m, p["mark"], 0, book, "Letzter Kurs")
                    continue
                px = bar[0]
                mark(a, px)
                if p.get("exit"):
                    close(a, m, px, volume, book, p["exit"])
                    continue
                if "target" in p:
                    target = p.pop("target") * p["cap"]
                    desired = p["side"] * min(
                        target, max(0, a["balance"]) * 0.5 * a["lev"] / px
                    )
                    delta = desired - p["qty"]
                    if abs(delta) * px >= (10 if hl else 1):
                        trade(a, delta, px, volume, config)
                        p["qty"] = desired
                        a["resizes"] += 1
            elif (
                a["balance"] > 0
                and rule in choices
                and not (final and m == start + DAY_MIN - 1)
            ):
                for uid, c, _, after, usd, _, median, _, _ in choices[rule]:
                    if after < 0 and not hl:
                        continue
                    bar = markets[v][c].get(m)
                    volume = recent.get(v + c, 0)
                    unit = (
                        max(
                            abs(after),
                            abs(after) * max(1.0, 2 * median / max(usd, 0.01)),
                        )
                        if rule == RULES[1]
                        else abs(after)
                    )
                    value = a["balance"] * 0.5 * a["lev"] * abs(after) / unit
                    if (
                        not bar
                        or not bar[4]
                        or volume < value * 10
                        or value < (10 if hl else 1)
                    ):
                        a["miss"] += 1
                        continue
                    px = bar[0]
                    side = 1 if after > 0 else -1
                    qty = side * value / px
                    p = {
                        "uid": uid,
                        "coin": c,
                        "start": m,
                        "mark": px,
                        "qty": qty,
                        "side": side,
                        "unit": unit,
                        "cap": a["balance"] * 0.5 * a["lev"] / px,
                        "before": a["balance"],
                    }
                    a["position"] = p
                    trade(a, qty, px, volume, config)
                    a["entries"] += 1
                    a["shorts"] += int(side < 0)
                    break
            if p:
                # A conservative intraminute margin stop, not an exchange liquidation price.
                adverse = bar[2] if p["side"] > 0 else bar[1]
                if (
                    hl
                    and a["balance"] + p["qty"] * (adverse - p["mark"])
                    <= abs(p["qty"]) * adverse * 0.1
                ):
                    close(a, m, adverse, 0, book, "Margin")
                    a["forced"] += 1
                elif final and m == start + DAY_MIN - 1:
                    close(a, m + 1, bar[3], bar[4], book, "Ende")
                else:
                    mark(a, bar[3])
        for v, coins in markets.items():
            for coin, rows in coins.items():
                bar = rows.get(m)
                recent[v + coin] = bar[4] if bar else 0
        for e in events.get(m, []):
            book["pending"].append((e, flags(e, book, ids, m)))
            book["events"] += 1
    for a in accounts:
        ops = min(max(a["balance"], 0), config["annual"] / 365)
        a["ops"] += ops
        a["balance"] = max(0, a["balance"] - ops)
        a["peak"] = max(a["peak"], a["balance"])
        a["dd"] = max(a["dd"], 1 - a["balance"] / a["peak"])
        if not math.isfinite(a["balance"]):
            raise ValueError("account")
        a["curve"].append([a["balance"], a["gross"], a["entries"]])
    book["votes"] = {
        c: {u: v for u, v in votes.items() if start + DAY_MIN - v[0] <= 60}
        for c, votes in book["votes"].items()
    }
    return book
