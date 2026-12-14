"""Independent context. These data never enter portfolio decisions."""

import json
import logging
import time
from datetime import UTC, datetime, timedelta
from urllib.request import Request, urlopen

from mission_books import MONTHLY


def get(url):
    with urlopen(
        Request(
            url, headers={"User-Agent": "Mozilla/5.0 (compatible; MarketResearch/1.0)"}
        ),
        timeout=9,
    ) as f:
        return json.load(f)


def bybit(args):
    return get("https://api.bybit.com/v5/market/" + args)["result"]["list"]


def option():
    current = time.time()

    def distance(x):
        _, date, strike, *_ = x["symbol"].split("-")
        expiry = (
            datetime.strptime(date, "%d%b%y").replace(tzinfo=UTC, hour=8).timestamp()
        )
        return abs(expiry - current - 7 * 86400), abs(
            float(strike) - float(x["indexPrice"])
        )

    x = min(
        (
            r
            for r in bybit("tickers?category=option&baseCoin=BTC")
            if "-C" in r["symbol"] and r["markIv"]
        ),
        key=distance,
    )
    return x["symbol"] + " · " + format(float(x["markIv"]), ".2%")


def basis():
    spot, perp = [
        bybit("tickers?symbol=BTCUSDT&category=" + k)[0] for k in ("spot", "linear")
    ]
    return format(float(perp["lastPrice"]) / float(spot["lastPrice"]) - 1, ".4%")


def interest():
    ok = get(
        "https://www.okx.com/api/v5/public/open-interest?instType=SWAP&instId=BTC-USDT-SWAP"
    )["data"][0]
    bb = bybit("tickers?symbol=BTCUSDT&category=linear")[0]
    return f"{float(bb['openInterest']):,.0f} / {float(ok['oiCcy']):,.0f} BTC"


def calendar():
    events = get("https://nfs.faireconomy.media/ff_calendar_thisweek.json")
    return next(
        (
            e["date"] + " " + e["title"]
            for e in events
            if e["country"] == "USD"
            and e["impact"] == "High"
            and datetime.fromisoformat(e["date"]).timestamp() > time.time()
        ),
        "Kein weiterer Termin diese Woche",
    )


def supply():
    assets = get("https://stablecoins.llama.fi/stablecoins?includePrices=true")[
        "peggedAssets"
    ]
    return f"{sum(x['circulating']['peggedUSD'] - x['circulatingPrevDay']['peggedUSD'] for x in assets if x['symbol'] in ('USDT', 'USDC')) / 1e6:+.2f} Mio. USD"


def index():
    x = get("https://query1.finance.yahoo.com/v8/finance/chart/%5EIXIC")["chart"][
        "result"
    ][0]["meta"]
    return (
        str(x["regularMarketPrice"])
        + " · "
        + datetime.fromtimestamp(x["regularMarketTime"], UTC).isoformat()
    )


SOURCES = {
    "Bybit · BTC IV ≈ 7T": option,
    "Bybit · Perp / Spot": basis,
    "Bybit · Long-Anteil 1h": lambda: format(
        float(
            bybit("account-ratio?category=linear&symbol=BTCUSDT&period=1h&limit=1")[0][
                "buyRatio"
            ]
        ),
        ".2%",
    ),
    "OI · Bybit / OKX": interest,
    "DefiLlama · USDT + USDC Δ Angebot 24h": supply,
    "Forex Factory · USD": calendar,
    "CoinGecko · BTC-Dominanz": lambda: (
        str(
            round(
                get("https://api.coingecko.com/api/v3/global")["data"][
                    "market_cap_percentage"
                ]["btc"],
                2,
            )
        )
        + " %"
    ),
    "Yahoo · Nasdaq Composite": index,
}

CRISES = ["2020-03", "2021-05", "2022-05", "2022-11", "2024-08", "2025-02"]


def historical(month):
    start = datetime.fromisoformat(month + "-01").replace(tzinfo=UTC)
    end = (start + timedelta(days=32)).replace(day=1)
    before = start - timedelta(days=24)
    url = (
        "https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400&start="
        + before.date().isoformat()
        + "&end="
        + end.date().isoformat()
    )
    rows = {int(x[0]): x for x in get(url)}
    bars = [
        rows[int(before.timestamp() + 86400 * j)]
        for j in range((end - before).days + 1)
    ]
    return [stress(bars, w) for w in [0, 18, 20, 22]]


def stress(bars, w):
    net = gross = peak = 1.0
    dd = last = fees = 0
    hold = None
    for i in range(24, len(bars) - 1):
        if i == 24 + int((len(bars) - 25) * 0.7):
            hold = (gross, net)
        pos = int(not w or bars[i - 1][4] > sum(x[4] for x in bars[i - w : i]) / w)
        change = pos * (bars[i + 1][3] / bars[i][3] - 1)
        turnover = abs(pos - last) + (pos if i == len(bars) - 2 else 0)
        fees += net * turnover * 0.0015
        gross *= 1 + change
        net = net * (1 + change - turnover * 0.0015) - MONTHLY / 3000
        peak = max(peak, net)
        dd = max(dd, 1 - net / peak)
        last = pos
    return {
        "window": w,
        "gross": gross - 1,
        "net": net - 1,
        "dd": dd,
        "fees": fees,
        "holdGross": gross / hold[0] - 1,
        "holdNet": net / hold[1] - 1,
    }


def collect(cache):
    while True:
        for month in CRISES:
            if month not in cache["crises"]:
                try:
                    cache["crises"][month] = historical(month)
                except Exception:
                    logging.getLogger(__name__).exception("Missing candles %s", month)
        for key, source in SOURCES.items():
            row = (
                cache["context"]
                .get(key, {"samples": 0, "errors": 0, "t": 0, "value": "—"})
                .copy()
            )
            try:
                row.update(
                    value=source(),
                    t=int(time.time() * 1000),
                    samples=row["samples"] + 1,
                )
            except Exception:
                row["errors"] += 1
                logging.getLogger(__name__).exception("Context unavailable %s", key)
            cache["context"][key] = row
        time.sleep(900)
