"""Run offline after the first public data download."""

import argparse
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from futures_data import load, signals
from futures_engine import Settings, replay

CONTROL = pd.Timestamp("2025-10-14")
DAY = pd.Timedelta(days=1)
BASE = Settings()
VARIANTS = {
    f"{rule}_{lev}x": (
        rule,
        replace(BASE, leverage=lev, interval=4 if rule == "adaptive" else 1),
    )
    for rule in ("adaptive", "pullback", "breakout", "range")
    for lev in (1, 3)
}
VARIANTS.update(
    {
        f"baseline_{lev}x": (
            "adaptive",
            replace(BASE, protected=False, leverage=lev, interval=4),
        )
        for lev in (1, 3, 7)
    }
)


def drawdown(values, initial):
    x = np.r_[initial, values]
    return (x / np.maximum.accumulate(x) - 1).min()


def describe(path, orders, initial, monthly):
    daily = path.equity.resample("D").last()
    previous = daily.shift(fill_value=initial)
    delta = daily - previous - monthly * 12 / 365
    ret = (delta / previous.where(previous > 0)).fillna(0)
    n = len(daily)
    bill = n * monthly * 12 / 365
    net = daily.iloc[-1] - bill
    dd = drawdown(
        path.equity.to_numpy()
        - np.arange(1, len(path) + 1) * monthly * 12 / (365 * 24),
        initial,
    )
    if not np.isclose(
        initial + path.realized.sum() - path.execution.sum() - path.funding.sum(),
        daily.iloc[-1],
    ):
        raise ArithmeticError("Ledger mismatch")
    return {
        "days": n,
        "gross_end": initial + path.realized.sum(),
        "execution": path.execution.sum(),
        "funding": path.funding.sum(),
        "trading_end": daily.iloc[-1],
        "overhead": bill,
        "net_end": net,
        "trading_dd_pct": 100 * drawdown(path.equity.to_numpy(), initial),
        "drawdown_pct": 100 * dd,
        "target_days": int(
            (delta >= previous * 0.002).where(previous > 0, False).sum()
        ),
        "loss_days": int((delta < 0).sum()),
        "trades": int((orders.reason == "open").sum()),
        "liquidations": int((orders.reason == "liquidation").sum()),
        "t_stat": ret.mean() * np.sqrt(n) / ret.std() if ret.std() > 0 else 0,
    }


def bootstrap(returns, monthly, paths=10000, seed=42):
    """Circular seven-day block resampling of net trading returns."""
    rng = np.random.default_rng(seed)
    starts = rng.integers(len(returns), size=(paths, 53))
    indices = (starts[:, :, None] + np.arange(7)) % len(returns)
    sample = returns[indices.reshape(paths, -1)[:, :365]]
    equity = (
        100 * np.cumprod(1 + sample, axis=1) - np.arange(1, 366) * monthly * 12 / 365
    )
    peak = np.maximum(100, np.maximum.accumulate(equity, axis=1))
    dd = (1 - equity / peak).max(axis=1)
    end = equity[:, -1]
    return {
        "paths": paths,
        "seed": seed,
        "block_days": 7,
        "p05": np.quantile(end, 0.05),
        "median": np.median(end),
        "p95": np.quantile(end, 0.95),
        "loss_pct": 100 * np.mean(end < 100),
        "dd25_pct": 100 * np.mean(dd >= 0.25),
        "goal_pct": 100 * np.mean(end >= 100 * 1.002**365),
    }


def simulate(data, name, start, end, initial=100, stress=1):
    rule, cfg = VARIANTS[name]
    bars = data[rule].loc[start : end - pd.Timedelta(hours=1)]
    cfg = replace(cfg, initial=initial, fee=cfg.fee * stress, slip=cfg.slip * stress)
    return replay(bars, cfg)


def walk(data, start, end, monthly):
    # Training always ends before the first validation bar.
    capital = 100.0
    folds = []
    paths = []
    ledgers = []
    date = start + 365 * DAY
    while date < end:
        until = end if date == CONTROL else min(date + 90 * DAY, CONTROL)
        scores = {}
        for name, (rule, cfg) in VARIANTS.items():
            if not cfg.protected:
                continue
            path, orders = simulate(data, name, date - 365 * DAY, date)
            m = describe(path, orders, 100, monthly)
            scores[name] = m["net_end"] + m["drawdown_pct"]
        best = max(scores, key=scores.get)
        path, orders = simulate(data, best, date, until, capital)
        folds.append(
            dict(
                start=date.date(),
                end_exclusive=until.date(),
                winner=best,
                initial=capital,
                **scores,
                **describe(path, orders, capital, monthly),
            )
        )
        capital = path.equity.iloc[-1]
        paths.append(path.assign(winner=best))
        ledgers.append(orders.assign(winner=best))
        date = until
    return pd.concat(paths), pd.concat(ledgers, ignore_index=True), pd.DataFrame(folds)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/ethusdt"))
    parser.add_argument("--out", type=Path, default=Path("results/futures"))
    parser.add_argument(
        "--monthly", type=float, default=1.0, help="Total external monthly USD budget"
    )
    args = parser.parse_args()
    if not np.isfinite(args.monthly) or args.monthly < 0:
        parser.error("Expected nonnegative costs")
    output = args.out
    output.mkdir(parents=True, exist_ok=True)
    data = signals(load(args.data))
    start = data["adaptive"].index[0]
    end = data["adaptive"].index[-1] + pd.Timedelta(hours=1)
    rows = []
    for name in VARIANTS:
        for period, date in [("full", start), ("control", CONTROL)]:
            for stress in [1, 2]:
                path, orders = simulate(data, name, date, end, stress=stress)
                rows.append(
                    dict(
                        name=name,
                        period=period,
                        cost_multiple=stress,
                        **describe(path, orders, 100, args.monthly),
                    )
                )
    path, orders, folds = walk(data, start, end, args.monthly)
    rows.append(
        dict(
            name="walk",
            period="sequential",
            cost_multiple=1,
            **describe(path, orders, 100, args.monthly),
        )
    )
    daily = path.resample("D").agg(
        {"equity": "last", "execution": "sum", "funding": "sum", "winner": "last"}
    )
    daily["return"] = daily.equity.pct_change().fillna(daily.equity.iloc[0] / 100 - 1)
    daily["net"] = daily.equity - np.arange(1, len(daily) + 1) * args.monthly * 12 / 365
    baseline, _ = simulate(data, "baseline_1x", start, end)
    base_daily = baseline.equity.resample("D").last()
    base_returns = np.diff(np.r_[100, base_daily]) / np.r_[100, base_daily[:-1]]
    mc = [
        dict(name=label, monthly=budget, **bootstrap(series, budget))
        for label, series in [
            ("walk", daily["return"].to_numpy()),
            ("baseline_1x", base_returns),
        ]
        for budget in sorted({0, args.monthly})
    ]
    capital = 100.0
    stressed = []
    fills = []
    for fold in folds.itertuples():
        segment, ledger = simulate(
            data,
            fold.winner,
            pd.Timestamp(fold.start),
            pd.Timestamp(fold.end_exclusive),
            capital,
            stress=2,
        )
        stressed.append(segment)
        fills.append(ledger)
        capital = segment.equity.iloc[-1]
    rows.append(
        dict(
            name="walk",
            period="sequential",
            cost_multiple=2,
            **describe(pd.concat(stressed), pd.concat(fills), 100, args.monthly),
        )
    )
    for name, frame in {
        "comparison": pd.DataFrame(rows),
        "walk": folds,
        "orders": orders,
        "daily": daily.rename_axis("utc").reset_index(),
        "bootstrap": pd.DataFrame(mc),
    }.items():
        frame.to_csv(output / f"{name}.csv", index=False, float_format="%.9g")
    costs = []
    for label, per_day in [
        ("none", 0),
        ("weekly", 0.036 / 7),
        ("monthly_budget", args.monthly * 12 / 365),
        ("daily", 0.036),
        ("four_hourly", 0.216),
        ("hourly", 0.864),
    ]:
        costs.append(
            dict(schedule=label, **describe(path, orders, 100, per_day * 365 / 12))
        )
    pd.DataFrame(costs).to_csv(output / "costs.csv", index=False, float_format="%.9g")
    print(pd.DataFrame(rows).tail(2).to_string(index=False))


if __name__ == "__main__":
    main()
