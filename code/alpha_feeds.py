"""Read-only public market observations with exchange and receipt clocks."""

import asyncio
import json
import logging
import math
import time
from collections import deque
from datetime import datetime
from statistics import median

from websockets.asyncio.client import connect
from websockets.exceptions import WebSocketException

FEEDS = {
    "Binance": ("wss://stream.binance.com:443/ws/btcusdt@aggTrade", None),
    "OKX": (
        "wss://ws.okx.com:8443/ws/v5/public",
        {"op": "subscribe", "args": [{"channel": "tickers", "instId": "BTC-USDT"}]},
    ),
    "Coinbase": (
        "wss://ws-feed.exchange.coinbase.com",
        {"type": "subscribe", "product_ids": ["BTC-USD"], "channels": ["ticker"]},
    ),
    "Kraken": (
        "wss://ws.kraken.com/v2",
        {
            "method": "subscribe",
            "params": {"channel": "trade", "symbol": ["BTC/USD"], "snapshot": False},
        },
    ),
}
LOG = logging.getLogger(__name__)


def now_ms():
    return time.time_ns() // 1000000


def iso(value):
    return int(datetime.fromisoformat(value).timestamp() * 1000)


def parse(name, msg):
    if name == "Binance" and msg.get("e") == "aggTrade":
        return int(msg["T"]), float(msg["p"])
    if name == "OKX" and msg.get("data"):
        d = msg["data"][-1]
        return int(d["ts"]), float(d["last"])
    if name == "Coinbase" and msg.get("type") == "ticker":
        return iso(msg["time"]), float(msg["price"])
    if name == "Kraken" and msg.get("channel") == "trade" and msg.get("data"):
        d = msg["data"][-1]
        return iso(d["timestamp"]), float(d["price"])
    return None


class Tape:
    def __init__(self):
        self.quotes = {}
        self.ticks = {}
        self.external = {}
        self.counts = {}
        self.retries = {}
        self.samples = {k: deque(maxlen=32) for k in FEEDS}

    def external_tick(self, name, stamp, px, received):
        if not 0 < px < math.inf or stamp > received + 500 or stamp < received - 5000:
            return
        if name in self.external and self.external[name][0] > stamp:
            return
        self.external[name] = (stamp, px, received)
        self.counts[name] = self.counts.get(name, 0) + 1

    def snapshot(self, t):
        out = {}
        for name in FEEDS:
            series = self.samples[name]
            stamp, px, received = self.external.get(name, (0, 0, 0))
            fresh = 0 <= t - received <= 3000 and -500 <= t - stamp <= 3500
            change = None
            if fresh:
                before = next(
                    (v for at, v in reversed(series) if 10000 <= t - at <= 11500), None
                )
                if before:
                    change = px / before - 1
                series.append((t, px))
            out[name] = {
                "stamp": stamp,
                "received": received,
                "px": px,
                "fresh": fresh,
                "change": change,
                "count": self.counts.get(name, 0),
                "retries": self.retries.get(name, 0),
            }
        return out

    def bybit(self, msg, received):
        if not msg.get("topic"):
            return
        topic, s = msg["topic"].split(".", 1)
        if not -500 <= received - msg["ts"] <= 4000:
            return
        if topic == "tickers":
            data = msg["data"]
            if msg["type"] == "snapshot":
                self.quotes[s] = {}
            q = self.quotes.setdefault(s, {})
            for k in (
                "bid1Price",
                "ask1Price",
                "bid1Size",
                "ask1Size",
                "openInterest",
                "fundingRate",
                "nextFundingTime",
            ):
                if data.get(k):
                    q[k] = float(data[k])
            q["t"] = msg["ts"]
        elif topic in ("publicTrade", "allLiquidation"):
            tape = self.ticks.setdefault(s, {})
            for item in msg["data"]:
                if item.get("BT") or item.get("RPI"):
                    continue
                bucket = tape.setdefault(received // 1000, [0.0, 0.0, 0.0])
                size = float(item["p"]) * float(item["v"])
                if topic == "publicTrade":
                    bucket[0 if item["S"] == "Buy" else 1] += size
                else:
                    bucket[2] += size if item["S"] == "Buy" else -size

    def frame(self, t):
        rows = {}
        for s, q in self.quotes.items():
            ticks = self.ticks.setdefault(s, {})
            for k in list(ticks):
                if k < t // 1000 - 10:
                    del ticks[k]
            if not 0 <= t - q["t"] <= 2500 or len(q) != 8:
                continue
            bid, ask = q["bid1Price"], q["ask1Price"]
            b, a = q["bid1Size"], q["ask1Size"]
            if not (0 < bid < ask and min(b, a) > 0):
                continue
            buy, sell, liq = [
                sum(v[i] for k, v in ticks.items() if k < t // 1000) for i in range(3)
            ]
            rows[s] = {
                "bid": bid,
                "ask": ask,
                "mid": (bid + ask) / 2,
                "book": (b - a) / (b + a),
                "flow": (buy - sell) / max(1, buy + sell),
                "turnover": buy + sell,
                "liq": liq,
                "oi": q["openInterest"],
                "rate": q["fundingRate"],
                "fund": q["nextFundingTime"],
                "depth": min(b * bid, a * ask),
                "stamp": q["t"],
            }
        return rows


def agreement(snapshot):
    moves = [
        v["change"] for v in snapshot.values() if v["fresh"] and v["change"] is not None
    ]
    for sign in (1, -1):
        aligned = [v for v in moves if sign * v >= 0.0005]
        if len(aligned) >= 2 and len(aligned) > len(moves) / 2:
            return median(aligned)
    return 0.0


async def listen(tape, name, symbols=()):
    bybit = name == "Bybit"
    while True:
        try:
            if bybit:
                url = "wss://stream.bybit.com/v5/public/linear"
                topics = [
                    p + "." + s
                    for s in symbols
                    for p in ("tickers", "publicTrade", "allLiquidation")
                ]
                subs = [
                    {"op": "subscribe", "args": topics[i : i + 15]}
                    for i in range(0, len(topics), 15)
                ]
                tape.quotes.clear()
                tape.ticks.clear()
            else:
                url, sub = FEEDS[name]
                subs = [sub] if sub else []
            async with connect(
                url, open_timeout=9, close_timeout=2, max_queue=256
            ) as ws:
                for sub in subs:
                    await ws.send(json.dumps(sub))
                ping = last = now_ms()
                while True:
                    raw = await asyncio.wait_for(ws.recv(), 30)
                    received = now_ms()
                    msg = json.loads(raw)
                    if (
                        msg.get("success") is False
                        or msg.get("event") == "error"
                        or msg.get("type") == "error"
                    ):
                        raise ValueError("Subscription rejected")
                    if bybit:
                        tape.bybit(msg, received)
                        if received - ping >= 15000:
                            await ws.send('{"op":"ping"}')
                            ping = received
                    elif item := parse(name, msg):
                        tape.external_tick(name, *item, received)
                        last = received
                    elif received - last > 60000:
                        raise ValueError("No current prints")
        except (
            WebSocketException,
            OSError,
            ValueError,
            KeyError,
            TypeError,
            IndexError,
        ) as exc:
            LOG.warning("%s feed retry (%s)", name, type(exc).__name__)
            tape.retries[name] = tape.retries.get(name, 0) + 1
            await asyncio.sleep(min(60, 3 * tape.retries[name]))
