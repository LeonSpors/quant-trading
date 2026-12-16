"""Isolated Swing Copy simulation. Clocks use UTC epoch minutes."""

import hashlib
import math
from statistics import mean, stdev

import numpy as np

MIX = {
    "Drittel": [1 / 3] * 3,
    "Fokus": [0.25, 0.25, 0.5],
    "Langfristig": [0.2, 0.2, 0.6],
}
BASE = "Referenz"
ADAPT = "Adaptiv"
STOPS = ["Fest", "ATR", "Trailing", "Zeit", "Portfoliostopp"]
STRESS = ["Kosten ×2", "Ausfall 10 %", "Verzug 5 min", "Long", "Short"]
MODES = [BASE, *MIX, "Risikogewichtet", ADAPT, *STOPS, *STRESS]
HOLDS = [0, 1440, 10080]
OPS = 12 / 365


def allocation(curves):
    if min(map(len, curves)) < 31:
        return MIX["Drittel"]
    r = np.diff(np.array([c[-31:] for c in curves]), axis=1) / np.maximum(
        0.01, np.array([c[-31:-1] for c in curves])
    )
    cov = np.cov(r)
    # Shrink unstable short-window covariance toward its diagonal.
    cov = 0.5 * cov + 0.5 * np.diag(np.diag(cov)) + np.eye(3) * 0.00001
    w = 1 / np.sqrt(cov.diagonal())
    for _ in range(10):
        w /= sum(w)
        w = 0.5 * w + 0.5 * (w @ cov @ w) / 3 / np.maximum(cov @ w, 0.000001)
    return (w / sum(w)).tolist()


def exposure(curve):
    high = max(curve)
    draw = 1 - curve[-1] / high
    daily = (
        [b / max(a, 0.01) - 1 for a, b in zip(curve[-21:-1], curve[-20:])]
        if len(curve) >= 21
        else []
    )
    scale = (
        min(1, 0.30 / max(0.00001, stdev(daily) * math.sqrt(365))) if daily else 1 / 3
    )
    return scale * (0 if draw >= 0.20 else 0.5 if draw >= 0.10 else 1)


def new():
    return {
        "days": 0,
        "fills": 0,
        "gaps": 0,
        "recent": {},
        "queue": {},
        "close": {},
        "tr": [],
        "wallets": 0,
        "accounts": [
            {
                "mode": mode,
                "cash": 100.0,
                "peak": 100.0,
                "dd": 0.0,
                "series": [100.0],
                "positions": {},
                "journal": [],
                "miss": 0,
                "ops": 0.0,
                "blocked": 0,
            }
            for mode in MODES
        ],
    }


def value(a):
    return a["cash"] + sum(
        (p["mark"] - p["px"]) * p["q"] for p in a["positions"].values()
    )


def charge(a, p, qty, px, volume):
    amount = abs(qty) * px
    mult = 2 if a["mode"] == "Kosten ×2" else 1
    fee = amount * 0.00045 * mult
    slip = amount * (0.0004 + (0.002 if volume < amount * 10 else 0)) * mult
    a["cash"] -= fee + slip
    p["fees"] += fee
    p["slip"] += slip


def finish(a, key, m, px, volume, why):
    p = a["positions"].pop(key)
    charge(a, p, p["q"], px, volume)
    gross = p["q"] * (px - p["px"])
    a["cash"] += gross
    p.update(
        end=m,
        exit=px,
        reason=why,
        gross=gross + p["realised"],
        net=gross + p["realised"] - p["fees"] - p["slip"] - p["funding"],
    )
    a["journal"].append(p)


def stop(p, mode, bar):
    o, h, l, _, _ = bar
    side = p["side"]
    limit = p.get("limit")
    if limit is not None and (l <= limit if side == 1 else h >= limit):
        return min(o, limit) if side == 1 else max(o, limit)
    if mode == "Trailing":
        p["limit"] = max(limit, 0.95 * h) if side == 1 else min(limit, 1.05 * l)
    return None


def correlated(p, c, side, corr):
    return p["coin"] == c or corr.get((p["coin"], c), 0) * side * p["side"] >= 0.7


def run(state, start, signals, people, bars, rates, final=False):
    accounts = state["accounts"]
    queue = state["queue"]
    recent = state["recent"]
    prices = state["close"]
    corr = {}
    if prices and min(map(len, prices.values())) >= 21:
        r = np.diff(np.log([v[-21:] for v in prices.values()]), axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            matrix = np.nan_to_num(np.corrcoef(r))
        corr = {
            (u, v): float(matrix[i, j])
            for i, u in enumerate(prices)
            for j, v in enumerate(prices)
        }
    ref = accounts[0]["series"]
    scale = exposure(ref)
    weights = allocation(state.get("legs", [[100.0]] * 3))
    state.update(scale=scale, weights=weights)
    for a in accounts:
        a["budget"] = max(0, value(a))
    for m in range(start, start + 1440):
        batch = queue.pop(str(m), [])
        changes = {(e[0], e[1]): e for e, _, _ in batch}
        choices = [e for e, ok, _ in batch if ok]
        delayed = queue.pop("d" + str(m), [])
        for a in accounts:
            mode = a["mode"]
            adaptive = mode == ADAPT
            mix = mode in MIX or mode == "Risikogewichtet" or adaptive
            slots = MIX.get(mode, weights if mix else [0, 0, 1])
            pos = a["positions"]
            delayed_mode = mode == "Verzug 5 min"
            for j, w in enumerate(slots):
                if not w:
                    continue
                k = str(j)
                p = pos.get(k)
                if p:
                    c = p["coin"]
                    bar = bars[c].get(m)
                    volume = recent[c]["v"]
                    if m % 60 == 0:
                        funding = p["q"] * p["mark"] * rates[c][m]
                        a["cash"] -= funding
                        p["funding"] += funding
                    e = changes.get((p["uid"], c))
                    if e:
                        if not j and (e[3] * p["side"] <= 0 or e[8]):
                            p["out"] = "Quelle"
                        if e[3] != e[2]:
                            p["changes"].append([m, e[2], e[3]])
                    if adaptive and not scale:
                        p["out"] = "Pause"
                    if j and m >= p["start"] + p["hold"]:
                        p.setdefault("out", "Zeit")
                    if not bar or not bar[4]:
                        if final and m == start + 1439:
                            finish(a, k, m, p["mark"], 0, "Letzter Kurs")
                        continue
                    if adaptive and not p.get("out"):
                        allowed = max(0, a["budget"] * 1.5 * w * scale)
                        current = abs(p["q"]) * bar[0]
                        if current - allowed >= 10:
                            if allowed < 10:
                                p["out"] = "Budget"
                            else:
                                delta = p["q"] * (1 - allowed / current)
                                charge(a, p, delta, bar[0], volume)
                                realised = delta * (bar[0] - p["px"])
                                a["cash"] += realised
                                p["realised"] += realised
                                p["q"] -= delta
                                p["reductions"].append([m, delta, bar[0]])
                    if p.get("out"):
                        finish(a, k, m, bar[0], volume, p["out"])
                        continue
                elif m >= a["blocked"] and not (final and m == start + 1439):
                    for uid, c, _, after, *_ in delayed if delayed_mode else choices:
                        side = 1 if after > 0 else -1
                        if (mode == "Short" and side > 0) or (
                            mode == "Long" and side < 0
                        ):
                            continue
                        if (
                            mode == "Ausfall 10 %"
                            and int(
                                hashlib.sha256(f"{uid}/{c}/{m}".encode()).hexdigest(),
                                16,
                            )
                            % 10
                            == 0
                        ):
                            a["miss"] += 1
                            break
                        if adaptive and any(
                            x["uid"] == uid or correlated(x, c, side, corr)
                            for x in pos.values()
                        ):
                            a["miss"] += 1
                            continue
                        prior = recent.get(c, {})
                        volume = prior.get("v", 0)
                        cap = min(a["budget"], max(0, value(a))) * 1.5
                        size = min(
                            cap * w * (scale if adaptive else 1),
                            cap - sum(abs(x["mark"] * x["q"]) for x in pos.values()),
                        )
                        if size < 10 or volume < size * 10:
                            a["miss"] += 1
                            continue
                        if mode == "ATR" and len(prior["ranges"]) < 60:
                            continue
                        bar = bars[c].get(m)
                        if not bar or not bar[4]:
                            a["miss"] += 1
                            break
                        px = bar[0]
                        p = {
                            "uid": uid,
                            "coin": c,
                            "side": side,
                            "start": m,
                            "px": px,
                            "mark": px,
                            "q": side * size / px,
                            "hold": 4320 if mode == "Zeit" else HOLDS[j],
                            "fees": 0.0,
                            "slip": 0.0,
                            "funding": 0.0,
                            "mae": 0.0,
                            "mfe": 0.0,
                            "changes": [],
                            "capital": value(a),
                            "initial": side * size / px,
                            "reductions": [],
                            "realised": 0.0,
                        }
                        if mode in ("Fest", "Trailing"):
                            p["limit"] = px * (1 - 0.05 * side)
                        if mode == "ATR":
                            p["limit"] = px - side * 3 * mean(prior["ranges"])
                        pos[k] = p
                        charge(a, p, p["q"], px, volume)
                        break
                if p:
                    trigger = stop(p, mode, bar)
                    low, high = sorted(p["q"] * (v - p["px"]) for v in (bar[1], bar[2]))
                    if trigger is not None:
                        low = high = p["q"] * (trigger - p["px"])
                    p["mae"] = min(p["mae"], low + p["realised"])
                    p["mfe"] = max(p["mfe"], high + p["realised"])
                    p["mark"] = bar[3]
                    if trigger is not None:
                        finish(a, k, m, trigger, volume, mode)
                    elif final and m == start + 1439:
                        finish(a, k, m + 1, bar[3], bar[4], "Ende")
            v = value(a)
            a["peak"] = max(a["peak"], v)
            a["dd"] = max(a["dd"], min(1, 1 - v / a["peak"]))
            if pos and v <= 0.1 * sum(abs(p["mark"] * p["q"]) for p in pos.values()):
                for p in pos.values():
                    p["out"] = "Margin"
            if mode == "Portfoliostopp" and pos and v < 0.85 * a.get("anchor", 100):
                for p in pos.values():
                    p["out"] = "Portfolio"
                a["blocked"] = m + 7 * 1440
                a["anchor"] = max(0, v)
            if mode == "Portfoliostopp":
                a["anchor"] = max(a.get("anchor", 100), v)
        for c, series in bars.items():
            b = series.get(m)
            z = recent.setdefault(c, {"ranges": []})
            z["v"] = b[4] if b else 0
            if b and b[4]:
                last = z.get("px", b[0])
                z["ranges"] = (z["ranges"] + [max(b[1], last) - min(b[2], last)])[-60:]
                z["px"] = b[3]
        for e in signals.get(m, []):
            uid, c, before, after, _, _, _, hours, reset = e
            ok = bool(
                uid in people
                and hours >= 4
                and after
                and (before * after <= 0 or reset)
            )
            queue.setdefault(str(m + 1), []).append([e, ok, m])
            if ok:
                queue.setdefault("d" + str(m + 6), []).append(e)
    for c, z in recent.items():
        prices[c] = (prices.get(c, []) + [z["px"]])[-21:]
    for a in accounts:
        cost = min(OPS, max(value(a), 0))
        a["cash"] -= cost
        a["ops"] += cost
        a["series"].append(max(0, value(a)))
        a["dd"] = max(a["dd"], 1 - a["series"][-1] / a["peak"])
    state["days"] += 1
    state["gaps"] += sum(1440 - len(b) for b in bars.values())
