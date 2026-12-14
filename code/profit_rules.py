"""Frozen entry hypotheses. No historical fitting or adaptive parameter search."""

import itertools
from math import sqrt
from statistics import correlation, pstdev

from lab_signals import DAY, SYMBOLS

MIN = 60000
HOUR = 60 * MIN
WINDOW = 30 * DAY
TARGET = 0.0618
OPERATING = 360 / 365
GROUPS = {
    "Ausführung": [
        "Referenz",
        "Post-only",
        "Maker beidseitig",
        "Dynamisches Limit",
        "Geduldig",
        "Kostenfilter",
    ],
    "Auswahl": ["Alle", "Top 50 %", "Top 25 %", "Top 10 %", "Kosten 3×", "Kosten 5×"],
    "Einstieg": [
        "Liquidation Exhaustion",
        "Funding-Extreme",
        "OI-Divergenz",
        "Relative Stärke",
        "Volatilitätsausbruch",
        "Spot / Perpetual",
    ],
    "Ausstieg": [
        "Stopp / Ziel",
        "Volatilität",
        "Trailing",
        "Zeit",
        "Signalwechsel",
        "Teilgewinn",
    ],
    "Marktneutral": ["Long / Short"],
    "Kapital": ["100 $", "250 $", "500 $", "1.000 $", "5.000 $"],
}
SIZES = [100, 250, 500, 1000, 5000]
# Include prior comparisons and both cost scenarios.
TRIALS = 48 + 30 + 2 * sum(map(len, GROUPS.values()))
BTC = SYMBOLS[0]


def registry():
    return [
        {
            "id": f"{j}.{i}",
            "group": g,
            "name": name,
            "capital": SIZES[i] if j == 5 else 100,
        }
        for j, (g, names) in enumerate(GROUPS.items())
        for i, name in enumerate(names)
    ]


def corr(a, b):
    return correlation(a, b) if min(pstdev(a), pstdev(b)) > 0 else 0


def features(history):
    if len(history) < 16:
        return {}
    x = history[-16:]
    if any(not 0 < b["t"] - a["t"] < 90000 for a, b in itertools.pairwise(x)):
        return {}
    moves = {}
    for s in SYMBOLS:
        if all(s in h for h in x):
            v = [h[s]["mid"] for h in x]
            moves[s] = [b / a - 1 for a, b in itertools.pairwise(v)]
    if BTC not in moves:
        return {}
    result = {}
    for s, r in moves.items():
        z = x[-1][s]
        if z["spread"] > 0.002 or z["depth"] < 100:
            continue
        change = z["mid"] / x[0][s]["mid"] - 1
        oi = z["oi"] / x[0][s]["oi"] - 1 if x[0][s]["oi"] and z["oi"] else None
        vol = pstdev(r)
        rho = corr(r, moves[BTC])
        liquid = sum(h[s]["liq"] for h in x[-3:])
        # Range proxy, not a return forecast. Liquidations and high BTC overlap reduce quality.
        cost = 0.0011 + z["spread"] + 0.0002
        move = vol * sqrt(30)
        quality = (
            move
            / cost
            * min(1, z["depth"] / 5000)
            * (0.25 + 0.75 * z["fill"])
            / (1 + abs(rho) + abs(liquid) / max(z["depth"], 1))
        )
        result[s] = {
            "change": change,
            "vol": vol,
            "oi": oi,
            "liquid": liquid,
            "rate": z["rate"],
            "basis": z["basis"],
            "rho": rho,
            "quality": quality,
            "ratio": move / cost,
            "last": r[-1],
            "shock": sum(r[-3:]),
            "breakout": pstdev(r[-6:-1]) < 0.6 * pstdev(r[:-6])
            and abs(r[-1]) > max(0.001, 2 * pstdev(r[:-1])),
        }
    return result


def candidates(f, prior):
    if len(f) < 4:
        return None
    ranked = sorted(f, key=lambda s: f[s]["change"])
    base = max(ranked, key=lambda s: abs(f[s]["change"]))
    z = f[base]
    direction = 1 if z["change"] > 0 else -1
    rank = (
        sum(score < z["quality"] for score in prior) / len(prior)
        if len(prior) >= 10
        else None
    )

    def best(field, condition, sign):
        choices = [s for s in ranked if condition(f[s])]
        if choices:
            s = max(choices, key=lambda s: abs(f[s][field]))
            return {s: sign(f[s])}
        return {}

    def opposite(v):
        return -1 if v > 0 else 1

    basis = best(
        "basis", lambda x: x["basis"] is not None and x["basis"] > 0.004, lambda x: -1
    )
    if basis:
        basis["@" + next(iter(basis))] = 1
    entries = [
        best(
            "liquid",
            lambda x: (
                abs(x["liquid"]) >= 10000
                and x["shock"] * x["liquid"] < 0
                and x["last"] * x["liquid"] > 0
            ),
            lambda x: -opposite(x["liquid"]),
        ),
        best("rate", lambda x: abs(x["rate"]) >= 0.0005, lambda x: opposite(x["rate"])),
        best(
            "oi",
            lambda x: (
                x["oi"] is not None and x["oi"] < -0.003 and abs(x["change"]) > 0.003
            ),
            lambda x: opposite(x["change"]),
        ),
        {ranked[-1]: 1, ranked[0]: -1}
        if f[ranked[-1]]["change"] - f[ranked[0]]["change"] > 0.003
        else {},
        best("last", lambda x: x["breakout"], lambda x: -opposite(x["last"])),
        basis,
    ]
    neutral = {s: 1 for s in ranked[-2:]} | {s: -1 for s in ranked[:2]}
    return {
        "base": {base: direction},
        "entries": entries,
        "neutral": neutral,
        "rank": rank,
        "score": z["quality"],
        "ratio": z["ratio"],
        "vol": z["vol"],
    }


def decision(key, p):
    g, i = map(int, key.split("."))
    if g == 2:
        return p["entries"][i], True
    if g == 4:
        return p["neutral"], True
    accept = True
    if g == 1 and i in (1, 2, 3):
        accept = p["rank"] is not None and p["rank"] >= [0, 0.5, 0.75, 0.9][i]
    if g == 1 and i >= 4:
        accept = p["ratio"] >= (3 if i == 4 else 5)
    if key == "0.5":
        accept = p["ratio"] >= 2
    return p["base"], accept
