"""Released Bybit USDC daily sensitivity screen. Never supplies promotion evidence."""

import hashlib
import json
import math
import statistics

from p28.feeds import bybit
from .history import DAY
from .primary import A, trend

END = 1766102400000  # exclusive, 2025-12-19 UTC


def public_bars(coin):
    data = {}
    end = END
    for _ in range(2):
        result = bybit(f"kline?category=linear&symbol={coin}PERP&interval=D&limit=1000&end={end-1}")
        if result["symbol"] != coin + "PERP":
            raise ValueError("instrument")
        rows = result["list"]
        if not rows:
            break
        for stamp, opening, _, _, close, *_ in rows:
            if int(stamp) >= END or int(stamp) % DAY:
                raise ValueError("date")
            data[int(stamp) // DAY] = float(opening), float(close)
        end = min(data) * DAY
    return data


def returns(bars, delay=1, bps=20):
    assets = A["assets"]
    start = max(min(bars[c]) for c in assets) + A["lookback"] + delay
    end = min(max(bars[c]) for c in assets)
    closes = {c: {d: x[1] for d, x in bars[c].items()} for c in assets}
    prior = dict.fromkeys(assets, 0)
    for day in range(start, end):
        gross = turnover = 0
        for coin in assets:
            weight = trend(closes[coin], (day - delay + 1) * DAY)
            if weight is None:
                raise ValueError("missing daily close")
            gross += weight * (bars[coin][day + 1][0] / bars[coin][day][0] - 1)
            turnover += abs(weight - prior[coin])
            prior[coin] = weight
        if day == end - 1:
            turnover += sum(map(abs, prior.values()))
        yield gross, gross - turnover * bps / 10000


def summary(rows):
    gross, net = zip(*rows)
    equity = peak = 1
    dd = 0
    for r in net:
        equity *= 1 + r
        peak = max(peak, equity)
        dd = max(dd, 1 - equity / peak)
    vol = statistics.stdev(net)
    sharpe = math.sqrt(365) * statistics.mean(net) / vol if vol else None
    return dict(days=len(net), gross=math.prod(1 + r for r in gross) - 1,
                net=equity - 1, drawdown=dd, sharpe=sharpe,
                t=sharpe * math.sqrt(len(net) / 365) if sharpe is not None else None)


def diagnostic():
    bars = {c: public_bars(c) for c in A["assets"]}
    result = dict(dataset=hashlib.sha256(json.dumps(bars, sort_keys=True).encode()).hexdigest(),
                  first=max(min(x) for x in bars.values()) + A["lookback"] + 1,
                  end=min(max(x) for x in bars.values()),
                  limitations="Daily proxy, no funding, contract rounding or historical depth")
    for key, delay, bps in (("primary", 1, 20), ("double", 1, 40), ("late", 2, 20)):
        rows = list(returns(bars, delay, bps))
        result[key] = dict(full=summary(rows), validation=summary(rows[int(len(rows) * .7):]))
    return result
