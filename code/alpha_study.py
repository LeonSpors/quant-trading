"""Predefined prospective event study. All returns here are fractions of notional."""

import hashlib
import itertools
import math
from datetime import datetime
from statistics import correlation, pstdev
from zoneinfo import ZoneInfo

from lab_signals import DAY

HORIZONS = (5, 30, 60, 300, 900)
PRIMARY = 300
NAMES = (
    "Liquidation",
    "Kaufdruck ohne Anstieg",
    "Open Interest steigt",
    "BTC-Nachlauf",
    "Börsenübergreifend",
    "Absorption nach Liquidation",
)
FOLLOW = ("P7 · Microstructure", "P7 · Sweep", "P7 · Liquidation", "P7 · BTC")
MODELS = ("Logit", "Random Forest", "LightGBM")
NY = ZoneInfo("America/New_York")
MONTH = 0.0618
VERSION = "1"
COOLDOWN = 900000
TRAIN = 7 * DAY
LOCK = 30 * DAY


def phase(t, start):
    return (
        "training" if t < start + TRAIN else "blind" if t < start + LOCK else "forward"
    )


def windows(t, q, vol, btc):
    us = datetime.fromtimestamp(t / 1000, NY)
    opening = us.weekday() < 5 and 570 <= us.hour * 60 + us.minute < 630
    return [
        "Wochenende" if us.weekday() >= 5 else "Werktag",
        "US-Start" if opening else "Außerhalb US-Start",
        "Vor Funding" if 0 < q["fund"] - t <= 1800000 else "Sonstige Funding-Zeit",
        "Hohe Volatilität" if vol > 0.0005 else "Normale Volatilität",
        "Geringe Tiefe" if q["depth"] < 1000 else "Hohe Tiefe",
        "BTC seitwärts" if abs(btc) < 0.0005 else "BTC bewegt",
    ]


def returns(series):
    return [b[1] / a[1] - 1 for a, b in itertools.pairwise(series)]


def signals(t, s, q, past, reference, external, picks=()):
    if (
        len(past) < 55
        or len(reference) < 55
        or q["turnover"] < 500
        or q["ask"] / q["bid"] > 1.002
    ):
        return []

    def movement(rows):
        last = next((x for x in reversed(rows) if t - x[0] >= 10000), None)
        return rows[-1][1] / last[1] - 1 if last else 0

    move = movement(past)
    btc = movement(reference)
    oi = q["oi"] / max(1e-12, past[0][2]) - 1
    common = {int(x[0] // 1000): x for x in reference}
    paired = [x for x in past if x[0] // 1000 in common]
    left = returns(paired)
    right = returns([common[x[0] // 1000] for x in paired])
    corr = (
        correlation(left, right)
        if len(left) >= 30 and pstdev(left) > 0 and pstdev(right) > 0
        else 0
    )
    vol = pstdev(returns(past))
    liq = q["liq"]
    forced = abs(liq) >= max(1000, 0.025 * q["turnover"])
    side = 1 if liq > 0 else -1
    flags = [
        side if forced else 0,
        -1 if q["flow"] > 0.65 and abs(move) < 0.00025 else 0,
        -1 if oi > 0.0005 and move < -0.0005 else 0,
        (1 if btc > 0 else -1)
        if s != "BTCUSDT" and abs(btc) > 0.0007 and abs(move) < 0.5 * abs(btc)
        else 0,
        (1 if external > 0 else -1)
        if external and abs(move) < abs(external) * 0.5
        else 0,
        side
        if forced
        and side * q["book"] > 0.25
        and side * q["flow"] < -0.25
        and abs(move) < 0.0005
        else 0,
    ]
    for i in range(len(FOLLOW)):
        pick = picks[i] if i < len(picks) else None
        flags.append(pick["side"] if pick and pick["symbol"] == s else 0)
    features = [
        q["ask"] / q["bid"] - 1,
        q["book"],
        q["flow"],
        math.log1p(q["turnover"]),
        math.log1p(q["depth"]),
        vol,
        move,
        btc,
        oi,
        corr,
        q["rate"],
        external,
        liq / max(q["turnover"], 1),
        math.sin(2 * math.pi * t / DAY),
        math.cos(2 * math.pi * t / DAY),
    ]
    return [
        (
            (NAMES + FOLLOW)[i],
            d,
            [*features, d, *[int(j == i) for j in range(len(flags))]],
            windows(t, q, vol, btc),
        )
        for i, d in enumerate(flags)
        if d
    ]


def create(t, s, name, side, features, groups, predictions):
    seed = hashlib.sha256(f"{VERSION}/{t}/{s}/{name}".encode()).digest()
    offset = 60 + int.from_bytes(seed[:4], "big") % 241
    return {
        "t": t,
        "symbol": s,
        "name": name,
        "side": side,
        "x": features,
        "groups": groups,
        "pred": predictions,
        "signal": {"due": t + 1000},
        "random": {"due": t + 1000 + offset * 1000},
    }


def advance(probe, t, q, side):
    if t < probe["due"] or probe.get("done"):
        return
    if not q or t - probe.get("last", probe["due"]) > 2500:
        probe.update(done=True, missing=True)
        return
    probe["last"] = t
    if "entry" not in probe:
        if q["depth"] < 100:
            probe.update(done=True, missing=True)
            return
        if q["stamp"] <= probe["due"] - 1000:
            if t - probe["due"] > 2000:
                probe.update(done=True, missing=True)
            return
        probe.update(
            entry=t,
            px=q["ask"] if side > 0 else q["bid"],
            mid=q["mid"],
            fund=q["fund"],
            mfe=0.0,
            mae=0.0,
            peak=0,
            labels={},
        )
        return
    if t >= probe["fund"]:
        probe.update(done=True, missing=True)
        return
    elapsed = (t - probe["entry"]) / 1000
    px = q["bid"] if side > 0 else q["ask"]
    gross = side * (q["mid"] / probe["mid"] - 1)
    executable = side * (px / probe["px"] - 1)
    friction = 0.00075 * (1 + px / probe["px"])
    net = executable - friction
    if gross > probe["mfe"]:
        probe.update(mfe=gross, peak=elapsed)
    probe["mae"] = min(probe["mae"], gross)
    if q["depth"] < 100:
        # Keep the price path but never assume a fill at an undersized quote.
        if any(elapsed >= h + 2 and str(h) not in probe["labels"] for h in HORIZONS):
            probe.update(done=True, missing=True)
        return
    if "fixed" not in probe and (
        gross >= 0.003 or gross <= -0.002 or elapsed >= PRIMARY
    ):
        probe["fixed"] = net
    if "trail" not in probe and (gross <= probe["mfe"] - 0.002 or elapsed >= PRIMARY):
        probe["trail"] = net
    for h in HORIZONS:
        if elapsed >= h and str(h) not in probe["labels"]:
            if elapsed > h + 3:
                probe.update(done=True, missing=True)
                return
            probe["labels"][str(h)] = {
                "gross": gross,
                "net": net,
                "stress": executable - 2 * friction,
                "elapsed": elapsed,
            }
    if elapsed >= HORIZONS[-1]:
        probe["done"] = True


def train(rows):
    # A single deterministic fit. No search over features or hyperparameters.
    from lightgbm import LGBMClassifier
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    inputs, labels = zip(*rows)
    learners = [
        make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=500)),
        RandomForestClassifier(
            n_estimators=60, max_depth=4, min_samples_leaf=15, random_state=42, n_jobs=1
        ),
        LGBMClassifier(
            n_estimators=40,
            num_leaves=7,
            min_child_samples=20,
            learning_rate=0.05,
            n_jobs=1,
            random_state=42,
            verbosity=-1,
        ),
    ]
    for model in learners:
        model.fit(inputs, labels)
    return learners


def predict(models, x):
    if not models:
        return []
    return [
        float(model.booster_.predict([x], num_threads=1)[0])
        if hasattr(model, "booster_")
        else float(model.predict_proba([x])[0][1])
        for model in models
    ]


def add(summary, key, out, control=None):
    a = summary.setdefault(
        key,
        {
            "n": 0,
            "net": 0.0,
            "gross": 0.0,
            "stress": 0.0,
            "wins": 0,
            "control": 0.0,
            "pairs": 0,
            "paired": 0.0,
        },
    )
    a["n"] += 1
    a["wins"] += int(out["net"] > 0)
    for k in ("net", "gross", "stress"):
        a[k] += out[k]
    if control:
        a["pairs"] += 1
        a["control"] += control["net"]
        a["paired"] += out["net"]


def summarize(summary, event):
    p = event["signal"]
    name = event["name"]
    base = event["random"].get("labels", {})
    labels = p.get("labels", {})
    for h, out in labels.items():
        add(summary["signals"], name + "|" + h, out, base.get(h))
    main = labels.get(str(PRIMARY))
    if not main:
        return
    for group in event["groups"]:
        add(summary["groups"], group, main, base.get(str(PRIMARY)))
    for k in ("fixed", "trail"):
        out = {**main, "net": p[k]}
        add(summary["exits"], k, out, main)
    for model, prob in zip(MODELS, event["pred"]):
        if name in FOLLOW:
            model = "P7 · " + model
        take = prob >= 0.55
        add(
            summary["models"],
            model,
            main if take else dict.fromkeys(("net", "stress", "gross"), 0),
            main,
        )
        stats = summary["models"][model]
        stats["accepted"] = stats.get("accepted", 0) + int(take)
        stats["brier"] = stats.get("brier", 0) + (prob - int(main["net"] > 0)) ** 2


def empty():
    return {"signals": {}, "groups": {}, "exits": {}, "models": {}}


def daily_uncertainty(values):
    # Normal approximation over paired daily blocks, two-sided family correction.
    n = len(values)
    if n < 20:
        return None
    from statistics import NormalDist

    return (
        NormalDist().inv_cdf(1 - 0.05 / (2 * len(NAMES)))
        * pstdev(values)
        / math.sqrt(n - 1)
    )
