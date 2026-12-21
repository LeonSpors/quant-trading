"""Frozen research rules. No venue account access."""

import json
import math
import statistics
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

from .execution import plan
from .history import DAY

REGISTER = json.loads(Path(__file__).with_name("primaries.json").read_text())
A, B, C = REGISTER["variants"]


def trend(closes, now):
    """UTC-day index to close. Missing or incomplete windows have no target."""
    today = now // DAY
    prices = [closes.get(i) for i in range(today - A["lookback"] - 1, today)]
    if not all(p and math.isfinite(p) and p > 0 for p in prices):
        return None
    returns = [b / a - 1 for a, b in zip(prices, prices[1:])]
    vol = statistics.stdev(returns[-A["vol_days"]:]) * math.sqrt(365)
    direction = (prices[-1] > prices[0]) - (prices[-1] < prices[0])
    return direction * min(A["max_weight"], A["annual_risk"] / (2 * max(vol, 1e-8)))


def clusters(rows):
    """Connected components of repeated same-minute co-directional entries."""
    signals = defaultdict(set)
    for source, coin, side, stamp in rows:
        signals[source].add((coin, side, stamp // B["window_ms"]))
    groups = {source: source for source in signals}
    for x, left in signals.items():
        for y, right in signals.items():
            if x >= y or groups[x] == groups[y]:
                continue
            n = len(left & right)
            if n >= B["min_matches"] and n >= B["overlap"] * min(len(left), len(right)):
                old, new = groups[y], groups[x]
                for key in groups:
                    if groups[key] == old:
                        groups[key] = new
    return groups


def wallet(event, votes, groups, eligible, edge, cost, occupied):
    if event["kind"] in B["exit"]:
        return (0, "reduce") if occupied else (None, "no position")
    if event["kind"] not in B["entry"]:
        return None, "addition or unresolved"
    if event["source"] not in eligible:
        return None, "history"
    if occupied:
        return None, "occupied"
    end = event["confirmed"]
    sources = {groups.get(x["source"], x["source"]) for x in votes
               if x["kind"] in B["entry"] and x["coin"] == event["coin"]
               and x["side"] == event["side"] and x["source"] in eligible
               and 0 <= end - x["confirmed"] < B["window_ms"] and x["known"] <= event["known"]}
    if len(sources) < B["groups"]:
        return None, "correlation or quorum"
    if edge is None or cost is None or edge <= cost:
        return None, "cost"
    return B["max_weight"] * event["side"], "candidate"


def carry(spot, perp, capital, rates, opening=True, size=None):
    """Plan a matched pair or reject both. Keep full collateral for the short."""
    if not spot or not perp or spot["stream"] != perp["stream"] + "/spot":
        return None, "missing leg"
    if abs(spot["time"] - perp["time"]) > 4000:
        return None, "asynchronous legs"
    if opening and not rates:
        return None, "funding gap"
    step = max(D(x["rules"]["step"]) for x in (spot, perp))
    capital = D(capital)
    if opening:
        ask = D(spot["levels"][1][0][0])
        size = (capital * D(str(C["max_weight"])) / ask // step) * step
    if not size:
        return None, "minimum quantity"
    try:
        sq, sp, _, sf = plan(spot, size if opening else -size, not opening)
        pq, pp, _, pf = plan(perp, -size if opening else size, not opening)
        if sq != -pq or abs(sq) != size:
            return None, "unmatched size"
        _, unwind_s, _, fee_s = plan(spot, -sq, True)
        _, unwind_p, _, fee_p = plan(perp, -pq, True)
    except ValueError as exc:
        return None, str(exc)
    reserve = size * (sp + pp * C["margin"]) + sf + pf + fee_s + fee_p
    if opening and reserve > capital:
        return None, "collateral"
    basis = (pp - sp) * size
    funding = sum(map(D, rates)) * size * pp
    unwind = size * (abs(unwind_s - sp) + abs(unwind_p - pp))
    costs = sf + pf + fee_s + fee_p + unwind
    if opening and min(funding, funding + basis) <= costs:
        return None, "cost"
    return dict(spot=(sq, sp, sf), perp=(pq, pp, pf), basis=basis, collateral=reserve,
                funding_estimate=funding, round_trip_cost=costs), "candidate"


def pair_result(entry, exit_pair, payments):
    """Payments are signed settlements on the short, never the projected income."""
    gross = fees = D(0)
    for key in ("spot", "perp"):
        q, price, fee = entry[key]
        close, end, fee_out = exit_pair[key]
        if q != -close:
            raise ValueError("unhedged close")
        gross += q * (end - price)
        fees += fee + fee_out
    return gross, gross + sum(map(D, payments)) - fees
