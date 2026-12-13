"""Paper-only ETH and cross-asset strategy comparisons on completed bars."""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT")
FIRST = pd.Timestamp("2023-01-01")
START = pd.Timestamp("2023-02-01")
CONTROL = pd.Timestamp("2025-10-14")
END = pd.Timestamp("2026-12-12")
BPD = 96
URL = "https://api.bybit.com/v5/market/"


def request(url):
    for attempt in range(4):
        try:
            with urlopen(URL + url, timeout=20) as response:
                payload = json.load(response)
            if payload["retCode"]:
                raise ValueError(payload["retMsg"])
            return payload["result"]["list"]
        except (ValueError, OSError):
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def fetch(folder, symbol):
    folder.mkdir(exist_ok=True, parents=True)
    for is_funding in (False, True):
        name = "fund" if is_funding else "candles"
        endpoint = (
            "funding/history?limit=200&endTime"
            if is_funding
            else "kline?interval=15&limit=1000&end"
        )
        cursor = END.value // 10**6
        while cursor > FIRST.value // 10**6:
            path = folder / f"{symbol}-{name}-{cursor}.json"
            if path.exists():
                page = json.loads(path.read_text())
            else:
                page = request(
                    f"{endpoint}={cursor - 1}&category=linear&symbol={symbol}"
                )
                if not page:
                    raise ValueError(f"No {name} for {symbol} at {cursor}")
            stamps = [
                int(x["fundingRateTimestamp"] if is_funding else x[0]) for x in page
            ]
            if max(stamps) >= cursor or len(set(stamps)) != len(stamps):
                raise ValueError("Invalid history page")
            if not path.exists():
                path.write_text(json.dumps(page))
            cursor = min(stamps)


def history(folder, symbol):
    def collect(name):
        for path in folder.glob(f"{symbol}-{name}-*.json"):
            yield from json.loads(path.read_text())

    price = pd.DataFrame(
        [x[:5] for x in collect("candles")], columns=["t", "o", "h", "l", "c"]
    )
    price.index = pd.to_datetime(price.pop("t").astype("int64"), unit="ms")
    idx = pd.date_range(FIRST, END, freq="15min", inclusive="left")
    price = price.astype(float).reindex(idx)
    fund = pd.Series(
        {
            pd.Timestamp(int(x["fundingRateTimestamp"]), unit="ms"): float(
                x["fundingRate"]
            )
            for x in collect("fund")
        }
    ).sort_index()
    fund = fund.loc[FIRST : idx[-1]]
    if not fund.index.equals(idx[::32]) or not np.isfinite(fund).all():
        raise ValueError(f"{symbol} missing or unexpected funding")
    price["fund"] = fund.reindex(idx, fill_value=0)
    if (
        not np.isfinite(price).all().all()
        or (price.l <= 0).any()
        or (price.l > price[["c", "o"]].min(axis=1)).any()
        or (price.h < price[["c", "o"]].max(axis=1)).any()
    ):
        raise ValueError(f"{symbol} invalid candle or missing history")
    return price


STEPS = (0.001, 0.01, 0.1, 0.1)
NAMES = ("eth", "trail", "volatility", "rotation", "pullback", "breakout")


def signals(close):
    # Right endpoint labels mean that bar data are first available at the next open.
    p = close.shift()
    four = close.resample("4h", label="right", closed="left").last()
    trend = four.rolling(30).mean() / four.rolling(120).mean() - 1
    direction = ((trend > 0.02).astype(int) - (trend < -0.02).astype(int)).reindex(
        p.index, method="ffill"
    )
    momentum = four.pct_change(6 * 7).reindex(p.index, method="ffill")
    vol = p.pct_change(fill_method=None).rolling(7 * BPD).std() * np.sqrt(BPD)
    w = (0.03 / vol.clip(lower=0.01)).clip(upper=3)
    trail = (1.5 * vol).clip(0.015, 0.10)
    norm = (p - p.rolling(16).mean()) / p.rolling(16).std()
    rank = (momentum.abs() / vol.clip(lower=0.01)).where(momentum * direction > 0, 0)
    winner = rank.to_numpy().argmax(axis=1)
    rotate = np.where(
        rank.max(axis=1) > 0,
        (winner + 1) * direction.to_numpy()[np.arange(len(p)), winner],
        0,
    )
    d = direction.iloc[:, 1].fillna(0).to_numpy() * 2
    fade = direction * norm < -1.5
    limit = p.shift().rolling(BPD)
    cross = ((p > limit.max()) & (direction > 0)) | (
        (p < limit.min()) & (direction < 0)
    )

    def pick(mask):
        score = rank.where(mask, 0).to_numpy()
        best = score.argmax(axis=1)
        return np.where(
            score.max(axis=1) > 0,
            (best + 1) * direction.to_numpy()[np.arange(len(p)), best],
            0,
        )

    return (
        np.nan_to_num(np.stack([d, d, d, rotate, pick(fade), pick(cross)])).astype(int),
        w.to_numpy(),
        trail.to_numpy(),
        direction.fillna(0).to_numpy(),
    )


def replay(market, indicators, choice, start, end, capital=100.0, stress=1):
    """Fixed notional at each entry. Signed quantity in base asset units."""
    entries, weights, trails, regime = indicators
    q = entry = stop = 0.0
    opened = 0
    asset = 1
    fee = 0.00075 * stress
    balance = capital
    gross = costs = funding = count = 0
    rows = []
    for i in range(start, end):
        signal = 0 if choice < 0 else entries[4 if choice == 6 else choice, i]
        if q:
            o, h, l, c, rate = market[i, asset]
            paid = q * o * rate
            balance -= paid
            funding += paid
            if balance + q * (o - entry) <= 0.005 * abs(q) * o:
                raise ArithmeticError("Gap breached maintenance margin")
            opposite = (
                regime[i, asset] * q <= 0
                if choice >= 4
                else signal != np.sign(q) * (asset + 1)
            )
            if choice == 3 and i % BPD:
                opposite = regime[i, asset] * q <= 0
            gap = choice > 0 and (o - stop) * q <= 0
            timed = choice == 6 and i - opened >= 16
            if gap or opposite or timed:
                pnl = q * (o - entry)
                charge = abs(q) * o * fee
                gross += pnl
                costs += charge
                balance += pnl - charge
                q = 0
                if gap or timed:
                    signal = 0
        eligible = choice >= 4 or (i % (BPD if choice == 3 else 16) == 0)
        if not q and signal and eligible and balance > 0:
            asset = abs(signal) - 1
            o, h, l, c, rate = market[i, asset]
            distance = trails[i, asset]
            leverage = 1 if choice < 2 else weights[i, asset]
            size = (
                np.floor(balance * leverage / (1 + fee * leverage) / o / STEPS[asset])
                * STEPS[asset]
            )
            if size * o >= 5:
                q = np.sign(signal) * size
                entry = o
                stop = o * (1 - np.sign(q) * distance)
                charge = size * o * fee
                costs += charge
                balance -= charge
                opened = i
                count += 1
        if q:
            triggered = choice > 0 and (l <= stop if q > 0 else h >= stop)
            worst = stop if triggered else (l if q > 0 else h)
            if balance + q * (worst - entry) <= 0.005 * abs(q) * worst:
                raise ArithmeticError("Intrabar maintenance margin breached")
            if triggered or i == end - 1:
                price = stop if triggered else c
                pnl = q * (price - entry)
                charge = abs(q) * price * fee
                gross += pnl
                costs += charge
                balance += pnl - charge
                q = 0
            elif choice > 0:
                # A stop raised on this bar applies only to the next bar.
                stop = (
                    max(stop, h * (1 - distance))
                    if q > 0
                    else min(stop, l * (1 + distance))
                )
        if (i + 1) % BPD == 0:
            equity = balance + (q * (c - entry) if q else 0)
            rows.append((equity, gross, costs, funding, count))
    return np.array(rows)


def metrics(path, monthly):
    e = path[:, 0]
    n = len(e)
    overhead = np.arange(1, n + 1) * monthly * 12 / 365
    net = e - overhead
    ret = (np.diff(np.r_[100, e]) - monthly * 12 / 365) / np.r_[100, e[:-1]]
    peak = np.maximum.accumulate(np.r_[100, net])[1:]
    if not np.isclose(100 + path[-1, 1] - path[-1, 2] - path[-1, 3], e[-1]):
        raise ArithmeticError("Ledger mismatch")
    return {
        "days": n,
        "gross_end": 100 + path[-1, 1],
        "execution": path[-1, 2],
        "funding": path[-1, 3],
        "trading_end": e[-1],
        "overhead": overhead[-1],
        "net_end": net[-1],
        "trading_daily_pct": 100 * ((e[-1] / 100) ** (1 / n) - 1),
        "economic_daily_pct": 100 * ((net[-1] / 100) ** (1 / n) - 1)
        if net[-1] > 0
        else np.nan,
        "drawdown_pct": 100 * np.min(net / peak - 1),
        "target_days": int((ret >= 0.002).sum()),
        "target_pct": 100 * np.mean(ret >= 0.002),
        "loss_days": int((ret < 0).sum()),
        "trades": int(path[-1, 4]),
        "trades_per_day": path[-1, 4] / n,
        "t_stat": ret.mean() * np.sqrt(n) / ret.std() if ret.std() > 1e-10 else 0,
    }


def choose(scores):
    viable = [
        i
        for i, m in enumerate(scores)
        if m["net_end"] > 100 and m["drawdown_pct"] >= -25
    ]
    return max(
        viable,
        key=lambda i: scores[i]["net_end"] + scores[i]["drawdown_pct"],
        default=-1,
    )


def rolling(market, indicators, monthly):
    date = START + pd.Timedelta(days=180)
    folds = []
    paths = {1: [], 2: []}
    while date < END:
        until = END if date == CONTROL else min(date + pd.Timedelta(days=90), CONTROL)
        i = (date - FIRST).days * BPD
        j = (until - FIRST).days * BPD
        training = [
            metrics(replay(market, indicators, k, i - 180 * BPD, i), monthly)
            for k in range(len(NAMES))
        ]
        chosen = choose(training)
        for stress, parts in paths.items():
            previous = parts[-1][-1] if parts else np.array([100, 0, 0, 0, 0])
            sample = replay(market, indicators, chosen, i, j, previous[0], stress)
            sample[:, 1:] += previous[1:]
            parts.append(sample)
        folds.append(
            dict(
                start=date.date(),
                end_exclusive=until.date(),
                picked=NAMES[chosen] if chosen >= 0 else "cash",
                trading_end=paths[1][-1][-1, 0],
                **{k: m["net_end"] for k, m in zip(NAMES, training)},
            )
        )
        date = until
    return {s: np.vstack(parts) for s, parts in paths.items()}, pd.DataFrame(folds)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/phase2study"))
    parser.add_argument("--out", type=Path, default=Path("results/phase2study"))
    parser.add_argument("--monthly", type=float, default=1.0)
    args = parser.parse_args()
    if args.monthly < 0 or not np.isfinite(args.monthly):
        parser.error("Monthly budget must be nonnegative")
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda s: fetch(args.data, s), SYMBOLS))
    frames = {s: history(args.data, s) for s in SYMBOLS}
    market = np.stack([x.to_numpy() for x in frames.values()], axis=1)
    indicators = signals(pd.DataFrame({s: x.c for s, x in frames.items()}))
    rows = []
    for k, name in enumerate((*NAMES, "pullback_4h_limit", "cash")):
        k = k if name != "cash" else -1
        for period, date in [("full", START), ("control", CONTROL)]:
            for stress in (1, 2):
                result = replay(
                    market,
                    indicators,
                    k,
                    (date - FIRST).days * BPD,
                    len(market),
                    stress=stress,
                )
                rows.append(
                    dict(
                        rule=name,
                        period=period,
                        cost_multiple=stress,
                        **metrics(result, args.monthly),
                    )
                )
    # Post-comparison sensitivity only. Excluded from the rolling selection.
    entries, weights, trails, regimes = indicators
    exposure = []
    for factor in (0.5, 1, 2, 3):
        adjusted = (entries, np.minimum(weights * factor, 3), trails, regimes)
        for period, date in [("full", START), ("control", CONTROL)]:
            for stress in (1, 2):
                result = replay(
                    market,
                    adjusted,
                    3,
                    (date - FIRST).days * BPD,
                    len(market),
                    stress=stress,
                )
                exposure.append(
                    dict(
                        multiplier=factor,
                        period=period,
                        cost_multiple=stress,
                        **metrics(result, args.monthly),
                    )
                )
    paths, folds = rolling(market, indicators, args.monthly)
    for stress, path in paths.items():
        rows.append(
            dict(
                rule="walk",
                period="sequential",
                cost_multiple=stress,
                **metrics(path, args.monthly),
            )
        )
    table = pd.DataFrame(rows)
    print(table[table.cost_multiple == 1].to_string(index=False))
    args.out.mkdir(exist_ok=True, parents=True)
    daily = pd.DataFrame(
        paths[1], columns=["trading", "gross_pnl", "execution", "funding", "trades"]
    )
    daily["net"] = (
        daily.trading - np.arange(1, len(daily) + 1) * args.monthly * 12 / 365
    )
    daily.insert(
        0,
        "utc",
        pd.date_range(end=END - pd.Timedelta(days=1), periods=len(daily), freq="D"),
    )
    for name, frame in [
        ("strategies", table),
        ("windows", folds),
        ("daily", daily),
        ("exposure", pd.DataFrame(exposure)),
    ]:
        frame.to_csv(args.out / f"{name}.csv", index=False, float_format="%.9g")


if __name__ == "__main__":
    main()
