"""Receive-only depth and print tape. All times in milliseconds."""

import json
import logging
import threading
import time
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor

from lab_book import Book
from lab_signals import request
from websockets.sync.client import connect


def now():
    return time.time_ns() // 1000000


def contract(s):
    c = request("instruments-info", s)[0]
    lot = c["lotSizeFilter"]
    tier = next(x for x in request("risk-limit", s) if int(x["isLowestRisk"]))
    return tuple(
        map(
            float,
            [
                lot["qtyStep"],
                lot["minNotionalValue"],
                lot["minOrderQty"],
                tier["maintenanceMargin"],
                tier["riskLimitValue"],
                tier["maxLeverage"],
                int(c["fundingInterval"]) * 60000,
            ],
        )
    )


class Feed:
    def __init__(self):
        self.symbols = set()
        self.spec = {}
        self.lock = threading.Lock()
        self.reset()

    def reset(self):
        self.books = defaultdict(Book)
        self.depth = defaultdict(lambda: deque(maxlen=600))
        self.ticks = defaultdict(dict)
        self.prints = defaultdict(lambda: deque(maxlen=40000))
        self.start = now()

    def rules(self):
        with ThreadPoolExecutor(3) as pool:
            refreshed = {}
            while True:
                due = [
                    s
                    for s in sorted(self.symbols)
                    if now() - refreshed.get(s, 0) > 3600000
                ]
                for s, f in [(s, pool.submit(contract, s)) for s in due]:
                    try:
                        self.spec[s] = f.result()
                        refreshed[s] = now()
                    except Exception:
                        refreshed[s] = now() - 3540000
                        logging.getLogger(__name__).exception("Missing contract %s", s)
                time.sleep(2)

    def run(self):
        while True:
            symbols = self.symbols
            if symbols:
                try:
                    with connect(
                        "wss://stream.bybit.com/v5/public/linear",
                        close_timeout=2,
                        max_queue=512,
                    ) as ws:
                        with self.lock:
                            self.reset()
                        topics = [
                            k + "." + s
                            for s in sorted(symbols)
                            for k in ("orderbook.50", "publicTrade", "tickers")
                        ]
                        for i in range(0, len(topics), 15):
                            ws.send(
                                json.dumps(
                                    {"op": "subscribe", "args": topics[i : i + 15]}
                                )
                            )
                        while symbols == self.symbols:
                            m = json.loads(ws.recv(timeout=10))
                            if m.get("success") is False:
                                raise ValueError("Subscription failed")
                            if "topic" in m:
                                with self.lock:
                                    self.ingest(m)
                except Exception:
                    logging.getLogger(__name__).exception("Reconnecting")
            time.sleep(2)

    def ingest(self, m):
        s = m["topic"].split(".")[-1]
        book = self.books[s]
        if m["topic"].startswith("tickers"):
            self.ticks[s].update(m["data"], ts=m["ts"])
        elif m["topic"].startswith("publicTrade"):
            for x in m["data"]:
                if book.unique(x):
                    self.prints[s].append(
                        (x["T"], float(x["p"]), float(x["v"]), x["S"] == "Sell")
                    )
        else:
            if book.apply(m):
                self.depth[s].clear()
            d = self.depth[s]
            if not d or book.stamp - d[-1][0] >= 40:
                d.append(
                    (
                        book.stamp,
                        max(0, now() - book.stamp),
                        sorted(book.bids.items(), reverse=True)[:8],
                        sorted(book.asks.items())[:8],
                    )
                )

    def quotes(self, t):
        result = {}
        for s, x in self.ticks.items():
            b = self.books[s]
            if (
                s in self.spec
                and t - min(b.stamp, x["ts"]) < 10000
                and x.get("markPrice")
                and x.get("nextFundingTime")
            ):
                result[s] = {
                    "ts": b.stamp,
                    "mark": float(x["markPrice"]),
                    "bid": b.bid,
                    "ask": b.ask,
                    "rate": float(x.get("fundingRate") or 0),
                    "due": int(x["nextFundingTime"]),
                    "period": self.spec[s][-1],
                }
        return result


SCENARIOS = ["Referenz", "Messlatenz", "+250 ms", "+500 ms", "Ausfall"]


def replay(depth, prints, t, q, p, maker, i, opened, ahead, used):
    if not i:
        return abs(q), 0
    base = opened if maker else t
    before = next((x for x in reversed(depth) if x[0] <= base), None)
    if not before or base - before[0] > 2000:
        return None
    at = base + before[1] + [0, 0, 250, 500, 1000][i]
    row = next((x for x in depth if x[0] >= at), None)
    if not row or row[0] - at > 2000:
        return None
    if i == 4 and t % 5 == 0:
        return 0, 0
    _, _, bids, asks = row
    if maker:
        if (q > 0 and p >= asks[0][0]) or (q < 0 and p <= bids[0][0]):
            return 0, 0
        queue = (
            max(ahead, dict(bids if q > 0 else asks).get(p, 0))
            * [0, 1.1, 1.25, 1.5, 2][i]
        )
        volume = sum(
            v
            for stamp, px, v, sell in prints
            if row[0] < stamp <= t and sell == (q > 0) and (px - p) * q <= 0
        )
        return min(abs(q), max(0, volume * (0.25 if i == 4 else 1) - queue - used)), 0
    filled = cost = 0
    for px, size in asks if q > 0 else bids:
        amount = min(abs(q) - filled, size * (0.1 if i == 4 else 1))
        filled += amount
        cost += amount * (
            (px - p) * (1 if q > 0 else -1) + px * [0, 0, 0, 0.0002, 0.001][i]
        )
    return filled, cost


class Execution:
    def __init__(self):
        self.cutoff = 0
        self.limits = {}
        self.seen = {}

    def observe(self, feed, state, t, lab, market):
        stats = state.setdefault(
            "execution",
            [
                {
                    "name": k,
                    "n": 0,
                    "missing": 0,
                    "filled": 0,
                    "partial": 0,
                    "slip": 0,
                    "fees": 0,
                }
                for k in SCENARIOS
            ],
        )
        self.seen = {k: v for k, v in self.seen.items() if v > t - 1200000}
        self.limits = {k: v for k, v in self.limits.items() if v[0] > t - 1200000}
        events = list(reversed(lab["events"])) + market["events"]
        counts = defaultdict(int)
        for e in events:
            stamp = e["t"]
            if not state["start"] <= stamp <= t - 2500 or stamp < t - 1200000:
                continue
            key = json.dumps(e, sort_keys=True)
            counts[key] += 1
            uid = (key, counts[key])
            if uid in self.seen:
                continue
            self.seen[uid] = stamp
            order = e.get("order") or {}
            s = e.get("symbol", order.get("symbol"))
            kind = e.get("label", e.get("reason"))
            ref = (e.get("account", e.get("id")), s)
            if kind == "Limit":
                self.limits[ref] = [
                    stamp,
                    e.get("ahead", order.get("initial_ahead", 0)),
                    [0] * 5,
                    [x for x in feed.depth[s] if stamp - 2000 <= x[0] <= stamp + 3500],
                ]
                continue
            if "fee" not in e or stamp <= self.cutoff:
                continue
            p = e.get("px", e.get("price"))
            q = e.get("q", e.get("qty"))
            maker = kind.startswith("Maker")
            opened, ahead, used, depth = self.limits.get(ref, [0, 0, [0] * 5, []])
            for i, r in enumerate(stats):
                value = (
                    replay(
                        depth if maker else feed.depth[s],
                        feed.prints[s],
                        stamp,
                        q,
                        p,
                        maker,
                        i,
                        opened,
                        ahead,
                        used[i],
                    )
                    if not i
                    or not maker
                    or (
                        opened >= feed.start
                        and (
                            len(feed.prints[s]) < 40000
                            or feed.prints[s][0][0] <= opened
                        )
                    )
                    else None
                )
                if value is None:
                    r["missing"] += 1
                    continue
                size, cost = value
                if maker:
                    used[i] += size
                r["n"] += 1
                r["partial"] += int(0 < size < abs(q) - 1e-10)
                r["filled"] += size / abs(q)
                r["slip"] += cost
                r["fees"] += e["fee"] * size / abs(q)
