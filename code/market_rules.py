"""Cross-sectional signals for independent forward experiments."""

import itertools
import math
from statistics import correlation, mean, pstdev

from lab_signals import request

NAMES = [
    "Microstructure",
    "Liquidity Sweep",
    "Liquidation Reversal",
    "BTC Lead-Lag",
    "Paarhandel",
    "Market Making",
    "Portfolio",
]
BTC = "BTCUSDT"
ETH = "ETHUSDT"
MINUTE = 60000
DAY = 86400000


def select_contracts(tickers, contracts, history, held):
    specs = {}
    ranks = []
    for c in contracts:
        s = c["symbol"]
        if (
            c.get("symbolType")
            or c["contractType"] != "LinearPerpetual"
            or c["status"] != "Trading"
            or c["settleCoin"] != "USDT"
            or s not in tickers
        ):
            continue
        row = tickers[s]
        lot = c["lotSizeFilter"]
        bid = float(row["bid1Price"] or 0)
        ask = float(row["ask1Price"] or 0)
        if not 0 < bid <= ask:
            continue
        minimum = max(float(lot["minNotionalValue"]), float(lot["minOrderQty"]) * ask)
        spread = ask / bid - 1
        volume = float(row["turnover24h"])
        specs[s] = {
            "minimum": float(lot["minNotionalValue"]),
            "step": float(lot["qtyStep"]),
            "min_qty": float(lot["minOrderQty"]),
            "max_qty": float(lot["maxMktOrderQty"]),
            "tick": float(c["priceFilter"]["tickSize"]),
            "interval": int(c["fundingInterval"]) * MINUTE,
            "turnover": volume,
            "oi": float(row["openInterest"] or 0),
            "rate": float(row["fundingRate"] or 0),
        }
        if minimum > 90 or volume < 2000000 or spread > 0.0015:
            continue
        perf = history.get(s, {})
        edge = perf.get("pnl", 0) / (5 + perf.get("closed", 0))
        liquidity = (float(row["bid1Size"]) + float(row["ask1Size"])) * bid
        rank = (
            math.log(volume)
            + 0.12 * math.log(1 + liquidity)
            - spread * 1000
            - minimum / 100
            + min(0.5, abs(float(row["price24hPcnt"])))
            + max(-1, min(1, edge))
            + 0.3 * perf.get("fills", 0) / (5 + perf.get("orders", 0))
        )
        ranks.append((rank, s))
    required = [BTC, ETH, *sorted(held)]
    symbols = list(
        dict.fromkeys([*required, *(s for _, s in sorted(ranks, reverse=True))])
    )[:30]
    if len(symbols) < 30 or not set(required) <= specs.keys():
        raise ValueError("Incomplete contract universe")
    return {s: specs[s] for s in symbols}


def universe(state):
    held = {s for a in state["accounts"] for s in a["legs"]}
    rows = request("tickers", "")
    return select_contracts(
        {r["symbol"]: r for r in rows},
        request("instruments-info", "", limit=1000),
        state["symbols"],
        held,
    )


def mid(b):
    return (b.bid + b.ask) / 2


def row(s, b, spec, tape, prices):
    px = mid(b)
    bid = sum(b.bids[p] for p in sorted(b.bids, reverse=True)[:10])
    ask = sum(b.asks[p] for p in sorted(b.asks)[:10])
    buy = sum(v[0] for v in tape)
    sell = sum(v[1] for v in tape)
    return {
        "symbol": s,
        "mid": px,
        "spread": b.ask / b.bid - 1,
        "depth": min(bid, ask) * px,
        "book": (bid - ask) / (bid + ask),
        "flow": (buy - sell) / max(1, buy + sell),
        "volume": buy + sell,
        "liquid": sum(v[2] for v in tape),
        "oi": spec["oi"],
        "rate": spec["rate"],
        "minimum": max(spec["minimum"], spec["min_qty"] * px),
        "change": px / prices[-7] - 1 if len(prices) >= 7 else 0,
        "corr": None,
        "vol": 0,
        "z": None,
    }


def returns(p):
    return [b / a - 1 for a, b in itertools.pairwise(p)]


def corr(a, b):
    if min(len(a), len(b)) < 12 or not max(a) > min(a) or not max(b) > min(b):
        return 0
    return correlation(a, b)


def calculate(rows, prices):
    picks = [None] * 6
    if BTC not in rows or ETH not in rows:
        return picks, "Anlauf"
    btc = rows[BTC]["change"]
    regime = "Impuls" if abs(btc) > 0.001 else "Ruhig"
    for s, r in rows.items():
        p = prices[s]
        if len(p) < 14:
            continue
        n = min(len(p), len(prices[BTC]), len(prices[ETH]), 61)
        if n < 14:
            continue
        p = p[-n:]
        moves = returns(p)
        r["vol"] = pstdev(moves)
        r["corr"] = corr(moves, returns(prices[BTC][-n:]))
        if (
            r["minimum"] > 90
            or r["spread"] > 0.0012
            or r["depth"] < 250
            or r["volume"] < 100
        ):
            continue

        def add(i, side, score, reason, other=None, s=s, r=r):
            if picks[i] and picks[i]["score"] >= score:
                return
            picks[i] = {
                "symbol": s,
                "side": side,
                "score": score,
                "reason": reason,
                "other": other,
                "risk": min(0.008, max(0.002, 4 * r["vol"])),
            }

        flow = r["flow"]
        depth = r["book"]
        if depth * flow > 0.12 and abs(depth) > 0.25 and abs(flow) > 0.3:
            add(
                0,
                1 if flow > 0 else -1,
                depth * flow,
                "Buch und Volumen gleichgerichtet",
            )
        high = max(p[:-3])
        low = min(p[:-3])
        if max(p[-3:-1]) > high * 1.0003 and p[-1] < high and flow < 0:
            add(1, -1, max(p[-3:-1]) / high - 1, "Rückkehr unter Hoch")
        if min(p[-3:-1]) < low * 0.9997 and p[-1] > low and flow > 0:
            add(1, 1, 1 - min(p[-3:-1]) / low, "Rückkehr über Tief")
        # A liquidated Buy is a former long position.
        liq = r["liquid"]
        if abs(liq) > max(1000, 0.025 * r["volume"]) and liq * (p[-1] - p[-2]) > 0:
            add(
                2,
                1 if liq > 0 else -1,
                abs(liq) / r["volume"],
                "Gegenbewegung nach Liquidation",
            )
        if (
            s != BTC
            and abs(btc) > 0.001
            and r["corr"] > 0.45
            and abs(r["change"]) < abs(btc) * 0.45
        ):
            add(
                3,
                1 if btc > 0 else -1,
                r["corr"] * abs(btc - r["change"]),
                "Verzögerte BTC-Reaktion",
            )
        if s != ETH and n >= 37:
            ref = prices[ETH][-n:]
            ratio = [math.log(x / y) for x, y in zip(p, ref)]
            sigma = pstdev(ratio[:-1])
            z = (ratio[-1] - mean(ratio[:-1])) / max(1e-9, sigma)
            r["z"] = z
            if (
                abs(z) > 2
                and sigma > 0.0015
                and corr(moves, returns(ref)) > 0.65
                and rows[ETH]["spread"] < 0.0005
            ):
                add(4, -1 if z > 0 else 1, abs(z), f"ETH-Spread z {z:.2f}", ETH)
        if (
            abs(flow) < 0.45
            and abs(depth) < 0.45
            and r["vol"] < 0.001
            and regime == "Ruhig"
        ):
            add(5, 0, r["spread"] + r["vol"], "Beidseitige passive Quotes")
    return picks, regime


def update_evidence(evidence, trade):
    if trade["account"] != trade["strategy"]:
        return
    day = trade["t"] // DAY
    key = f"{day}-{trade['strategy']}-{trade['regime']}"
    data = evidence.setdefault(
        key,
        {
            "day": day,
            "strategy": trade["strategy"],
            "regime": trade["regime"],
            "n": 0,
            "total": 0.0,
            "squares": 0.0,
        },
    )
    data["n"] += 1
    data["total"] += trade["pnl"]
    data["squares"] += trade["pnl"] ** 2
    for old in [k for k, v in evidence.items() if v["day"] < day - 29]:
        del evidence[old]


def weights(evidence, regime, day):
    scores = []
    for i in range(6):
        rows = [
            r
            for r in evidence.values()
            if r["strategy"] == i
            and r["regime"] == regime
            and day - 29 <= r["day"] <= day
        ]
        n = sum(r["n"] for r in rows)
        score = 0
        if n >= 20 and len(rows) >= 3:
            avg = sum(r["total"] for r in rows) / n
            variance = max(0, (sum(r["squares"] for r in rows) - n * avg**2) / (n - 1))
            cost = (day - min(r["day"] for r in rows) + 1) * 12 / 365 / n
            score = avg - cost - 2 * math.sqrt(variance / n)
        scores.append(max(0, score))
    return [s / sum(scores) if sum(scores) else 0 for s in scores]
