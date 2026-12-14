"""Independent, self-financing cross-margin paper accounts."""

import math
import os

import numpy as np
from lab_signals import DAY

MONTHLY = float(os.getenv("MONTHLY_USD") or 360 / 365)
if not 0 <= MONTHLY < 100:
    raise ValueError("Check monthly expense")
FEE = 0.00055
NAMES = [
    "Gleichgewicht",
    "Risikoparität",
    "Inverse Volatilität",
    "Korrelation",
    "Marktregime",
    "50 % Reserve",
    "¼ Kelly",
]
LEV = [1, 1.5, 2, 3, 5, 7]


def weights(n, history, regime):
    equal = np.ones(n) / n
    result = [
        equal,
        equal * 0,
        equal * 0,
        equal * 0,
        equal * (0.5 if regime == "Impuls" else 1),
        np.array([1 / n if j % 2 == 0 else 0 for j in range(n)]),
        equal * 0,
    ]
    if len(history) >= 49:
        x = np.array(history[-169:])
        r = np.diff(x, axis=0) / np.maximum(x[:-1], 0.01)
        cov = np.cov(r.T) + np.eye(n) * 1e-10
        vol = np.sqrt(cov.diagonal())
        active = r.std(axis=0) > 1e-6
        inv = active / vol

        def norm(v):
            return v / max(1e-12, v.sum())

        result[2] = norm(inv)
        result[3] = norm(active / (1 + np.abs(cov / np.outer(vol, vol)) @ active))
        w = inv.copy()
        for _ in range(35):
            for j in np.flatnonzero(active):
                b = cov[j] @ w - cov[j, j] * w[j]
                w[j] = (math.sqrt(b * b + 4 * cov[j, j]) - b) / (2 * cov[j, j])
        result[1] = norm(w)
        k = np.clip(0.25 * r.mean(axis=0) / vol**2, 0, 0.2) * active
        result[6] = k / max(1, k.sum())
    return result + [equal] * len(LEV)


def accounts():
    return [
        {
            "name": name,
            "lev": lev,
            "net": 100,
            "peak": 100,
            "dd": 0,
            "fees": 0,
            "cost": 0,
            "funding": 0,
            "gross": 0,
            "slip": 0,
            "margin": 0,
            "mm": 0,
            "positions": {},
            "last": {},
            "due": {},
            "fills": 0,
            "skips": 0,
            "liquidated": False,
        }
        for name, lev in zip(NAMES + [str(v) + "×" for v in LEV], [1] * 7 + LEV)
    ]


def targets(weight, legs, quotes, spec, capital):
    target = {}
    skipped = 0
    for w, group in zip(weight, legs):
        if not w or not group:
            continue
        total = sum(abs(q) * quotes[s]["mark"] for s, q in group.items())
        batch = {}
        for s, q in group.items():
            step, minimum, minqty, _, limit, _maxlev, *_ = spec[s]
            size = math.floor(abs(q) * capital * w / total / step + 1e-9) * step
            value = size * quotes[s]["mark"]
            if size < minqty or value < minimum or value > limit:
                break
            batch[s] = math.copysign(size, q)
        else:
            for s, q in batch.items():
                target[s] = target.get(s, 0) + q
            continue
        skipped += 1
    return {s: round(q, 12) for s, q in target.items() if abs(q) > 1e-12}, skipped


def update(a, t, start, quotes, spec, signals=None):
    if a["liquidated"]:
        return
    old = a["positions"]
    for s, q in old.items():
        z = quotes[s]
        a["gross"] += q * (z["mark"] - a["last"][s])
        due, rate = a["due"][s]
        if due <= t:
            a["funding"] += q * z["mark"] * rate
            a["due"][s] = [max(z["due"], due + z["period"]), z["rate"]]
        elif z["due"] == due:
            a["due"][s][1] = z["rate"]
    a["cost"] = MONTHLY * (t - start) / (30 * DAY)

    def equity():
        return 100 + a["gross"] - a["fees"] - a["funding"] - a["cost"] - a["slip"]

    def maintenance(pos):
        return sum(
            abs(q) * quotes[s]["mark"] * (spec[s][3] + FEE) for s, q in pos.items()
        )

    new = old
    if equity() <= maintenance(old):
        a["liquidated"] = True
        new = {}
    elif signals is not None:
        new, skip = targets(*signals, quotes, spec, equity() * a["lev"] * 0.97)
        a["skips"] += skip
        if any(
            a["lev"] > spec[s][5] or abs(q) * quotes[s]["mark"] > spec[s][4]
            for s, q in new.items()
        ):
            new = {}
            a["skips"] += 1
    for s in old.keys() | new.keys():
        q = new.get(s, 0) - old.get(s, 0)
        if not q:
            continue
        z = quotes[s]
        # Size increases must also clear the minimum after netting.
        if abs(new.get(s, 0)) > abs(old.get(s, 0)) and (
            abs(q) * z["mark"] < spec[s][1] or abs(q) < spec[s][2]
        ):
            a["skips"] += 1
            if s in old:
                new[s] = old[s]
            else:
                new.pop(s, None)
            continue
        px = (z["ask"] if q > 0 else z["bid"]) * (1 + math.copysign(0.0001, q))
        a["slip"] += q * (px - z["mark"])
        a["fees"] += abs(q) * px * FEE
        a["fills"] += 1
        if s in new and s not in old:
            a["due"][s] = [z["due"], z["rate"]]
    a["due"] = {s: a["due"][s] for s in new}
    a["positions"] = new
    a["last"] = {s: quotes[s]["mark"] for s in new}
    a["margin"] = sum(abs(q) * a["last"][s] for s, q in new.items()) / a["lev"]
    a["mm"] = maintenance(new)
    a["net"] = max(0, equity())
    a["peak"] = max(a["peak"], a["net"])
    a["dd"] = max(a["dd"], 1 - a["net"] / a["peak"])
