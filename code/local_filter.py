"""Daily walk-forward filter for signed, one-based rotation picks.

Features use only completed four-hour bars. Fit the selected asset's next-day
signed return after approximate funding. The regression never consumes fills
or future execution assumptions. Price and funding labels require a full day
and the following funding bucket, so leave a full calendar day embargo.
"""

import numpy as np
import pandas as pd

BARS = 6
MIN_PICKS = 90
WINDOW = 365
ROUND_TRIP = 0.0015


def _examples(frames, targets):
    """Build day rows for the symbol chosen at 00 UTC, in frame insertion order."""
    index = targets.index
    if (
        not len(index)
        or index[0] != index[0].normalize()
        or not index.equals(pd.date_range(index[0], periods=len(index), freq="4h"))
    ):
        raise ValueError(
            "Expected uninterrupted four-hour data starting at UTC midnight"
        )
    if not frames or any(not f.index.equals(index) for f in frames.values()):
        raise ValueError("Frame and signal calendars must match")
    picks = targets.iloc[::BARS].to_numpy(dtype=float)
    if (
        not np.isfinite(picks).all()
        or (np.abs(picks) > len(frames)).any()
        or (picks != np.trunc(picks)).any()
    ):
        raise ValueError("Out-of-range rotation pick")
    side = np.sign(picks)
    asset = np.maximum(0, np.abs(picks).astype(int) - 1)

    def column(name):
        return pd.DataFrame({key: frame[name] for key, frame in frames.items()})

    def selected(values):
        return values.to_numpy()[::BARS][np.arange(len(asset)), asset]

    close = column("c")
    previous = close.shift()
    daily = previous.pct_change(BARS, fill_method=None)
    weekly = previous.pct_change(7 * BARS, fill_method=None)
    risk = previous.pct_change(fill_method=None).rolling(7 * BARS).std() * np.sqrt(BARS)
    fund = column("fund").rolling(BARS).sum()
    features = np.column_stack(
        [
            side * selected(daily),
            side * selected(weekly),
            selected(risk),
            side * weekly.median(axis=1).iloc[::BARS].to_numpy(),
            side * selected(fund.shift()),
        ]
    )
    # The opening settlement belongs to the previous holding. Include the
    # next midnight bucket instead. These labels only enter later training.
    forward = close.shift(1 - BARS) / column("o") - 1 - fund.shift(-BARS)
    labels = side * selected(forward)
    labels[side == 0] = np.nan
    return features, labels


def _accept(x, y):
    """Roll a centered ridge regression. Keep baseline picks during warm-up."""
    finite = np.isfinite(x).all(axis=1)
    useful = finite & np.isfinite(y)
    keep = np.ones(len(y), dtype=bool)
    for i in range(MIN_PICKS + 1, len(y)):
        window = slice(max(0, i - WINDOW - 1), i - 1)
        valid = useful[window]
        if valid.sum() < MIN_PICKS:
            continue
        if not finite[i]:
            keep[i] = False
            continue
        history = x[window][valid]
        mu = history.mean(axis=0)
        sigma = np.maximum(history.std(axis=0), 1e-8)
        design = np.clip((history - mu) / sigma, -4, 4)
        test = np.clip((x[i] - mu) / sigma, -4, 4)
        returns = y[window][valid].clip(-0.1, 0.1)
        center = design.mean(axis=0)
        design -= center
        # Mean squared error plus unit L2 penalty. Intercept is unpenalized.
        gram = design.T @ design + len(history) * np.eye(x.shape[1])
        beta = np.linalg.solve(gram, design.T @ (returns - returns.mean()))
        keep[i] = returns.mean() + (test - center) @ beta > ROUND_TRIP
    return keep


def filter_targets(frames, targets):
    """Copy or veto each midnight pick through the following six trading bars."""
    x, y = _examples(frames, targets)
    accepted = _accept(x, y)
    picks = targets.iloc[::BARS].where(accepted, 0)
    return picks.reindex(targets.index, method="ffill")
