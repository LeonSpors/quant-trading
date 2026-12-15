"""Fixed experiments. Each round trip uses at most half the current balance, no leverage."""

import numpy as np
from smart_rules import DAY

TARGET = 0.0618
CUT = 1797292800000  # 2026-12-15 UTC
SCENARIOS = [
    "Taker 6 h",
    "Maker 6 h",
    "Taker 12 h",
    "Kosten ×2",
    "+1 h",
    "Liquidität ×10",
    "Trend > 1 %",
]
RULES = [
    "BTC-Filter",
    "Relative Stärke",
    "Ausbruch",
    "Volatilität",
    "Funding",
    "Momentum",
    "Adaptives Risiko",
    "Marktregime",
]


OVERHEAD = 12 / 36500


def balances(daily):
    """Daily trading returns exclude fixed costs. Stop at insolvency."""
    level = 1.0
    for rate in daily:
        level = max(0.0, level * (1 + rate) - OVERHEAD)
        yield level


def paths(samples):
    equity = np.ones((len(samples), samples.shape[1] + 1))
    for j in range(samples.shape[1]):
        equity[:, j + 1] = np.maximum(0, equity[:, j] * (1 + samples[:, j]) - OVERHEAD)
    return equity


def monte(daily):
    if len(daily) < 90:
        return None
    windows = np.lib.stride_tricks.sliding_window_view(daily, 5)
    draws = np.random.default_rng(1515).integers(len(windows), size=(10000, 6))
    equity = paths(windows[draws].reshape(-1, 30))
    dd = (1 - equity / np.maximum.accumulate(equity, axis=1)).max(axis=1)
    r = equity[:, -1] - 1
    return {
        "loss": np.mean(r < 0),
        "goal": np.mean(r >= TARGET),
        "tail": np.mean(r <= -0.1),
        "dd": np.quantile(dd, 0.95),
        "q": np.quantile(r, [0.05, 0.5, 0.95]).tolist(),
        "bins": np.histogram(r, [-np.inf, -0.1, -0.05, 0, 0.03, TARGET, 0.1, np.inf])[
            0
        ].tolist(),
    }


def metrics(g, n, count):
    equity = np.array([1.0, *balances(n)])
    active = equity[:-1] > 0
    returns = np.diff(equity) / np.where(active, equity[:-1], 1.0)
    sd = returns.std()
    monthly = None
    if len(n) >= 30:
        monthly = (
            paths(np.lib.stride_tricks.sliding_window_view(n, 30))[:, -1].mean() - 1
        )
    return {
        "days": len(n),
        "gross": (g * equity[:-1]).sum(),
        "net": equity[-1] - 1,
        "dd": (1 - equity / np.maximum.accumulate(equity)).max(),
        "trades": int(count[active].sum()),
        "monthly": monthly,
        "t": returns.mean() / sd * np.sqrt(len(n)) if sd > 1e-10 else None,
        "worst": returns.min(),
        "best": returns.max(),
        "ruin": bool(equity.min() <= 0),
    }


def report(start, gross, net, trades, simulate=True):
    g, n, c = map(np.asarray, (gross, net, trades))
    equity = np.array([1.0, *balances(n)])
    a, b = len(n) // 2, 3 * len(n) // 4

    def score(i, j):
        return metrics(g[i:j], n[i:j], c[i:j])

    return {
        "full": score(0, None),
        "train": score(0, a),
        "validation": score(a, b),
        "hold": score(b, None),
        "folds": [score(i, i + 90) for i in range(0, len(n), 90)],
        "curve": [
            [start + i * DAY, v, w]
            for i, (v, w) in enumerate(zip((g * equity[:-1]).cumsum(), equity[1:] - 1))
        ],
        "mc": monte(n[b:]) if simulate and c[b:].sum() >= 30 else None,
    }


H = 3600000


def simulate(start, prices, funding=None):
    # OHLC and quote volume, hourly rows. Completed signals at h-2, entry at h.
    o, _high, low, close, volume = prices.transpose(2, 0, 1)
    days = len(o) // 24
    if days < 5 or len(o) % 24:
        raise ValueError("whole days required")
    venue = "Linear" if funding is not None else "EU"
    out = []
    for scenario, title in enumerate(SCENARIOS):
        duration = 12 if scenario == 2 else 6
        step = duration
        entry = np.arange(0, len(o), step) + int(scenario == 4)
        # Liquidate on last completed bar before each split, no shared exposure.
        exit_ = np.minimum(entry + duration - 1, (entry // 24 + 1) * 24 - 1)
        signal = entry - 2 - int(scenario == 4)
        past = np.lib.stride_tricks.sliding_window_view(close, 49, axis=0)[signal - 48]
        valid = (signal[:, None] >= 48) & np.isfinite(past).all(axis=2)
        momentum = past[:, :, -1] / past[:, :, 24] - 1
        trend = momentum[:, 0, None] > 0
        vol = np.std(np.diff(np.log(past), axis=2), axis=2)
        breakout = past[:, :, -1] > past[:, :, 24:-1].max(axis=2)
        drift = past[:, :, -1] / past[:, :, 0] - 1
        ranks = [
            np.where(trend, momentum, np.nan),
            momentum - momentum[:, 0, None],
            np.where(breakout, momentum, np.nan),
            np.where(momentum > 0, 0.03 - vol, np.nan),
            None,
            momentum,
            np.where(vol > 0, momentum / np.maximum(vol, 0.00001), np.nan),
            np.where(trend & (drift > 0) & (vol < 0.015), momentum, np.nan),
        ]
        if funding is not None:
            recent = np.lib.stride_tricks.sliding_window_view(funding, 8, axis=0)[
                signal - 7
            ]
            ranks[4] = np.where(
                np.isfinite(recent).any(axis=2), -np.nansum(recent, axis=2), np.nan
            )
        for k, rank in enumerate(ranks):
            if rank is None:
                continue
            mask = valid & (rank > 0)
            if k in (0, 1, 7):
                mask &= valid[:, 0, None]
            if scenario == 6:
                mask &= momentum > 0.01
            chosen = np.where(mask, rank, -np.inf).argmax(axis=1)
            idx = np.arange(len(entry)), chosen
            active = mask.any(axis=1)
            size = np.where(
                k == 6, 0.5 * np.minimum(1, 0.005 / np.maximum(0.00001, vol[idx])), 0.5
            )
            buy = o[entry, chosen]
            sell = close[exit_, chosen]
            liquid = volume[signal, chosen] >= (500000 if scenario == 5 else 50000)
            ok = (
                liquid
                & np.isfinite(buy + sell)
                & (volume[entry, chosen] > 0)
                & (volume[exit_, chosen] > 0)
            )
            for j in range(duration):
                ok &= np.isfinite(close[np.minimum(entry + j, exit_), chosen])
            maker = scenario == 1
            if maker:
                limit = close[entry - 1, chosen] * 0.9995
                ok &= (buy > limit) & (low[entry, chosen] < limit)
                buy = limit
            carry = np.zeros(len(entry))
            if funding is not None:
                for j in range(1, duration):
                    at = entry + j
                    rate = funding[np.minimum(at, len(o) - 1), chosen]
                    expected = (at <= exit_) & (at % 8 == 0)
                    ok &= ~expected | np.isfinite(rate)
                    carry += np.where(at <= exit_, np.nan_to_num(rate), 0)
            done = active & ok
            # EU 10 bp each way. Linear 5.5 bp taker, 2 bp maker.
            fee = 0.001 if venue == "EU" else 0.00055
            friction = 0.0003 + np.minimum(0.001, np.nan_to_num(vol[idx]) * 0.03)
            ratio = sell / buy
            cost = (fee + friction) * ratio + (
                (0.001 if venue == "EU" else 0.0002) if maker else fee + friction
            )

            gross = np.where(done, size * (ratio - 1), 0.0).reshape(days, -1)
            charges = size * (cost * (2 if scenario == 3 else 1) + carry)
            returns = gross - np.where(done, charges, 0.0).reshape(days, -1)
            # Size each subsequent position on realized net equity.
            factors = np.maximum(0, 1 + returns).cumprod(axis=1)
            g = (gross * np.c_[np.ones(days), factors[:, :-1]]).sum(axis=1)
            n = factors[:, -1] - 1
            stats = report(
                start, g, n, done.reshape(days, -1).sum(axis=1), not scenario
            )
            if scenario:
                for key in ["curve", "folds", "train", "validation", "mc"]:
                    stats.pop(key)
            out.append(
                dict(
                    venue=venue,
                    name=RULES[k],
                    case=title,
                    miss=int((active & ~ok).sum()),
                    **stats,
                )
            )
    return out
