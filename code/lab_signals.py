"""Completed-bar market selection for five matched paper pairs."""

import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from statistics import mean, stdev
from urllib.parse import urlencode
from urllib.request import urlopen

SYMBOLS = tuple(
    s + "USDT" for s in ["BTC", "ETH", "SOL", "XRP", "DOGE", "ADA", "LINK", "BNB"]
)
NAMES = [
    "Rotation · 4",
    "Liquidität · 4 aus 8",
    "BTC-Filter",
    "Rollende Auswahl",
    "Gegenbewegung",
]
QUARTER = 900000
DAY = 96 * QUARTER
BLOCK = 16 * QUARTER


def request(endpoint, symbol, **params):
    url = (
        "https://api.bybit.com/v5/market/"
        + endpoint
        + "?"
        + urlencode(dict(category="linear", symbol=symbol, **params))
    )
    for attempt in range(3):
        try:
            with urlopen(url, timeout=10) as response:
                payload = json.load(response)
            if payload["retCode"] or payload["result"].get("symbol", symbol) != symbol:
                raise ValueError(f"{endpoint} {symbol} rejected ({payload['retCode']})")
            return payload["result"]["list"]
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def candles(symbol, minutes, n, end):
    rows = request("kline", symbol, interval=minutes, limit=n, end=end - 1)[::-1]
    if len(rows) != n or any(
        int(r[0]) != end - (n - i) * minutes * 60000 for i, r in enumerate(rows)
    ):
        raise ValueError("Candle gap")
    closes = [float(r[4]) for r in rows]
    turnover = sum(float(r[6]) for r in rows[-42:])
    if not all(0 < x < math.inf for x in closes) or not 0 < turnover < math.inf:
        raise ValueError("Invalid price history")
    return closes, turnover


def metrics(symbol, now):
    end = now // BLOCK * BLOCK
    prices, liquidity = candles(symbol, 240, 660, end)
    fast, _ = candles(symbol, 15, 96, now // QUARTER * QUARTER)
    vol = max(
        0.01,
        stdev([y / x - 1 for x, y in zip(prices[-43:-1], prices[-42:])]) * math.sqrt(6),
    )
    trend = mean(prices[-30:]) / mean(prices[-120:]) - 1
    direction = 1 if trend > 0.02 else -1 if trend < -0.02 else 0
    mom = prices[-1] / prices[-43] - 1
    z = (fast[-1] - mean(fast[-24:])) / max(1e-10, stdev(fast[-24:]))
    return {
        "direction": direction,
        "score": abs(mom) / vol if direction * mom > 0 else 0.0,
        "vol": vol,
        "liquidity": liquidity,
        "z": z,
        "prices": prices,
    }


def pick(stats, eligible, field="score"):
    best = max(eligible, key=lambda s: stats[s][field])
    return best if stats[best][field] > 0 else None


def walk(stats):
    # Refit a two-way lookback choice with completed daily observations.
    def winner(length, i):
        ranks = []
        for symbol, row in stats.items():
            prices = row["prices"]
            momentum = prices[i] / prices[i - length] - 1
            risk = stdev(prices[i - 41 : i + 1 or None]) / prices[i]
            ranks.append(
                (abs(momentum) / max(0.01, risk), symbol, 1 if momentum > 0 else -1)
            )
        return max(ranks)[1:]

    def score(length):
        value = 1.0
        for i in range(-541, -1, 6):
            sym, d = winner(length, i)
            p = stats[sym]["prices"]
            # Delay one full bar after signal. Exclude an incomplete final return.
            if i + 7 < 0:
                value *= 1 + d * (p[i + 7] / p[i + 1] - 1) - 0.0015
        return value

    value, length = max((score(k), k) for k in (12, 42))
    symbol, d = winner(length, -1)
    return symbol if value > 1 else None, d, length, value


def choose(stats):
    names = list(stats)
    liquid = sorted(
        names, key=lambda s: stats[s]["liquidity"] / stats[s]["vol"], reverse=True
    )[:4]
    btc = stats["BTCUSDT"]["direction"]
    best = pick(stats, names[:4])
    top = pick(stats, liquid)
    aligned = (
        pick(stats, [s for s in names if stats[s]["direction"] == btc] or names)
        if btc
        else None
    )
    rotation, side, length, value = walk(stats)
    quiet = [s for s in names if not stats[s]["direction"] and abs(stats[s]["z"]) > 2]
    fade = max(quiet, key=lambda s: abs(stats[s]["z"]), default=None)
    choices = []
    for i, sym in enumerate((best, top, aligned, rotation, fade)):
        d = stats[sym]["direction"] if sym else 0
        if sym and i == 3:
            d = side
        if sym and i == 4:
            d = -1 if stats[sym]["z"] > 0 else 1
        vol = stats[sym]["vol"] if sym else 0
        choices.append(
            {
                "symbol": sym,
                "side": d,
                "stop": max(0.0075, min(0.06, 0.6 * vol)),
                "detail": [
                    "BTC · ETH · SOL · XRP",
                    ", ".join(s[:-4] for s in liquid),
                    "BTC " + {1: "Long", -1: "Short", 0: "neutral"}[btc],
                    f"{length // 6} Tage · Trainingswert {value:.3f}",
                    "15 Min. · 2 Standardabweichungen",
                ][i],
            }
        )
    return choices


@lru_cache(maxsize=24)
def last_rate(symbol, midnight, interval):
    row = request("funding/history", symbol, endTime=midnight - 1, limit=1)[0]
    if int(row["fundingRateTimestamp"]) != midnight - interval:
        raise ValueError("Missing prior funding")
    return float(row["fundingRate"])


def refresh(now, since):
    def download(symbol):
        contract = request("instruments-info", symbol)[0]
        if contract["symbol"] != symbol or contract["status"] != "Trading":
            raise ValueError("Invalid contract")
        lot = contract["lotSizeFilter"]
        interval = int(contract["fundingInterval"]) * 60000
        start = (since // interval + 1) * interval
        events = {}
        if start <= now:
            end = now
            while end >= start:
                rates = request("funding/history", symbol, endTime=end, limit=200)
                if not rates or int(rates[-1]["fundingRateTimestamp"]) > end:
                    raise ValueError("Missing funding history")
                for rate in rates:
                    t = int(rate["fundingRateTimestamp"])
                    if t >= start:
                        events[t] = float(rate["fundingRate"])
                end = int(rates[-1]["fundingRateTimestamp"]) - 1
            if set(events) != set(range(start, now + 1, interval)):
                raise ValueError("Unconfirmed funding settlement")
        try:
            prior = last_rate(symbol, now // DAY * DAY, interval)
        except (IndexError, KeyError, OSError, ValueError):
            prior = None
        return metrics(symbol, now), {
            "prior": prior,
            "step": float(lot["qtyStep"]),
            "minimum": float(lot["minNotionalValue"]),
            "min_qty": float(lot["minOrderQty"]),
            "fund": events,
            "interval": interval,
        }

    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(download, SYMBOLS))
    return {
        "at": now,
        "prices": {k: m["prices"] for k, (m, _) in zip(SYMBOLS, rows)},
        "choices": choose({k: m for k, (m, _) in zip(SYMBOLS, rows)}),
        "specs": {k: s for k, (_, s) in zip(SYMBOLS, rows)},
    }
