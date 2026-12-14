"""Frozen market features and forward-only paired observations. Millisecond clock."""

import hashlib
import math

MINUTE = 60000
DAY = 1440 * MINUTE
WINDOW = 30 * DAY
HORIZONS = (1, 5, 15, 30, 60)
NAMES = (
    "Liquidation Reversal",
    "Short Squeeze",
    "Funding Extremes",
    "Spot Leads Futures",
    "Order Flow Persistence",
    "Cross-Coin Momentum",
)
RULES = (
    "≥ 10.000 $ Netto-Liquidationen gegen ≥ 10 bp Preisbewegung",
    "Long bei ≥ 10 bp Anstieg, sinkendem OI, ≥ 25 % Kaufüberhang und Short-Liquidationen",
    "Gegen Funding ab ±3 bp je 8 h bei zunehmendem Extrem",
    "Spot bewegt sich ≥ 8 bp und führt um ≥ 4 bp",
    "≥ 40 % Orderflow und ≥ 10 % Buchüberhang in gleicher Richtung bei ≥ 50.000 $ Umsatz",
    "BTC bewegt sich ≥ 10 bp, ≥ ⅔ Marktbreite folgen, Nachzügler unter halber Bewegung",
)


def features(t, q, prev):
    rows = {}
    for s, x in q.items():
        if s.startswith("@") or x["oi"] <= 0 or x["ts"] > t or x["period"] <= 0:
            continue
        spot = q.get("@" + s)
        price = spot["mid"] if spot and abs(spot["ts"] - x["ts"]) <= 1500 else None
        buy = sell = 0
        for stamp, p, v, is_sell in x["prints"]:
            if t - MINUTE < stamp <= t:
                if is_sell:
                    sell += p * v
                else:
                    buy += p * v
        bid, ask = (sum(p * v for p, v in side[:10]) for side in [x["bids"], x["asks"]])
        old = prev.get(s)
        rate = x["rate"] * 480 * MINUTE / x["period"]
        rows[s] = {
            "symbol": s,
            "mid": x["mid"],
            "spot": price,
            "oi": x["oi"],
            "liq": x["liq"],
            "rate": rate,
            "basis": x["mid"] / price - 1 if price else None,
            "buy": buy,
            "sell": sell,
            "flow": (buy - sell) / (buy + sell) if buy + sell else 0,
            "book": (bid - ask) / (bid + ask),
            "move": x["mid"] / old["mid"] - 1 if old else None,
            "fundingChange": rate - old["rate"] if old else None,
            "oiChange": x["oi"] / old["oi"] - 1 if old else None,
            "lead": price / old["spot"] - 1 if old and price and old["spot"] else None,
        }
    return rows


def signals(rows):
    picks = [[] for _ in NAMES]
    btc = rows.get("BTCUSDT", {}).get("move") or 0
    moves = [r["move"] for r in rows.values() if r["move"] is not None]
    breadth = sum(m > 0 for m in moves) / len(moves) if moves else None
    regime = (
        "Stress" if abs(btc) >= 0.003 else "Trend" if abs(btc) >= 0.001 else "Seitwärts"
    )
    for s, r in rows.items():
        m = r["move"]
        if s == "BTCUSDT" or m is None:
            continue
        liq, rate, flow, spot = r["liq"], r["rate"], r["flow"], r["lead"]
        if abs(liq) >= 10000 and m * liq < 0 and abs(m) >= 0.001:
            picks[0].append((abs(liq), s, liq))
        if m >= 0.001 and r["oiChange"] < 0 and flow >= 0.25 and liq < 0:
            picks[1].append((m, s, 1))
        if abs(rate) >= 0.0003 and rate * r["fundingChange"] > 0:
            picks[2].append((abs(rate), s, -rate))
        if (
            spot is not None
            and abs(spot) >= 0.0008
            and (spot - m) * math.copysign(1, spot) >= 0.0004
        ):
            picks[3].append((abs(spot - m), s, spot))
        if (
            abs(flow) >= 0.4
            and abs(r["book"]) >= 0.1
            and flow * r["book"] > 0
            and r["buy"] + r["sell"] >= 50000
        ):
            picks[4].append((abs(flow), s, flow))
        if (
            len(moves) >= 6
            and abs(btc) >= 0.001
            and sum(v * btc > 0 for v in moves) * 3 >= 2 * len(moves)
            and abs(m) < abs(btc) / 2
        ):
            picks[5].append((-abs(m), s, btc))
    return [max(v) if v else None for v in picks], breadth, regime


def event(i, t, pick, regime):
    _, symbol, side = pick
    delay = 1 + int(hashlib.sha256(f"paired-v1/{i}/{t}".encode()).hexdigest(), 16) % 14
    return {
        "i": i,
        "t": t,
        "symbol": symbol,
        "side": 1 if side > 0 else -1,
        "regime": regime,
        "delay": delay,
        "legs": [{"after": t + d * MINUTE, "h": 0} for d in [0, delay]],
    }


def execution(x, q):
    left = abs(q)
    total = 0
    for px, v in x["asks" if q > 0 else "bids"]:
        total += px * min(v, left)
        left -= min(v, left)
        if left < 1e-10:
            return total / abs(q) * (1 + math.copysign(0.0001, q))
    return None


def advance(leg, t, x, side, capital):
    # Return each horizon once. Missing observations are never zero returns.
    if leg["h"] >= len(HORIZONS) or t <= leg["after"]:
        return []
    fresh = x and leg["after"] < x["ts"] <= t and t - x["ts"] <= 4000
    if "entry" not in leg:
        if t - leg["after"] > 15000:
            leg["h"] = len(HORIZONS)
            return [(h, None) for h in HORIZONS]
        if not fresh or x["due"] <= t:
            return []
        size = math.floor(min(50, capital * 0.5) / x["ask"] / x["step"]) * x["step"]
        if size <= 0 or size < x["minqty"] or size * x["bid"] < x["minimum"]:
            return []
        q = size * side
        px = execution(x, q)
        if px is None:
            return []
        leg.update(
            entry=t,
            q=q,
            mid=x["mid"],
            px=px,
            funding=0,
            due=x["due"],
            rate=x["rate"],
            mae=0,
            last=t,
        )
        return []
    out = []
    if fresh and t - leg["last"] <= 15000:
        leg["last"] = t
        if t >= leg["due"]:
            leg["funding"] += leg["q"] * x["mark"] * leg["rate"]
            leg["due"] += x["period"]
        if leg["due"] == x["due"]:
            leg["rate"] = x["rate"]
        leg["mae"] = min(leg["mae"], leg["q"] * (x["mid"] - leg["mid"]))
    if t - leg["last"] > 15000:
        out = [(h, None) for h in HORIZONS[leg["h"] :]]
        leg["h"] = len(HORIZONS)
        return out
    h = HORIZONS[leg["h"]]
    due = leg["entry"] + h * MINUTE
    if t < due:
        return []
    q = leg["q"]
    px = execution(x, -q) if fresh and x["ts"] >= due else None
    if t - due > 15000:
        result = None
    elif px is None:
        return []
    else:
        gross = q * (x["mid"] - leg["mid"])
        fees = abs(q) * (px + leg["px"]) * 0.00055
        slip = gross - q * (px - leg["px"])
        result = {
            "gross": gross,
            "fees": fees,
            "slip": slip,
            "funding": leg["funding"],
            "mae": leg["mae"],
            "net": gross - slip - fees - leg["funding"],
            "entry": leg["entry"],
            "exit": t,
            "qty": q,
            "open": leg["px"],
            "close": px,
        }
    leg["h"] += 1
    return [(h, result)]
