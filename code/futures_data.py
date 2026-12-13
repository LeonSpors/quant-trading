"""Fetch and validate the fixed ETHUSDT linear contract sample."""

import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

START = pd.Timestamp("2023-01-01")
END = pd.Timestamp("2026-12-12")


def download(folder, funding):
    rows = {}
    cursor = END.value // 10**6
    while cursor > START.value // 10**6:
        endpoint = (
            "funding/history?limit=200&endTime"
            if funding
            else "kline?interval=60&limit=1000&end"
        )
        url = f"https://api.bybit.com/v5/market/{endpoint}={cursor - 1}&category=linear&symbol=ETHUSDT"
        with urlopen(url, timeout=30) as response:
            payload = json.load(response)
        if payload["retCode"]:
            raise ValueError(payload["retMsg"])
        page = payload["result"]["list"]
        if funding:
            batch = {int(x["fundingRateTimestamp"]): x["fundingRate"] for x in page}
        else:
            batch = {int(x[0]): x[1:6] for x in page}
        if not batch or max(batch) >= cursor or len(batch) != len(page):
            raise ValueError("Invalid history page")
        rows.update(batch)
        cursor = min(batch)
    (folder / ("fund.json" if funding else "hour.json")).write_text(json.dumps(rows))


def load(folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    for name in ("hour", "fund"):
        if not (folder / f"{name}.json").exists():
            download(folder, name == "fund")

    def read(name):
        raw = json.loads((folder / f"{name}.json").read_text())
        return {pd.Timestamp(int(t), unit="ms"): v for t, v in raw.items()}

    bars = pd.DataFrame.from_dict(
        read("hour"), orient="index", columns=["o", "h", "l", "c", "volume"]
    ).astype(float)
    rates = pd.Series(read("fund"), dtype=float).sort_index()
    index = pd.date_range(START, END, freq="h", inclusive="left")
    bars = bars.reindex(index)
    rates = rates[(rates.index >= START) & (rates.index < END)]
    if not rates.index.equals(index[::8]) or not np.isfinite(rates).all():
        raise ValueError("Check ETHUSDT funding schedule or missing rates")
    if (
        not np.isfinite(bars).all().all()
        or (bars.l <= 0).any()
        or (bars.l > bars[["o", "c"]].min(axis=1)).any()
        or (bars.h < bars[["o", "c"]].max(axis=1)).any()
    ):
        raise ValueError("Invalid or missing candle")
    bars["funding"] = rates.reindex(index, fill_value=0)
    return bars.drop(columns="volume")


def signals(bars):
    """Align the completed four-hour regime and hourly entries to next open."""
    p = bars.c
    four = p.resample("4h", label="right").last()
    slow = four.rolling(120).mean()
    fast = four.rolling(30).mean()
    regime = (fast > 1.02 * slow).astype(int) - (fast < 0.98 * slow).astype(int)
    z = (four - fast) / four.rolling(30).std()
    adaptive = pd.Series(np.nan, index=four.index)
    adaptive.loc[z >= 0] = 0
    adaptive.loc[z < -1.5] = 1
    adaptive.loc[regime > 0] = (four > slow).astype(int)
    adaptive.loc[regime < 0] = -(four < slow).astype(int)
    adaptive.loc[(regime == 0) & (regime.shift() == -1) & (z >= -1.5)] = 0
    state = regime.reindex(p.index, method="ffill").fillna(0)
    hourly_z = (p - p.rolling(24).mean()) / p.rolling(24).std()
    pullback = pd.Series(np.nan, index=p.index)
    pullback.loc[hourly_z.abs() < 0.2] = 0
    pullback.loc[hourly_z < -1] = 1
    pullback.loc[hourly_z > 1] = -1
    pullback = pullback.ffill().shift().fillna(0)
    breakout = pd.Series(np.nan, index=p.index)
    breakout.loc[p > bars.h.rolling(24).max().shift()] = 1
    breakout.loc[p < bars.l.rolling(24).min().shift()] = -1
    breakout = breakout.ffill().shift().fillna(0)
    tr = pd.concat(
        [bars.h - bars.l, (bars.h - p.shift()).abs(), (bars.l - p.shift()).abs()],
        axis=1,
    ).max(axis=1)
    distance = (2 * tr.rolling(24).mean()).shift()
    strategies = {
        "adaptive": adaptive.ffill().reindex(p.index, method="ffill").fillna(0),
        "pullback": pullback.where(pullback == state, 0),
        "breakout": breakout.where(breakout == state, 0),
        "range": pullback.where(state == 0, 0),
    }
    return {
        name: bars.assign(side=side.astype(int), distance=distance).loc["2023-02-01":]
        for name, side in strategies.items()
    }
