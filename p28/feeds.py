"""Only public market data. Observe execution on both venues independently."""

from decimal import Decimal as D
from p27.accounts import read, valid, INFO

BASE = "https://api.bybit.com/v5/market/"
COINS = ("BTC", "ETH", "SOL", "XRP", "DOGE", "LINK", "BNB")
MIN = 60000
HOUR = 60 * MIN
DAY = 24 * HOUR
VENUES = ("Bybit", "Hyperliquid")


def bybit(path):
    d = read(BASE + path)
    valid(d["retCode"] == 0)
    return d["result"]


def instruments():
    hl = read(INFO, {"type": "meta"})["universe"]
    bb = bybit("instruments-info?category=linear&limit=1000")["list"]
    result = {}
    for c in COINS:
        b = next(
            x
            for x in bb
            if x["symbol"] == c + "PERP"
            and x["status"] == "Trading"
            and x["settleCoin"] == "USDC"
            and x["contractType"] == "LinearPerpetual"
        )
        lot = b["lotSizeFilter"]
        h = next(x for x in hl if x["name"] == c and not x.get("isDelisted"))
        result["Bybit/" + c] = dict(
            step=lot["qtyStep"],
            minimum=lot["minNotionalValue"],
            size=lot["minOrderQty"],
            interval=int(b["fundingInterval"]) * MIN,
            bps=5.5,
        )
        result["Hyperliquid/" + c] = dict(
            step=str(D(1).scaleb(-h["szDecimals"])),
            minimum="10",
            size="0",
            interval=HOUR,
            bps=4.5,
        )
    return result


def quote(key):
    venue, c = key.split("/")
    if venue == "Hyperliquid":
        d = read(INFO, dict(type="l2Book", coin=c))
        valid(d["coin"] == c)
        b, a = [r[0] for r in d["levels"]]
        return [d["time"], b["px"], b["sz"], a["px"], a["sz"]]
    symbol = ("BTC" if c == "spot" else c) + (
        "USDT" if venue == "BybitUSDT" else "PERP"
    )
    category = "spot" if c == "spot" else "linear"
    d = bybit(f"orderbook?category={category}&symbol={symbol}&limit=1")
    valid(d["s"] == symbol)
    return [d["ts"], *d["b"][0], *d["a"][0]]


def funding(key, due):
    v, c = key.split("/")
    if v == "Hyperliquid":
        rows = read(
            INFO,
            dict(type="fundingHistory", coin=c, startTime=due, endTime=due + MIN - 1),
        )
        rate = next(
            x["fundingRate"]
            for x in rows
            if x["coin"] == c and due <= x["time"] < due + MIN
        )
    else:
        symbol = c + ("USDT" if v == "BybitUSDT" else "PERP")
        rows = bybit(
            f"funding/history?category=linear&symbol={symbol}&startTime={due}&endTime={due + MIN - 1}"
        )["list"]
        rate = next(
            x["fundingRate"]
            for x in rows
            if x["symbol"] == symbol and int(x["fundingRateTimestamp"]) == due
        )
    valid(D(rate).is_finite() and abs(D(rate)) < 1)
    return rate


def changes(person, start, end):
    raw = read(
        INFO,
        dict(
            type="userFillsByTime",
            user=person["address"],
            startTime=start,
            endTime=end - 1,
        ),
    )
    valid(isinstance(raw, list) and len(raw) < 2000)
    out = []
    for f in raw:
        if f["coin"] not in COINS or not start <= f["time"] < end:
            continue
        valid(f["side"] in ("A", "B") and D(f["sz"]) > 0)
        before = D(f["startPosition"])
        after = before + D(f["sz"]) * (1 if f["side"] == "B" else -1)
        out.append(
            (
                f["time"],
                int(f["tid"]),
                person["alias"],
                f["coin"],
                int(after > 0) - int(after < 0),
                person["eligible"],
                before * after <= 0,
            )
        )
    return sorted(set(out))


def confirm(signal):
    c = signal["coin"]
    start = signal["stamp"] // MIN * MIN
    rows = read(
        INFO,
        dict(
            type="candleSnapshot",
            req=dict(
                coin=c, interval="1m", startTime=start, endTime=start + 6 * MIN - 1
            ),
        ),
    )
    prices = {
        r["t"]: D(r["c"])
        for r in rows
        if r["s"] == c and D(r["v"]) > 0 and D(r["c"]) > 0
    }
    valid(all(start + i * MIN in prices for i in range(6)))
    return (prices[start + 5 * MIN] - prices[start]) * signal["direction"] > 0
