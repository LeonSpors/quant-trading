"""Execution, ranking and independent strategy allocation on linear contracts."""

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd
from expanded import CONTROL, END, START, features, load, rotation
from local_filter import filter_targets
from passive_data import intraday, prepare

TAKER = 0.00075
MAKER = 0.00020
BARS = 96


def build(frames, folder):
    """Match the earlier daily rotation using lagged 15-minute volatility."""
    f = features(frames)
    prices = []
    risks = []
    for symbol, bars in frames.items():
        intr = intraday(folder, symbol)
        if not (
            np.allclose(intr.o.iloc[::16], bars.o)
            and np.allclose(intr.c.iloc[15::16], bars.c)
        ):
            raise ValueError(f"{symbol} inconsistent candles")
        vol = intr.c.shift().pct_change(fill_method=None).rolling(
            7 * BARS
        ).std() * np.sqrt(BARS)
        prices.append(intr.to_numpy())
        risks.append(vol)
    risk = pd.concat(risks, axis=1)
    risk.columns = list(frames)
    f["vol"] = risk.iloc[::16]
    f["rank"] = (f["momentum"].abs() / f["vol"].clip(lower=0.01)).where(
        f["direction"] * f["momentum"] > 0, 0.0
    )

    # Each non-rotation sleeve chooses at most one position at midnight.
    def choose(score):
        score = score.iloc[::6].fillna(0).to_numpy()
        best = np.abs(score).argmax(axis=1)
        return (np.sign(score[np.arange(len(best)), best]) * (best + 1)).astype(int)

    four = rotation(f, 4)
    broad = rotation(f, len(frames))
    fade = -f["momentum"] / f["vol"].clip(lower=0.01)
    carry = -f["prior_funding"]
    targets = {
        "rotation4": four.iloc[::6].to_numpy(),
        "rotation16": broad.iloc[::6].to_numpy(),
        "filtered": filter_targets(frames, broad).iloc[::6].to_numpy(),
        "reversion": choose(fade.where((f["direction"] == 0) & (fade.abs() >= 2))),
        "carry": choose(carry.where(carry.abs() >= 0.0005)),
    }
    spec = np.array(
        [
            b.iloc[0][["step", "tick", "minimum", "min_qty"]].to_numpy()
            for b in frames.values()
        ]
    )
    market = {
        "prices": np.stack(prices, axis=1),
        "risk": risk.to_numpy(),
        "funding": np.stack([b.fund.to_numpy() for b in frames.values()], axis=1),
        "trend": f["direction"].to_numpy(),
        "spec": spec,
    }
    return market, targets


def limit_price(opening, side, tick):
    raw = opening * (1 - side * 0.0002) / tick
    return (math.floor(raw) if side > 0 else math.ceil(raw)) * tick


def passive_fraction(price, side, tick, high, low, queue):
    """A touch alone is never sufficient. Queue thresholds are scenarios."""
    depth = price - low if side > 0 else high - price
    if depth < max(tick, price * queue * 0.0001) - 1e-10:
        return 0.0
    return 0.5 if depth < max(2 * tick, price * (queue + 5) * 0.0001) else 1.0


def simulate(
    market, picks, start, mode="maker", strategy="rotation", capital=100.0, stress=1
):
    prices, risk, funding, trend, spec = (
        market[k] for k in ("prices", "risk", "funding", "trend", "spec")
    )
    balance = capital
    gross = fees = paid = orders = attempts = partial = missed = blocked = 0
    q = entry = stop = 0.0
    asset = 0
    rows = []
    for day in range(start, len(picks)):
        pick = picks[day]
        for i in range(day * BARS, (day + 1) * BARS):
            midnight = i % BARS == 0
            can_enter = midnight and pick != 0
            if q:
                o, h, l, c, v = prices[i, asset]
                if i % 16 == 0:
                    payment = q * o * funding[i // 16, asset]
                    balance -= payment
                    paid += payment
                gap = (o - stop) * q <= 0
                leave = (midnight and pick != (asset + 1) * np.sign(q)) or (
                    strategy == "rotation"
                    and i % 16 == 0
                    and trend[i // 16, asset] * q <= 0
                )
                if balance + q * (o - entry) <= 0.005 * abs(q) * o:
                    raise ArithmeticError("Gap liquidation requires a separate study")
                if gap or leave:
                    charge = abs(q) * o * TAKER * stress
                    pnl = q * (o - entry)
                    gross += pnl
                    balance += pnl - charge
                    fees += charge
                    q = 0.0
                    if gap:
                        can_enter = False
            passive_entry = False
            if can_enter and not q:
                asset = abs(int(pick)) - 1
                side = 1 if pick > 0 else -1
                o, h, l, c, v = prices[i, asset]
                step, tick, minimum, min_qty = spec[asset]
                lev = 0.03 / max(0.01, risk[i, asset])
                maker = mode != "taker"
                limit = limit_price(o, side, tick) if maker else o
                fee = (MAKER if maker else TAKER) * stress
                size = math.floor(balance * lev / (1 + fee * lev) / limit / step) * step
                if size < min_qty or size * limit < minimum:
                    blocked += 1
                else:
                    attempts += 1
                    if maker:
                        fill = passive_fraction(
                            limit, side, tick, h, l, 5 if mode == "queue" else 0
                        )
                        # Bound filled quantity by 0.1% of traded base volume.
                        size_filled = (
                            math.floor(min(size * fill, v * 0.001) / step + 1e-9) * step
                        )
                    else:
                        size_filled = size
                    if size_filled < min_qty:
                        missed += 1
                    else:
                        partial += int(size_filled < size - 1e-10)
                        passive_entry = maker
                        q = side * size_filled
                        entry = limit
                        charge = abs(q) * entry * fee
                        fees += charge
                        balance -= charge
                        orders += 1
                        distance = min(0.10, max(0.015, 1.5 * risk[i, asset]))
                        stop = entry * (1 - side * distance)
            if q:
                hit = l <= stop if q > 0 else h >= stop
                worst = stop if hit else (l if q > 0 else h)
                if balance + q * (worst - entry) <= 0.005 * abs(q) * worst:
                    raise ArithmeticError(
                        "Intrabar liquidation requires a separate study"
                    )
                if hit or i == len(prices) - 1:
                    px = stop if hit else c
                    pnl = q * (px - entry)
                    charge = abs(q) * px * TAKER * stress
                    gross += pnl
                    balance += pnl - charge
                    fees += charge
                    q = 0.0
                elif not passive_entry:
                    stop = (
                        max(stop, h * (1 - distance))
                        if q > 0
                        else min(stop, l * (1 + distance))
                    )
        rows.append(
            (
                balance + (q * (c - entry) if q else 0.0),
                gross,
                fees,
                paid,
                orders,
                attempts,
                missed,
                partial,
                blocked,
            )
        )
    return np.array(rows)


def summary(path, monthly):
    days = len(path)
    end, gross, fees, fund, trades, attempts, miss, partial, blocked = path[-1]
    if (
        not math.isclose(100 + gross - fees - fund, end, abs_tol=1e-6)
        or attempts != trades + miss
    ):
        raise ArithmeticError("Ledger mismatch")
    bill = np.arange(1, days + 1) * monthly * 12 / 365
    trading = path[:, 0]
    net = trading - bill
    ret = (np.diff(np.r_[100, trading]) - monthly * 12 / 365) / np.r_[100, trading[:-1]]
    peak = np.maximum.accumulate(np.r_[100, net])[1:]
    return {
        "days": days,
        "gross_end": 100 + gross,
        "execution": fees,
        "funding": fund,
        "trading_end": end,
        "overhead": bill[-1],
        "net_end": net[-1],
        "daily_pct": 100 * ((net[-1] / 100) ** (1 / days) - 1)
        if net[-1] > 0
        else np.nan,
        "target_days": (ret >= 0.002).sum(),
        "target_pct": 100 * (ret >= 0.002).mean(),
        "loss_days": (ret < 0).sum(),
        "drawdown_pct": 100 * (net / peak - 1).min(),
        "trades": trades,
        "attempts": attempts,
        "missed": miss,
        "partial": partial,
        "blocked": blocked,
        "t_stat": ret.mean() * np.sqrt(days) / ret.std() if ret.std() > 1e-10 else 0,
    }


def trials(market, targets, monthly):
    results = []
    daily = {}
    for period, date in [("full", START), ("control", CONTROL)]:
        start = (date - market["first"]).days
        for stress in [1, 2]:
            for mode in ["taker", "maker", "queue"]:
                paths = {}
                for name, picks in targets.items():
                    kind = name if name in ("reversion", "carry") else "rotation"
                    if kind == "rotation":
                        paths[name] = simulate(
                            market, picks, start, mode, kind, stress=stress
                        )
                    if name in ("rotation16", "carry", "reversion"):
                        sleeve = simulate(
                            market,
                            picks,
                            start,
                            mode,
                            kind,
                            capital=100 / 3,
                            stress=stress,
                        )
                        paths["combined"] = paths.get("combined", 0) + sleeve
                for name, path in paths.items():
                    results.append(
                        dict(
                            strategy=name,
                            mode=mode,
                            period=period,
                            cost_multiple=stress,
                            **summary(path, monthly),
                        )
                    )
                    if period == "full" and stress == 1:
                        daily[f"{name}_{mode}"] = (
                            path[:, 0]
                            - np.arange(1, len(path) + 1) * monthly * 12 / 365
                        )
        for name in ("rotation4", "rotation16"):
            path = simulate(market, targets[name], start, "taker", stress=0)
            results.append(
                dict(
                    strategy=name,
                    mode="frictionless",
                    period=period,
                    cost_multiple=0,
                    **summary(path, monthly),
                )
            )
    return pd.DataFrame(results), pd.DataFrame(
        daily, index=pd.date_range(START, END, freq="D", inclusive="left")
    )


def rolling_year(daily, monthly):
    """Overlapping 365-day changes on the continuous trading path."""
    bill = np.arange(1, len(daily) + 1) * monthly * 12 / 365
    trading = daily.to_numpy() + bill[:, None]
    previous = np.vstack([np.full(len(daily.columns), 100.0), trading[:-365]])
    factor = (trading[364:] - monthly * 12) / previous
    daily_rates = 100 * (np.maximum(factor, 0) ** (1 / 365) - 1)
    return pd.DataFrame(
        {
            "strategy": daily.columns,
            "windows": len(previous),
            "target_windows": (factor >= 1.002**365).sum(axis=0),
            "positive_windows": (factor > 1).sum(axis=0),
            "median_daily_pct": np.median(daily_rates, axis=0),
            "best_daily_pct": daily_rates.max(axis=0),
        }
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results/execution"))
    parser.add_argument("--monthly", type=float, default=1.0)
    args = parser.parse_args()
    if not math.isfinite(args.monthly) or args.monthly < 0:
        parser.error("Expected nonnegative monthly overhead")
    frames = load()
    market, targets = build(frames, prepare())
    market["first"] = next(iter(frames.values())).index[0]
    table, daily = trials(market, targets, args.monthly)
    args.out.mkdir(exist_ok=True, parents=True)
    rolling_year(daily, args.monthly).to_csv(
        args.out / "year_windows.csv", index=False, float_format="%.9g"
    )
    table.to_csv(args.out / "execution.csv", index=False, float_format="%.9g")
    daily.to_csv(args.out / "daily_net.csv", index_label="utc", float_format="%.9g")
    print(
        table[(table.cost_multiple == 1) & (table.period == "full")]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
