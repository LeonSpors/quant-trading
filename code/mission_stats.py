"""Predeclared diagnostics on synchronized, complete daily returns."""

import itertools
import math
from statistics import NormalDist

import numpy as np
from mission_books import MONTHLY

GOAL = 0.0618
PATHS = 100000
BLOCK = 5
MINIMUM = 90


def bootstrap(x, n=PATHS, valid=None):
    rng = np.random.default_rng(901)
    blocks = np.lib.stride_tricks.sliding_window_view(x, BLOCK)
    if valid is not None:
        blocks = blocks[valid]
    paths = np.empty((n, 31))
    paths[:, 0] = 1
    for j in range(0, n, 5000):
        a = paths[j : j + 5000]
        r = blocks[rng.integers(len(blocks), size=(len(a), 6))].reshape(-1, 30)
        a[:, 1:] = np.cumprod(1 + r, axis=1)
    end = paths[:, -1]
    dd = 1 - (paths / np.maximum.accumulate(paths, axis=1)).min(axis=1)
    losses = x[x < 0]
    return {
        "paths": n,
        "goal": float(np.mean(end >= 1 + GOAL)),
        "loss": float(np.mean(end < 1)),
        "half": float(np.mean(paths.min(axis=1) <= 0.5)),
        "dd": float(np.quantile(dd, 0.95)),
        "fan": np.quantile(paths, [0.05, 0.5, 0.95], axis=0).tolist(),
        "ten": 1 - float(1 + losses.mean()) ** 10 if len(losses) else None,
    }


def sharpe(x):
    return x.mean(axis=0) / np.maximum(x.std(axis=0), 1e-10)


def pbo(r):
    chunks = np.array_split(r, 8)
    ranks = []
    for train in itertools.combinations(range(8), 4):
        winner = np.argmax(sharpe(np.vstack([chunks[j] for j in train])))
        scores = sharpe(np.vstack([chunks[j] for j in range(8) if j not in train]))
        ranks.append(scores[winner] <= np.median(scores))
    return float(np.mean(ranks))


def guard(r):
    nd = NormalDist()
    n, k = r.shape
    sr = sharpe(r)
    # Sixteen signal sources plus the phase seven aggregate.
    trials = k + 17
    benchmark = max(sr.std(), 1 / math.sqrt(n - 1)) * (
        0.423 * nd.inv_cdf(1 - 1 / trials)
        + 0.577 * nd.inv_cdf(1 - 1 / (trials * math.e))
    )
    overfit = pbo(r)
    rng = np.random.default_rng(902)
    out = []
    for x, s in zip(r.T, sr):
        z = (x - x.mean()) / max(x.std(), 1e-10)
        dsr = nd.cdf(
            (s - benchmark)
            * math.sqrt(
                (n - 1)
                / max(1e-9, 1 - (z**3).mean() * s + ((z**4).mean() - 1) * s * s / 4)
            )
        )
        folds = np.array_split(np.arange(n), 5)
        cv = sum(x[f].mean() > 0 and x[: f[0] - BLOCK].mean() > 0 for f in folds[1:])
        blocks = np.add.reduceat(x, np.arange(0, n, BLOCK))
        null = rng.choice([-1, 1], (4096, len(blocks))) @ blocks
        adj = min(1.0, trials * (1 + int((null >= x.sum()).sum())) / 4097)
        stable = all(
            np.convolve(x, np.ones(w), "valid").mean() > 0 for w in [18, 20, 22]
        )
        status = "Verworfen" if x.mean() <= 0 else "Experimentell"
        if (
            cv >= 3
            and stable
            and adj < 0.05
            and dsr > 0.95
            and overfit < 0.2
            and np.prod(1 + x[folds[-1]]) > 1
        ):
            status = "Robust" if n >= 180 else "Validierung"
        out.append(
            {
                "status": status,
                "dsr": dsr,
                "adjusted": adj,
                "cv": int(cv),
                "stable": stable,
                "pbo": overfit,
                "trials": trials,
                "holdout": float(np.prod(1 + x[folds[-1]]) - 1),
            }
        )
    return out


def study(values, n=PATHS):
    if len(values) < MINIMUM:
        return []
    dates, start, end = map(np.array, zip(*values))
    valid = dates[BLOCK - 1 :] - dates[: len(dates) - BLOCK + 1] == BLOCK - 1
    if valid.sum() < MINIMUM // BLOCK:
        return []
    r = (end - start) / np.maximum(start, 1e-9)
    return [
        dict(**g, **bootstrap(x, n, valid))
        if x.std() > 1e-9
        and end[:, j].min() > 0
        and np.count_nonzero(np.abs(end[:, j] - start[:, j] + MONTHLY / 30) > 0.0001)
        >= 30
        else {"status": "Unzureichend"}
        for j, (g, x) in enumerate(zip(guard(r), r.T))
    ]
