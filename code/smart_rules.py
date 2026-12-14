"""Prospective wallet evidence and fixed decision rules. Times are milliseconds."""

import hashlib
import math
from statistics import median, pstdev

DAY = 86400000
WINDOW = 30 * DAY
COINS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "ADA", "LINK", "BNB"]
DELAYS = [1, 5, 15, 60, 300]
NAMES = [
    "Best Trader",
    "Top 5",
    "Top 10",
    "Top 50",
    "Whale Entry",
    "Whale Rotation",
    "Contrarian",
    "Smart Flow",
    "Smart Liquidation",
    "Smart Regime",
    "Cross Exchange",
    "Low Frequency",
]
RULES = [
    "Erster Rang erhöht Long",
    "3 von 5 long",
    "6 von 10 long",
    "30 von 50 long",
    "Neuer Long ab 100.000 $",
    "Rotation zwischen zwei Märkten ab 50.000 $ in 15 min",
    "Short eines Verlustkontos",
    "Long und Kaufüberhang ≥ 20 %",
    "Long nach ≥ 10.000 $ Long-Liquidationen",
    "Long im Aufwärtstrend",
    "Long mit GMX-Bestätigung ≤ 5 min",
    "Long bei medianer Haltedauer ≥ 4 h",
]


def clamp(x):
    return max(0, min(1, x))


def position(x):
    p = x["position"]
    return {
        "coin": p["coin"],
        "size": float(p["szi"]),
        "price": float(p["entryPx"] or 0),
        "value": float(p["positionValue"]),
        "leverage": float(p["leverage"]["value"]),
        "unreal": float(p["unrealizedPnl"]),
        "margin": float(p["marginUsed"]),
        "liquidation": float(p["liquidationPx"]) if p.get("liquidationPx") else None,
    }


def analyze(uid, t, state, portfolio, fills, funding, ledger, eu):
    # The portfolio curve is sampled. Reconstructed fills and funding are independent diagnostics.
    series = {
        k: sorted(
            {
                int(x): y
                for label, d in portfolio
                if label in ("perpAllTime", "perpMonth", "perpWeek", "perpDay")
                for x, y in d.get(k, [])
            }.items()
        )
        for k in ("accountValueHistory", "pnlHistory")
    }
    curve = sorted(
        (int(x), float(y)) for x, y in series.get("pnlHistory", []) if int(x) <= t
    )
    equity = sorted(
        (int(x), float(y))
        for x, y in series.get("accountValueHistory", [])
        if int(x) <= t
    )
    capital = float(state["marginSummary"]["accountValue"])
    positions = [position(x) for x in state["assetPositions"]]
    periods = {}
    for days in (7, 30, 90, 180):
        prior = [
            v
            for ts, v in curve
            if t - days * DAY - min(7, days / 5) * DAY <= ts <= t - days * DAY
        ]
        periods[str(days)] = (
            curve[-1][1] - prior[-1]
            if prior and curve and t - curve[-1][0] < 2 * DAY
            else None
        )
    scale = max(
        1, median([v for ts, v in equity if v > 0 and ts >= t - WINDOW] or [capital])
    )
    points = {}
    for ts, v in curve:
        if ts >= t - WINDOW:
            points[ts // DAY] = v
    deltas = {str(i): v - points[i - 1] for i, v in points.items() if i - 1 in points}
    daily = list(deltas.values())
    peak = -math.inf
    dd = 0
    for v in points.values():
        peak = max(peak, v)
        dd = max(dd, (peak - v) / scale)
    valid = sorted(
        [f for f in fills if f["coin"] in COINS and t - WINDOW <= f["time"] <= t],
        key=lambda f: f["time"],
    )
    starts = {}
    holds = []
    increases = lossAdds = liqs = closed = 0
    wins = []
    losses = []
    basis = []
    fee = gross = 0
    for f in valid:
        c = f["coin"]
        before = float(f["startPosition"])
        px = float(f["px"])
        direction = 1 if f["side"] == "B" else -1
        after = before + float(f["sz"]) * direction
        if before * direction < 0:
            closed += 1
            if c in starts and (before * after <= 0 or abs(after) < 1e-10):
                holds.append((f["time"] - starts.pop(c)[0]) / 3600000)
        elif before:
            increases += 1
            if c in starts and (px - starts[c][1]) * before < 0:
                lossAdds += 1
        if not before or before * after < 0:
            starts[c] = (f["time"], px)
        liqs += int(bool(f.get("liquidation")))
        pnl = float(f["closedPnl"])
        if pnl > 0:
            wins.append(pnl)
        if pnl < 0:
            losses.append(-pnl)
        gross += pnl
        fee += float(f["fee"])
        if c in eu and 0 <= t - f["time"] < 60000:
            basis.append(abs(eu[c] / px - 1))
    funded = sum(
        float(x["delta"]["usdc"])
        for x in funding
        if x["delta"].get("coin") in COINS
        and (valid[0]["time"] if len(fills) >= 2000 and valid else t - WINDOW)
        <= x["time"]
        <= t
    )
    transfers = [x["delta"] for x in ledger if t - WINDOW <= x["time"] <= t]
    hold = median(holds) if holds else None
    multiple = sum(abs(p["value"]) for p in positions) / max(1, capital)
    days = len(daily)
    risk = sum(daily) / days / max(0.0001 * scale, pstdev(daily)) if days >= 2 else 0
    volume = sum(float(f["sz"]) * float(f["px"]) for f in valid)
    parts = [
        20 * clamp(0.5 + risk),
        20 * clamp(1 - dd / 0.4),
        20
        * (
            0.7 * clamp((hold or 0) / 2)
            + 0.3 * clamp(1 - (median(basis) if basis else 0.005) / 0.005)
        ),
        15 * sum(v > 0 for v in daily) / max(days, 1),
        10 * clamp(1 - multiple / 5 - lossAdds / max(1, increases) - liqs),
        10 * min(1, closed / 30, days / 20),
        5 * clamp(1 - fee / max(0.01, volume * 0.001)),
    ]
    score = round(sum(parts), 2)
    span = (t - valid[0]["time"]) / DAY if valid else 0
    pnl7 = periods["7"]
    ready = (
        days >= 5
        and closed >= 5
        and capital >= 100
        and multiple <= 5
        and not liqs
        and pnl7 is not None
        and span >= 1
        and t - valid[-1]["time"] < 2 * DAY
    )
    return {
        "id": uid,
        "stamp": t,
        "score": score,
        "parts": parts,
        "capital": capital,
        "positions": positions,
        "periods": periods,
        "curve": curve[-180:],
        "equity": equity[-180:],
        "daily": deltas,
        "dd": dd,
        "hold": hold,
        "leverage": multiple,
        "days": days,
        "gross": gross,
        "fees": fee,
        "funding": funded,
        "net": gross - fee + funded,
        "closed": closed,
        "span": span,
        "liquidations": liqs,
        "adds": increases,
        "lossAdds": lossAdds,
        "limited": len(fills) >= 2000 or len(funding) >= 500 or len(ledger) >= 500,
        "deposits": sum(
            float(x.get("usdc", 0)) for x in transfers if x["type"] == "deposit"
        ),
        "withdrawals": sum(
            float(x.get("usdc", 0)) for x in transfers if x["type"] == "withdraw"
        ),
        "transfers": len(transfers),
        "factor": sum(wins) / sum(losses) if losses else None,
        "ratio": (sum(wins) / len(wins)) / (sum(losses) / len(losses))
        if wins and losses
        else None,
        "recent": [
            {
                "t": f["time"],
                "coin": f["coin"],
                "side": f["dir"],
                "price": float(f["px"]),
                "size": float(f["sz"]),
                "pnl": float(f["closedPnl"]),
                "fee": float(f["fee"]),
            }
            for f in reversed(valid[-12:])
        ],
        "grade": "Plus"
        if ready and pnl7 > 0 and gross - fee + funded > 0 and score >= 50
        else "Minus"
        if ready and pnl7 < 0 and gross - fee + funded < 0
        else "Beobachtung",
    }


def correlated(a, b):
    common = a.keys() & b.keys()
    if len(common) < 5:
        return False
    x = [a[k] for k in common]
    y = [b[k] for k in common]
    ax = sum(x) / len(x)
    ay = sum(y) / len(y)
    return sum((u - ax) * (v - ay) for u, v in zip(x, y)) > 0.9 * len(x) * max(
        1e-12, pstdev(x) * pstdev(y)
    )


def ranks(profiles, t):
    top = []
    for p in sorted(profiles, key=lambda p: (-p["score"], p["id"])):
        if t - p["stamp"] > DAY or p["grade"] != "Plus":
            continue
        if not any(correlated(p["daily"], x["daily"]) for x in top):
            top.append(p)
        if len(top) == 100:
            break
    return [p["id"] for p in top]


def consensus(ids, states, t, coin):
    return [
        sum(
            1
            for uid in ids[:n]
            if uid in states
            and 0 <= t - states[uid][0] <= 300000
            and states[uid][1].get(coin, 0) > 0
        )
        for n in (5, 10, 50)
    ]


def choose(f, ids, profile, votes, context, rotation, gmx):
    uid = f["id"]
    long = f["action"] in ("Long", "Mehr Long")
    qualified = uid in ids and long
    whale = f["action"] == "Long" and f["usd"] >= 100000
    return [
        qualified and uid == ids[0],
        *[
            qualified and uid in ids[:n] and len(ids) >= n and count >= n * 0.6
            for n, count in zip((5, 10, 50), votes)
        ],
        whale,
        long and rotation and f["usd"] >= 50000,
        profile.get("grade") == "Minus" and f["action"] == "Short",
        qualified and context.get("flow", 0) >= 0.2,
        qualified and context.get("liq", 0) >= 10000,
        qualified and context.get("trend", False),
        qualified and gmx,
        qualified and (profile.get("hold") or 0) >= 4,
    ]


def control(pool, i, t, uid):
    # Uniform over distinct recently active traders, never over individual fills.
    keys = sorted(
        k for k, v in pool.items() if k != uid and 0 <= t - v["seen"] <= 60000
    )
    if not keys:
        return None
    seed = hashlib.sha256(f"paired/{i}/{t}".encode()).hexdigest()
    return pool[keys[int(seed, 16) % len(keys)]]
