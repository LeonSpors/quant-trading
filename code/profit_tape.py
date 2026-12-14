"""Private in-process copies of public spot and linear books."""

import json
import logging
import threading
import time
from collections import defaultdict, deque
from urllib.request import urlopen

from lab_book import Book
from lab_signals import SYMBOLS
from mission_feed import Feed, now
from websockets.sync.client import connect

LOG = logging.getLogger(__name__)


class Clock:
    """Use the shortest round-trip clock sample without touching the host clock."""

    def __init__(self):
        self.offset = 0
        self.synced = 0

    def sync(self):
        samples = []
        for _ in range(3):
            try:
                start = now()
                with urlopen("https://api.bybit.com/v5/market/time", timeout=3) as res:
                    exchange = int(json.load(res)["result"]["timeNano"]) // 1000000
                end = now()
                delta = exchange - (start + end) // 2
                if 0 < end - start < 2000 and abs(delta) < 5000:
                    samples.append((end - start, delta))
            except (OSError, ValueError, KeyError):
                LOG.warning("No time sample")
        if samples:
            self.offset = min(samples)[1]
            self.synced = now()

    def refresh(self):
        while True:
            time.sleep(600 if self.synced else 15)
            self.sync()

    def read(self):
        return now() + self.offset


class Tape(Feed):
    def __init__(self):
        super().__init__()
        self.symbols = set(SYMBOLS)
        self.liq = defaultdict(lambda: deque(maxlen=2000))
        self.spot = {}
        self.spot_rules = {}
        self.restarts = 0

    def start_all(self):
        for target, args in [
            (self.rules, ()),
            (self.spot_specs, ()),
            (self.listen, ("spot",)),
            (self.listen, ("linear",)),
        ]:
            threading.Thread(target=target, args=args, daemon=True).start()

    def spot_specs(self):
        while True:
            try:
                with urlopen(
                    "https://api.bybit.com/v5/market/instruments-info?category=spot",
                    timeout=10,
                ) as res:
                    for c in json.load(res)["result"]["list"]:
                        if c["symbol"] in SYMBOLS and c["status"] == "Trading":
                            lot = c["lotSizeFilter"]
                            self.spot_rules[c["symbol"]] = tuple(
                                map(
                                    float,
                                    [
                                        lot["basePrecision"],
                                        lot["minOrderAmt"],
                                        lot["minOrderQty"],
                                    ],
                                )
                            )
                time.sleep(3600)
            except (ValueError, KeyError, OSError):
                LOG.exception("Spot rules unavailable")
                time.sleep(60)

    def listen(self, kind):
        spot = kind == "spot"
        topics = (
            ["orderbook.50"]
            if spot
            else ["orderbook.50", "tickers", "publicTrade", "allLiquidation"]
        )
        args = [f"{k}.{s}" for k in topics for s in SYMBOLS]
        while True:
            try:
                with connect(
                    "wss://stream.bybit.com/v5/public/" + kind,
                    close_timeout=2,
                    max_queue=512,
                ) as ws:
                    with self.lock:
                        if spot:
                            self.spot = {s: Book() for s in SYMBOLS}
                        else:
                            self.reset()
                            self.liq.clear()
                    for i in range(0, len(args), 8):
                        ws.send(
                            json.dumps({"op": "subscribe", "args": args[i : i + 8]})
                        )
                    while True:
                        msg = json.loads(ws.recv(timeout=15))
                        if msg.get("success") is False:
                            raise ValueError(msg.get("ret_msg"))
                        if "topic" not in msg:
                            continue
                        s = msg["topic"].split(".")[-1]
                        with self.lock:
                            if spot:
                                self.spot[s].apply(msg)
                            elif msg["topic"].startswith("allLiquidation"):
                                for e in msg["data"]:
                                    self.liq[s].append(
                                        (
                                            int(e["T"]),
                                            float(e["v"])
                                            * float(e["p"])
                                            * (1 if e["S"] == "Buy" else -1),
                                        )
                                    )
                            else:
                                self.ingest(msg)
            except Exception:
                LOG.exception("Reconnect %s", kind)
                self.restarts += 1
                time.sleep(3)

    def snapshot(self, t, previous):
        data = {}
        with self.lock:
            linear = self.quotes(t)
            for s in SYMBOLS:
                for spot in [False, True]:
                    key = "@" + s if spot else s
                    b = self.spot.get(s) if spot else self.books.get(s)
                    spec = self.spot_rules.get(s) if spot else self.spec.get(s)
                    if (
                        not b
                        or not spec
                        or not 0 <= t - b.stamp <= 4000
                        or (not spot and s not in linear)
                    ):
                        continue
                    data[key] = {
                        "ts": b.stamp,
                        "bid": b.bid,
                        "ask": b.ask,
                        "mid": (b.bid + b.ask) / 2,
                        "bids": sorted(b.bids.items(), reverse=True),
                        "asks": sorted(b.asks.items()),
                        "step": spec[0],
                        "minimum": spec[1],
                        "minqty": spec[2],
                        "due": 0,
                        "rate": 0,
                        "period": 0,
                        "prints": [],
                    }
                    if not spot:
                        data[s].update(linear[s])
                        for trade in reversed(self.prints[s]):
                            if trade[0] <= previous:
                                break
                            data[s]["prints"].append(trade)
                        data[s]["prints"].reverse()
                        data[s]["oi"] = float(self.ticks[s].get("openInterest") or 0)
                        data[s]["liq"] = sum(
                            v for ts, v in self.liq[s] if t - 60000 < ts <= t
                        )
            return data


def minute(t, q):
    out = {"t": t}
    for s in SYMBOLS:
        if s not in q:
            continue
        x = q[s]
        depth = min(sum(p * v for p, v in side[:10]) for side in [x["bids"], x["asks"]])
        volume = sum(p * size for ts, p, size, _ in x["prints"] if ts > t - 60000)
        ahead = max(x["bids"][0][1], x["asks"][0][1]) * x["mid"]
        spot = q.get("@" + s)
        out[s] = {
            "mid": x["mid"],
            "spread": x["ask"] / x["bid"] - 1,
            "depth": depth,
            "rate": x["rate"],
            "oi": x["oi"],
            "liq": x["liq"],
            "fill": min(1, volume / (4 * ahead + 50)),
            "basis": x["mid"] / spot["mid"] - 1
            if spot and abs(spot["ts"] - x["ts"]) < 1500
            else None,
        }
    return out
