"""Released, timestamped market conditions for the isolated 12-hour paper study."""

import datetime as dt
import math
import statistics
import time
from decimal import Decimal as D

from p28.feeds import bybit
from .backfill import WALLET
from .development_sources import atomic
from .history import DAY
from .study_execution import Engine
from .study_series import begin, finish
from .study_trend import size, target

STREAMS = ("Bybit/BTC", "Bybit/ETH")
UNIVERSE = ("BTC", "ETH", "SOL", "BNB", "XRP")
CANDIDATES = ("M1O", "M1C", "M7M", "M7C", "R3")


def market_flags(candles):
    btc = candles["BTC"]
    tr, up, down, dx = [], [], [], []
    for prev, cur in zip(btc, btc[1:]):
        tr.append(max(cur[0], prev[2]) - min(cur[1], prev[2]))
        u, v = cur[0] - prev[0], prev[1] - cur[1]
        up.append(max(0, u) if u > v else 0)
        down.append(max(0, v) if v > u else 0)
        if len(up) >= 14:
            a, b = sum(up[-14:]), sum(down[-14:])
            dx.append(abs(a - b) / max(1e-12, a + b))
    return dict(
        strong=statistics.mean(dx[-14:]) >= 0.25,
        quiet=statistics.mean(tr[-14:]) / btc[-1][2] <= 0.04,
        broad=sum(
            b[-1][2] > statistics.mean(r[2] for r in b[-50:]) for b in candles.values()
        )
        >= 3,
    )


def collect(day, fetch=bybit):
    if day - 60 < WALLET:
        raise ValueError("unreleased history")
    candles, legs = {}, {}
    for coin in UNIVERSE:
        symbol = coin + "PERP"
        query = f"category=linear&symbol={symbol}"
        end = day * DAY - 1
        data = fetch(
            f"kline?{query}&interval=D&limit=60&start={(day - 60) * DAY}&end={end}"
        )
        bars = sorted(
            (int(r[0]), float(r[2]), float(r[3]), float(r[4])) for r in data["list"]
        )
        if data["symbol"] != symbol or [r[0] for r in bars] != list(
            range((day - 60) * DAY, day * DAY, DAY)
        ):
            raise ValueError("candle window")
        if not all(0 < low <= close <= high < math.inf for _, high, low, close in bars):
            raise ValueError("invalid candle")
        candles[coin] = [r[1:] for r in bars]
        if coin not in ("BTC", "ETH"):
            continue
        data = fetch(
            f"open-interest?{query}&intervalTime=1d&limit=10&startTime={(day - 9) * DAY}&endTime={(day - 1) * DAY - 1}"
        )
        oi = sorted(
            (int(r["timestamp"]), float(r["openInterest"])) for r in data["list"]
        )
        if (
            data["symbol"] != symbol
            or [r[0] for r in oi] != list(range((day - 9) * DAY, (day - 1) * DAY, DAY))
            or not all(0 < v < math.inf for _, v in oi)
        ):
            raise ValueError("open interest window")
        data = fetch(
            f"funding/history?{query}&limit=10&startTime={(day - 1) * DAY}&endTime={end}"
        )
        rates = sorted(
            (int(r["fundingRateTimestamp"]), float(r["fundingRate"]))
            for r in data["list"]
            if r["symbol"] == symbol
        )
        if [r[0] for r in rates] != list(
            range((day - 1) * DAY, day * DAY, DAY // 3)
        ) or not all(abs(v) < 1 for _, v in rates):
            raise ValueError("funding window")
        up = oi[-1][1] > oi[0][1]
        legs["Bybit/" + coin] = dict(
            up=up, hot=up and sum(v for _, v in rates) > 0.0003
        )
    return dict(
        day=day, known=time.time_ns() // 1000000, legs=legs, **market_flags(candles)
    )


def refresh(root):
    while True:
        day = time.time_ns() // 1000000 // DAY
        path = root / f"conditions-{day}.json"
        if day - 60 >= WALLET and not path.exists():
            try:
                packet = collect(day)
                if packet["known"] // DAY == day:
                    atomic(path, packet)
            except Exception as exc:
                print("conditions unavailable", type(exc).__name__, flush=True)
        time.sleep(60)


def weights(name, prices, day, packet, noon):
    if not packet or packet["day"] != day or packet["known"] // DAY != day:
        return {}
    base = {
        "1": packet["strong"],
        "3": packet["broad"],
        "7": packet["strong"] and packet["quiet"] and packet["broad"],
    }[name[1]]
    bars = [prices[s][0] for s in STREAMS]
    targets = [target(b, day, "flat") for b in bars]
    if None in targets:
        return {}
    momenta = [b[day - 1][3] / b[day - 31][3] for b in bars]
    date = dt.date(1970, 1, 1) + dt.timedelta(days=day)
    m, j = date.day - 1, date.weekday()

    def close(offset):
        return bars[0][day - 1 - int(noon) - 2 * offset][3]

    month = close(m) > close(m + (date - dt.timedelta(days=m + 1)).day)
    week = close(j) > close(j + 7)
    if name == "R3":
        return {s: w * month * week for s, w in zip(STREAMS, targets)}
    result = {}
    for i, stream in enumerate(STREAMS):
        leg = packet["legs"][stream]
        up, hot = leg["up"], leg["hot"]
        leader = momenta[i] > momenta[1 - i]
        factor = {
            "C": 1,
            "O": up,
            "M": up and month,
            "W": up and month and week,
            "H": not hot,
            "D": (1 if leader else 0.5) if up and not hot else 0,
        }[name[2]]
        result[stream] = targets[i] * base * factor
    return result


def replay(account, name, day, prices, batch, states, packet, noon):
    e = Engine(account, "A", states.get(name))
    opening = begin(e, day)
    decided = set(opening.get("decided", []))
    plans = weights(name, prices, day, packet, noon)
    for t, kind, stream, book in batch:
        if kind != 2 or stream not in STREAMS:
            raise ValueError("unexpected event")
        if stream in plans and stream not in decided and packet["known"] <= t:
            spec = book["rules"]
            qty = size(
                e,
                stream,
                D(book["levels"][1][0][0]),
                plans[stream],
                D(spec["step"]),
                D(spec["minimum"]),
                D(".02"),
            )
            if qty is not None:
                e.request(stream, t, qty)
            elif plans[stream] and e.key(stream) not in e.positions:
                e.reject("minimum quantity")
            decided.add(stream)
        e.book(book)
        pos = e.positions.get(e.key(stream))
        if pos and (D(pos["mark"]) - D(pos["price"])) * D(pos["qty"]) <= -D(
            e.capital
        ) * D(".005"):
            pos.setdefault("stop", t)
        opening["worst"] = min(
            opening["worst"], float(e.s["equity"]) / float(e.s["peak"]) - 1
        )
    opening["decided"] = sorted(decided)
    row = dict(
        finish(e, opening),
        ready=len(decided) == 2,
        conditions_known=packet and packet["known"],
    )
    return dict(results={name: row}, states={name: e.data})
