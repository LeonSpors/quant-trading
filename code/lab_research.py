"""Bounded daily search on completed public bars. No execution credentials."""

import math
from concurrent.futures import ThreadPoolExecutor
from statistics import mean, stdev

from lab_engine import Lab, initial
from lab_signals import BLOCK, DAY, SYMBOLS, request

TARGET = 0.002
BASE = {"kind": "Trend", "length": 42, "threshold": 0.02, "width": 0.6, "count": 4}
WARM = 120
TRAIN = 90
TEST = 45
SIZE = WARM + 6 * (TRAIN + TEST)


def history(symbol, end):
    contract = request("instruments-info", symbol)[0]
    lot = contract["lotSizeFilter"]
    interval = int(contract["fundingInterval"]) * 60000
    if (
        contract["symbol"] != symbol
        or contract["status"] != "Trading"
        or interval % BLOCK
    ):
        raise ValueError("Unsupported contract")
    rows = request("kline", symbol, interval=240, end=end - 1, limit=SIZE)[::-1]
    if [int(r[0]) for r in rows] != list(range(end - SIZE * BLOCK, end, BLOCK)):
        raise ValueError("Incomplete price data")
    bars = [tuple(map(float, r[1:5])) for r in rows]
    if not all(0 < l <= min(o, c) <= max(o, c) <= h < math.inf for o, h, l, c in bars):
        raise ValueError("Invalid price")
    start = end - (TEST + TRAIN) * DAY
    rates = {}
    cursor = end
    while cursor > start:
        batch = request("funding/history", symbol, endTime=cursor, limit=200)
        if not batch or int(batch[-1]["fundingRateTimestamp"]) > cursor:
            raise ValueError("Funding unavailable")
        for r in batch:
            t = int(r["fundingRateTimestamp"])
            if start < t <= end:
                rates[t] = float(r["fundingRate"])
        cursor = int(batch[-1]["fundingRateTimestamp"]) - 1
    if set(rates) != set(range(start + interval, end + 1, interval)) or not all(
        map(math.isfinite, rates.values())
    ):
        raise ValueError("Incomplete funding data")
    return bars, {
        "step": float(lot["qtyStep"]),
        "minimum": float(lot["minNotionalValue"]),
        "min_qty": float(lot["minOrderQty"]),
        "interval": interval,
        "fund": rates,
    }


def variants(day):
    for kind in ("Trend", "Ausbruch", "Rücklauf"):
        for n in (12, 24, 42, 84):
            for width in (0.6, 1.0):
                yield {
                    "kind": kind,
                    "length": n,
                    "threshold": (1 + day % 3) / 100,
                    "width": width,
                    "count": 8,
                }


def features(p):
    vol = max(
        0.01, stdev([y / x - 1 for x, y in zip(p[-43:-1], p[-42:])]) * math.sqrt(6)
    )
    return p, vol, mean(p[-30:]) / mean(p[-120:]) - 1


def signal(rule, stats):
    best = 0
    choice = {"symbol": None, "side": 0, "stop": 0.0075, "detail": rule["kind"]}
    n = rule["length"]
    for s in SYMBOLS[: rule["count"]]:
        p, vol, trend = stats[s]
        change = p[-1] / p[-1 - n] - 1
        direction = 1 if change > 0 else -1
        threshold = rule["threshold"]
        if rule["kind"] == "Trend":
            if trend * direction <= threshold:
                continue
        elif rule["kind"] == "Ausbruch":
            window = p[-n - 1 : -1]
            if min(window) <= p[-1] <= max(window) or abs(change) < threshold:
                continue
        elif rule["kind"] == "Rücklauf":
            if abs(trend) > threshold or abs(change) < vol:
                continue
            direction = -direction
        else:
            raise ValueError("Unknown rule")
        score = abs(change) / vol
        if score > best:
            best = score
            choice = {
                "symbol": s,
                "side": direction,
                "stop": max(0.0075, min(0.06, rule["width"] * vol)),
                "detail": f"{rule['kind']} · {n} × 4h",
            }
    return choice


class Quote:
    def __init__(self, t, px, stress):
        self.stamp = t
        self.bid = self.ask = px
        self.slip = 0.00095 if stress else 0.0002

    def sweep(self, qty):
        return self.bid * (1 + math.copysign(self.slip, qty))


def replay(data, signals, start, end, stress=False):
    # A fresh $100 taker account per window. Decisions precede the next open.
    t0 = data["start"] + start * DAY
    a = initial(t0)[1]
    lab = Lab([a])
    for i in range(start * 6, end * 6):
        t = data["start"] + i * BLOCK
        spec = {
            s: dict(v, fund={t: v["fund"][t]} if t in v["fund"] else {})
            for s, v in data["specs"].items()
        }
        model = {"at": t, "specs": spec, "choices": [signals[i // 6]]}
        bars = data["bars"]
        books = {
            s: Quote(t, bars[s][i + WARM][0], stress)
            for s in {a["symbol"], signals[i // 6]["symbol"]}
            if s
        }
        lab.tick(t, books, model)
        # Test the adverse extreme first, then ratchet on the close only.
        for j in (2 if a["qty"] > 0 else 1, 3):
            s = a["symbol"]
            if not s:
                break
            now = t + BLOCK - (1 if j == 3 else 2)
            model["at"] = now
            quote = Quote(now, bars[s][i + WARM][j], stress)
            if j != 3 and (quote.bid - a["stop"]) * a["qty"] <= 0:
                quote = Quote(now, a["stop"], stress)
            lab.tick(now, {s: quote}, model)
    finish = data["start"] + end * DAY
    if a["qty"]:
        s = a["symbol"]
        quote = Quote(finish, data["bars"][s][end * 6 + WARM - 1][3], stress)
        payment = a["qty"] * quote.bid * data["specs"][s]["fund"].get(finish, 0)
        a["funding"] += payment
        a["cash"] -= payment
        lab.close(a, quote, finish, "End")
    lab.mark(a, finish, None)
    slip = sum(
        abs(e["qty"])
        * e["price"]
        / (1 + math.copysign(0.00095 if stress else 0.0002, e["qty"]))
        * (0.00095 if stress else 0.0002)
        for e in lab.events
        if "fee" in e
    )
    return {
        "net": a["net"] / 100 - 1,
        "gross": (a["equity"] + a["fees"] + a["funding"] + slip) / 100 - 1,
        "daily": max(0, a["net"] / 100) ** (1 / (end - start)) - 1,
        "dd": a["max_dd"],
        "entries": a["entries"],
        "fees": a["fees"],
        "funding": a["funding"],
        "slippage": slip,
        "overhead": a["overhead"],
    }


def search(end, active):
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(lambda s: history(s, end), SYMBOLS))
    data = {
        "start": end - (TRAIN + TEST) * DAY,
        "bars": {s: r[0] for s, r in zip(SYMBOLS, rows)},
        "specs": {s: r[1] for s, r in zip(SYMBOLS, rows)},
    }
    stats = [
        {
            s: features([r[3] for r in bars[i : i + WARM]])
            for s, bars in data["bars"].items()
        }
        for i in range(0, (TRAIN + TEST) * 6, 6)
    ]

    def test(rule):
        signals = [signal(rule, row) for row in stats]
        return {
            "rule": rule,
            "train": replay(data, signals, 0, TRAIN),
            "signals": signals,
        }

    candidates = [test(r) for r in variants(end // DAY) if r != active]

    def score(row):
        tr = row["train"]
        return (tr["entries"] >= 15, tr["net"] - tr["dd"])

    # Refine the training winner before opening the test window.
    winner = max(candidates, key=score)["rule"]
    for delta in (-6, 6):
        for width in (0.5, 0.8, 1.2):
            rule = dict(winner, length=winner["length"] + delta, width=width)
            if rule != active:
                candidates.append(test(rule))
    candidates.sort(key=score, reverse=True)
    incumbent = test(active)
    for row in [incumbent, *candidates]:
        signals = row.pop("signals")
        row.update(
            full=replay(data, signals, 0, TRAIN + TEST),
            test=replay(data, signals, TRAIN, TRAIN + TEST),
            stress=replay(data, signals, TRAIN, TRAIN + TEST, True),
        )
    return {"end": end, "incumbent": incumbent, "candidates": candidates}
