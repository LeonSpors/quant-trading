"""Six isolated historical paper accounts. No conversion trade or server charges."""

from decimal import Decimal
from pathlib import Path
from .data import FIRST, require, sha
from .engine import balance, replay
from p21 import digest
from p22_engine import FLEX, CAP, BRAKE, book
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


class PaperBook:
    """Consume the exact minute batches used by the control accounts."""

    def __init__(self):
        self.accounts = {}
        self.boundary = {}
        for eur in CAPITALS:
            initial = float(eur * USD_PER_EUR)
            for rule, account in book(STRATEGIES)["accounts"].items():
                account.update(cash=initial, peak=initial, series=[initial])
                self.accounts[eur, rule] = account

    def begin(self, item):
        require(set(item["bars"]) == set(PRECISION), "Market universe changed")
        for a in self.accounts.values():
            a["budget"] = max(0, value(a))

    def advance(self, minute, ready, item, prior, trend, last):
        for (_, rule), a in self.accounts.items():
            tick(a, rule, minute, ready, item, prior, trend, last)

    def close_day(self, day):
        for key, a in self.accounts.items():
            require(len(a["series"]) == day, "Non-consecutive paper day")
            a["series"].append(max(0, value(a)))
            stats = balance(a)
            require(stats["operations"] == 0, "Unexpected server charge")
            if day == 30:
                self.boundary[key] = {k: v for k, v in stats.items() if k != "series"}

    def report(self, result):
        (segment,) = result["segments"]
        days = segment["days"]
        rows = []
        for (eur, rule), a in self.accounts.items():
            stats = balance(a)
            series = stats.pop("series")
            require(len(series) == days + 1, "Paper period mismatch")
            initial = series[0]
            if days > 30:
                prior = self.boundary[eur, rule]
                stats["extension"] = window(stats, prior, series[30:])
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
            inputHash=result["inputHash"],
            version=digest([result["version"], sha(Path(__file__))]),
            signals=segment["signals"],
            confirmed=segment["confirmed"],
            missing=segment["missing"],
            rows=rows,
        )


def window(stats, prior, series):
    # Rebase risk at the boundary, carrying actual equity and any open position.
    peak = series[0]
    require(peak > 0, "No opening equity for the extension")
    dd = 0
    for equity in series[1:]:
        peak = max(peak, equity)
        dd = max(dd, 1 - equity / peak)
    delta = {
        k: stats[k] - prior[k]
        for k in (
            "gross",
            "fees",
            "slip",
            "funding",
            "net",
            "exposedMinutes",
            "closed",
            "scaled",
        )
    }
    require(abs(series[-1] - series[0] - delta["net"]) < 1e-6, "Window imbalance")
    return dict(initialUSD=series[0], dailyDD=dd, **delta)


def paper(root, days):
    accounts = PaperBook()
    return accounts.report(replay(root, days, paper=accounts))
