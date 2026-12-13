"""Bybit linear four-hour data and causal rotation features.

The fixed list of surviving contracts was selected retrospectively. Current
contract filters are back-applied and do not capture historical rule changes.
"""

import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

SYMBOLS = tuple(
    base + "USDT"
    for base in [
        "BTC",
        "ETH",
        "SOL",
        "XRP",
        "BNB",
        "DOGE",
        "ADA",
        "LINK",
        "LTC",
        "AVAX",
        "BCH",
        "DOT",
        "UNI",
        "AAVE",
        "NEAR",
        "ATOM",
    ]
)
FIRST = pd.Timestamp("2023-01-01")
START = pd.Timestamp("2023-02-01")
CONTROL = pd.Timestamp("2025-10-14")
END = pd.Timestamp("2026-12-12")
_CACHE = Path("data/expanded")
_LOCK = threading.Lock()
_request_time = 0.0


def _request(endpoint):
    global _request_time
    for attempt in range(5):
        with _LOCK:
            time.sleep(max(0, _request_time + 0.105 - time.monotonic()))
            _request_time = time.monotonic()
        try:
            with urlopen(
                "https://api.bybit.com/v5/market/" + endpoint, timeout=25
            ) as response:
                payload = json.load(response)
            if payload["retCode"]:
                raise ValueError(payload["retMsg"])
            return payload["result"]["list"]
        except (ValueError, OSError):
            if attempt == 4:
                raise
            time.sleep(2**attempt)


def _cached(path, endpoint):
    if not path.exists():
        rows = _request(endpoint)
        if not rows:
            raise ValueError(f"No data for {endpoint}")
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(rows))
        tmp.replace(path)
        return rows
    return json.loads(path.read_text())


def _pages(folder, symbol, funding):
    cursor = END.value // 10**6
    name = "fund" if funding else "price"
    endpoint = (
        "funding/history?limit=200&endTime"
        if funding
        else "kline?interval=240&limit=1000&end"
    )
    while cursor > FIRST.value // 10**6:
        rows = _cached(
            folder / f"{symbol}-{name}-{cursor}.json",
            f"{endpoint}={cursor - 1}&category=linear&symbol={symbol}",
        )
        stamps = [int(r["fundingRateTimestamp"] if funding else r[0]) for r in rows]
        if max(stamps) >= cursor or len(stamps) != len(set(stamps)):
            raise ValueError(f"{symbol} invalid {name} page")
        yield from rows
        cursor = min(stamps)


def fetch(folder, symbol):
    folder.mkdir(parents=True, exist_ok=True)
    spec = _cached(
        folder / f"{symbol}-spec.json",
        f"instruments-info?category=linear&symbol={symbol}",
    )[0]
    candles = list(_pages(folder, symbol, False))
    rates = list(_pages(folder, symbol, True))
    return spec, candles, rates


def history(folder, symbol):
    """Validate hourly multiples in UTC. Funding is due at each indicated bar open."""
    spec, candles, rates = fetch(folder, symbol)
    if spec["symbol"] != symbol or spec["contractType"] != "LinearPerpetual":
        raise ValueError(f"{symbol} invalid contract")
    idx = pd.date_range(FIRST, END, freq="4h", inclusive="left")
    frame = pd.DataFrame(
        candles, columns=["t", "o", "h", "l", "c", "volume", "turnover"]
    )
    frame.index = pd.to_datetime(frame.pop("t").astype("int64"), unit="ms")
    frame = frame.loc[frame.index >= FIRST].astype(float).sort_index()
    if (
        not frame.index.equals(idx)
        or not np.isfinite(frame).all().all()
        or (frame.l <= 0).any()
        or (frame[["volume", "turnover"]] < 0).any().any()
        or (frame.l > frame[["o", "c"]].min(axis=1)).any()
        or (frame.h < frame[["o", "c"]].max(axis=1)).any()
    ):
        raise ValueError(f"{symbol} invalid candle or missing history")
    fund = pd.Series(
        [float(r["fundingRate"]) for r in rates],
        index=pd.to_datetime(
            [int(r["fundingRateTimestamp"]) for r in rates], unit="ms"
        ),
    ).sort_index()
    fund = fund.loc[FIRST:]
    if (
        any(r["symbol"] != symbol for r in rates)
        or not np.isfinite(fund).all()
        or not fund.index.equals(idx[::2])
    ):
        raise ValueError(f"{symbol} check funding coverage, expected 8h schedule")
    frame["fund"] = fund.reindex(idx, fill_value=0)
    lot = spec["lotSizeFilter"]
    for field, val in {
        "step": lot["qtyStep"],
        "tick": spec["priceFilter"]["tickSize"],
        "minimum": lot["minNotionalValue"],
        "min_qty": lot["minOrderQty"],
    }.items():
        if not 0 < float(val) < np.inf:
            raise ValueError(f"Invalid {symbol} {field}")
        frame[field] = float(val)
    return frame


def load(folder=_CACHE):
    """Cache public pages on first run. Return ordered contract frames."""
    with ThreadPoolExecutor(max_workers=6) as pool:
        return dict(
            zip(
                SYMBOLS,
                pool.map(lambda symbol: history(Path(folder), symbol), SYMBOLS),
                strict=True,
            )
        )


def features(frames):
    """Strategy inputs at t use only earlier completed four-hour bars."""

    def prior(column):
        return pd.DataFrame(
            {symbol: frame[column] for symbol, frame in frames.items()}
        ).shift()

    p = prior("c")
    momentum = p.pct_change(42, fill_method=None)
    trend = p.rolling(30).mean() / p.rolling(120).mean() - 1
    direction = (trend > 0.02).astype(int) - (trend < -0.02).astype(int)
    vol = p.pct_change(fill_method=None).rolling(42).std() * np.sqrt(6)
    weight = (0.03 / vol.clip(lower=0.01)).clip(upper=3)
    trail = (1.5 * vol).clip(0.015, 0.10)
    rank = (momentum.abs() / vol.clip(lower=0.01)).where(momentum * direction > 0, 0.0)
    return {
        "momentum": momentum,
        "trend": trend,
        "direction": direction,
        "vol": vol,
        "weight": weight,
        "trail": trail,
        "rank": rank,
        "prior_funding": prior("fund").rolling(6).sum(),
        "liquidity": prior("turnover").rolling(42).mean() * 6,
    }


def rotation(features, size=16):
    """One signed, one-based target daily. Zero means cash. Ties use list order."""
    if not 1 <= size <= features["rank"].shape[1]:
        raise ValueError("Invalid universe size")
    rank = features["rank"].iloc[:, :size]
    daily = rank.loc[rank.index.hour == 0].fillna(0)
    winners = daily.to_numpy().argmax(axis=1)
    directions = (
        features["direction"]
        .loc[daily.index]
        .to_numpy()[np.arange(len(daily)), winners]
    )
    picks = np.where(daily.max(axis=1) > 0, (winners + 1) * directions, 0)
    return (
        pd.Series(picks, index=daily.index, name="rotation")
        .reindex(rank.index, method="ffill")
        .fillna(0)
        .astype(int)
    )
