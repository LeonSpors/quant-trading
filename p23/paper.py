"""Six isolated historical paper accounts. No conversion trade or server charges."""

from decimal import Decimal
from pathlib import Path
from .data import FIRST, MIN, SPLIT, connect, inventory, read_day, require, sha
from .engine import balance, revision
from p21 import digest
from p22_engine import FLEX, CAP, BRAKE, book, candidates
from regime_engine import regime
from risklab_engine import value
from trail_engine import step

# ECB, 17 November 2025, OJ C/2025/5659. USD reporting basis only.
USD_PER_EUR = Decimal("1.1593")
# Hyperliquid /info meta, szDecimals observed 2026-12-17.
PRECISION = dict(BTC=5, ETH=4, SOL=2, BNB=3, DOGE=0, LINK=1, XRP=0, ADA=0)
STRATEGIES = (FLEX, CAP, BRAKE)
CAPITALS = (180, 200)


def lots(coin, usd, price):
    unit = Decimal(10) ** -PRECISION[coin]
    return (Decimal(str(usd)) // (Decimal(str(price)) * unit)) * unit


def order(a, rule, m, ready, bars, prior, trend):
    dd = 1 - value(a) / a["peak"]
    for e in ready:
        uid, coin = e[:2]
        scale = 1
        if rule == CAP and m - a["last"].get(uid, -(10**9)) < 43200:
            scale = 0.5
        elif rule == BRAKE:
            scale = 0.25 if dd >= 0.15 else 0.5 if dd >= 0.10 else 1
        # Preserve the P22 leverage convention even when a candidate is skipped.
        direction = e if rule == CAP else ready[0]
        lev = (2 if direction[3] * trend > 0 else 1) * scale
        budget = min(a["budget"], max(0, value(a))) * 0.5 * lev
        bar = bars[coin].get(m)
        if not prior.get(coin) or not bar or not bar[4]:
            a["missed"] += 1
            continue
        quantity = lots(coin, budget, bar[0])
        size = float(quantity * Decimal(str(bar[0])))
        if size < 10 or prior[coin] < size * 10:
            a["miss"] += 1
            continue
        return e, size, quantity, scale, lev


def tick(a, rule, m, ready, item, prior, trend, last):
    pos = a["positions"].get("2")
    bars = item["bars"]
    choices = []
    if pos:
        if not bars[pos["coin"]].get(m, [0] * 5)[4]:
            a["exposed"] += 1
            last = False
    elif ready and not last:
        decision = order(a, rule, m, ready, bars, prior, trend)
        if not decision:
            return
        e, size, qty, scale, lev = decision
        choices = [e]
    else:
        return
    # Feed the exact rounded notional into the existing single-slot execution path.
    budget = a["budget"]
    if choices:
        a.update(budget=size, lev=2)
    step(a, m, bars, item["rates"], {}, choices, (0, 0, 1), prior, None, last)
    a["budget"] = budget
    if choices:
        p = a["positions"]["2"]
        require(abs(abs(p["q"]) - float(qty)) < 1e-9, "Lot mismatch")
        a["lev"] = lev
        a["last"][p["uid"]] = m
        a["scaled"] += int(scale < 1)
    if a["journal"]:
        trade = a["journal"].pop()
        a["closed"] += 1
        for key in a["costs"]:
            a["costs"][key] += trade[key]


def paper(root, days):
    require(1 <= days <= SPLIT and FIRST == 1763424000000, "Unsupported EUR period")
    stream = book([])
    accounts = {}
    history = []
    for eur in CAPITALS:
        initial = float(eur * USD_PER_EUR)
        for rule, a in book(STRATEGIES)["accounts"].items():
            a.update(cash=initial, peak=initial, series=[initial])
            accounts[eur, rule] = a
    with connect(root, True) as db:
        hashes = inventory(db)
        require(len(hashes) >= days, "Incomplete archive")
        for i in range(days):
            item = read_day(db, i)
            bars = item["bars"]
            require(set(bars) == set(PRECISION), "Market universe changed")
            start = item["source"]["day"] // MIN
            trend = regime(history)
            for a in accounts.values():
                a["budget"] = max(0, value(a))
            for m, ready in candidates(
                stream, item["events"], set(item["people"]), start, bars
            ):
                for (_, rule), a in accounts.items():
                    tick(
                        a,
                        rule,
                        m,
                        ready,
                        item,
                        stream["prior"],
                        trend,
                        i + 1 == SPLIT and m == start + 1439,
                    )
            history.append(bars["BTC"][max(bars["BTC"])][3])
            for a in accounts.values():
                a["series"].append(max(0, value(a)))
                balance(a)
    rows = []
    for (eur, rule), a in accounts.items():
        stats = balance(a)
        initial = stats.pop("series")[0]
        rows.append(
            dict(
                eur=eur,
                rule=rule,
                initialUSD=initial,
                netReturn=stats["net"] / initial,
                **stats,
            )
        )
    return dict(
        schema="p23.paper.v1",
        days=days,
        start=FIRST,
        usdPerEUR=float(USD_PER_EUR),
        inputHash=digest(hashes[:days]),
        version=digest([revision(), sha(Path(__file__))]),
        signals=stream["signals"],
        confirmed=stream["confirmed"],
        missing=stream["missing"],
        rows=rows,
    )
