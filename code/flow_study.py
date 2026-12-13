"""Bybit ETHUSDT open interest and cross-exchange taker flow diagnostics."""

import argparse
import io
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd
from expanded import CONTROL, END, FIRST, START, _cached, features, history

INDEX = pd.date_range(FIRST, END, freq="4h", inclusive="left")


def taker_volume(folder, period):
    # The compressed archives carry actual taker-buy and total ETH volumes.
    name = f"ETHUSDT-4h-{period}"
    interval = "monthly" if len(period) == 7 else "daily"
    path = folder / f"{name}.zip"
    if not path.exists():
        url = f"https://data.binance.vision/data/futures/um/{interval}/klines/ETHUSDT/4h/{name}.zip"
        for attempt in range(4):
            try:
                with urlopen(url, timeout=20) as response:
                    data = response.read()
                with ZipFile(io.BytesIO(data)) as archive:
                    archive.read(name + ".csv")
                path.write_bytes(data)
                break
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2**attempt)
    table = pd.read_csv(path, usecols=["open_time", "volume", "taker_buy_volume"])
    table.index = pd.to_datetime(table.pop("open_time"), unit="ms")
    return table


def oi(folder):
    cursor = END.value // 10**6
    observations = []
    while cursor > FIRST.value // 10**6:
        page = _cached(
            folder / f"ETHUSDT-oi-{cursor}.json",
            f"open-interest?category=linear&symbol=ETHUSDT&intervalTime=4h&limit=200&endTime={cursor - 1}",
        )
        stamps = [int(x["timestamp"]) for x in page]
        if not stamps or max(stamps) >= cursor:
            raise ValueError("Invalid open interest page")
        observations.extend((t, float(x["openInterest"])) for t, x in zip(stamps, page))
        cursor = min(stamps)
    index, values = zip(*observations)
    return pd.Series(values, index=pd.to_datetime(list(index), unit="ms")).reindex(
        INDEX
    )


def sources(folder):
    folder.mkdir(parents=True, exist_ok=True)
    periods = [str(m) for m in pd.period_range(FIRST, "2026-11", freq="M")]
    periods.extend(
        d.strftime("%Y-%m-%d")
        for d in pd.date_range("2026-12-01", END, inclusive="left")
    )
    with ThreadPoolExecutor(4) as pool:
        future = pool.submit(oi, folder)
        flow = pd.concat(pool.map(lambda p: taker_volume(folder, p), periods)).reindex(
            INDEX
        )
        flow["oi"] = future.result()
    if (
        not np.isfinite(flow).all().all()
        or (flow.oi <= 0).any()
        or (flow.volume <= 0).any()
        or (flow.taker_buy_volume < 0).any()
        or (flow.taker_buy_volume > flow.volume).any()
    ):
        raise ValueError("Invalid volume or open interest sample")
    return flow.rename(columns={"volume": "flow_volume"})


def conditions(frame):
    side = features({"ETHUSDT": frame})["direction"]["ETHUSDT"]
    # Previous 24h excluding the latest 4h, allowing publication latency.
    delta = (2 * frame.taker_buy_volume - frame.flow_volume).shift(2).rolling(6).sum()
    rising = frame.oi.shift(2).diff(6) > 0
    aligned = side * delta > 0
    return pd.DataFrame(
        {
            "side": side,
            "trend": True,
            "flow": aligned,
            "rising": rising,
            "both": aligned & rising,
        }
    )


def replay(frame, rule, stress=1, monthly=1):
    fee = 0.00075 * stress
    balance = 100.0
    q = entry = gross = execution = funding = 0.0
    trades = 0
    days = []
    for row in frame.itertuples():
        paid = q * row.o * row.fund
        balance -= paid
        funding += paid
        if q and row.side != np.sign(q):
            gain = q * (row.o - entry)
            cost = abs(q) * row.o * fee
            gross += gain
            execution += cost
            balance += gain - cost
            q = 0
        if not q and row.side and getattr(row, rule):
            size = np.floor(balance / (1 + fee) / row.o / row.step) * row.step
            if size >= row.min_qty and size * row.o >= row.minimum:
                q = row.side * size
                entry = row.o
                cost = size * entry * fee
                balance -= cost
                execution += cost
                trades += 1
        worst = row.l if q > 0 else row.h
        if q and balance + q * (worst - entry) <= abs(q) * worst * 0.005:
            raise ArithmeticError("Maintenance margin breached")
        if row.Index == frame.index[-1] and q:
            gain = q * (row.c - entry)
            cost = abs(q) * row.c * fee
            gross += gain
            execution += cost
            balance += gain - cost
            q = 0
        if row.Index.hour == 20:
            days.append(balance + q * (row.c - entry))
    if not np.isclose(100 + gross - execution - funding, days[-1]):
        raise ArithmeticError("Ledger mismatch")
    n = len(days)
    net = np.asarray(days) - np.arange(1, n + 1) * monthly * 12 / 365
    ret = (np.diff(np.r_[100, days]) - monthly * 12 / 365) / np.r_[100, days[:-1]]
    return {
        "days": n,
        "trades": trades,
        "gross_end": 100 + gross,
        "execution": execution,
        "funding": funding,
        "trading_end": days[-1],
        "overhead": n * monthly * 12 / 365,
        "net_end": net[-1],
        "economic_daily_pct": 100 * ((net[-1] / 100) ** (1 / n) - 1)
        if net[-1] > 0
        else None,
        "target_days": int((ret >= 0.002).sum()),
        "target_pct": 100 * (ret >= 0.002).mean(),
        "drawdown_pct": 100
        * (net / np.maximum.accumulate(np.r_[100, net])[1:] - 1).min(),
        "t_stat": ret.mean() * np.sqrt(n) / ret.std() if ret.std() > 1e-10 else 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results/flow"))
    parser.add_argument("--monthly", type=float, default=1.0)
    args = parser.parse_args()
    if not np.isfinite(args.monthly) or args.monthly < 0:
        parser.error("Expected nonnegative monthly charge")
    frame = history(Path("data/expanded"), "ETHUSDT").join(sources(Path("data/flow")))
    sample = frame.join(conditions(frame))
    rows = []
    for period, start in [("full", START), ("control", CONTROL)]:
        for rule in ("trend", "flow", "rising", "both"):
            for stress in [1, 2]:
                rows.append(
                    dict(
                        rule=rule,
                        period=period,
                        cost_multiple=stress,
                        **replay(sample.loc[start:], rule, stress, args.monthly),
                    )
                )
    args.out.mkdir(exist_ok=True, parents=True)
    table = pd.DataFrame(rows)
    table.to_csv(args.out / "flow.csv", index=False, float_format="%.9g")
    print(table[table.cost_multiple == 1].to_string(index=False))


if __name__ == "__main__":
    main()
