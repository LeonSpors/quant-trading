"""Read-only public feeds. Addresses never enter durable storage or application logs."""

import hashlib
import hmac
import json
import math
import queue
import re
import threading
import time
from collections import Counter, deque
from http.client import HTTPException
from urllib.request import Request, urlopen

from lab_book import Book
from smart_rules import COINS, WINDOW, analyze
from websockets.exceptions import WebSocketException
from websockets.sync.client import connect

OFFSET = 0


def now():
    return time.time_ns() // 1000000 + OFFSET


def sync():
    global OFFSET
    samples = []
    for _ in range(3):
        try:
            a = time.time_ns() // 1000000
            exchange = int(read("https://api.bybit.eu/v5/market/time")["time"])
            b = time.time_ns() // 1000000
            if b - a < 2000 and abs(exchange - b) < 5000:
                samples.append((b - a, exchange - (a + b) // 2))
        except (OSError, ValueError, TypeError, KeyError, HTTPException):
            continue
    if samples:
        OFFSET = min(samples)[1]


def read(url, data=None):
    req = Request(
        url,
        data=json.dumps(data).encode() if data else None,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "quant-research/1.0",
        },
    )
    with urlopen(req, timeout=7) as r:
        return json.load(r)


class Feed:
    def __init__(self, salt):
        self.salt = salt
        self.lock = threading.Lock()
        self.costlock = threading.Lock()
        self.cost = deque()
        self.books = {}
        self.spec = {}
        self.events = queue.Queue(20000)
        self.confirm = queue.Queue(40)
        self.targets = {}
        self.active = {}
        self.follow = {}
        self.errors = Counter()
        self.last = {}
        self.fallback = {}
        self.gmx = {}
        self.context = {}
        self.dy = None

    def uid(self, address):
        if not re.fullmatch(r"0x[0-9a-fA-F]{40}", address):
            raise ValueError("Bad address")
        return hmac.new(
            self.salt, address.lower().encode(), hashlib.sha256
        ).hexdigest()[:16]

    def hl(self, kind, user, **args):
        weight = {
            "clearinghouseState": 2,
            "userFills": 120,
            "userFunding": 70,
            "userNonFundingLedgerUpdates": 70,
            "userFillsByTime": 120,
        }.get(kind, 20)
        with self.costlock:
            t = now()
            while self.cost and t - self.cost[0][0] > 60000:
                self.cost.popleft()
            if sum(v for _, v in self.cost) + weight > (
                720 if kind == "userFillsByTime" else 990
            ):
                raise TimeoutError("Budget")
            self.cost.append((t, weight))
        out = read(
            "https://api.hyperliquid.xyz/info", dict(type=kind, user=user, **args)
        )

        if isinstance(out, list) and weight > 20:
            with self.costlock:
                for i, item in enumerate(self.cost):
                    if item == (t, weight):
                        self.cost[i] = (t, 20 + math.ceil(len(out) / 20))
                        break
        return out

    def publish(self, key, data):
        self.events.put((key, now(), data), timeout=2)

    def profiles(self):
        targets = self.targets
        if not targets:
            return
        uid, user = next(iter(targets.items()))
        t = now()
        state = self.hl("clearinghouseState", user)
        portfolio = self.hl("portfolio", user)
        fills = self.hl("userFills", user)
        funding = self.hl("userFunding", user, startTime=t - WINDOW)
        ledger = self.hl("userNonFundingLedgerUpdates", user, startTime=t - WINDOW)
        with self.lock:
            eu = {
                k: (b.ask + b.bid) / 2
                for k, b in self.books.items()
                if b.stamp and 0 <= now() - b.stamp < 4000
            }
        profile = analyze(uid, t, state, portfolio, fills, funding, ledger, eu)
        json.dumps(profile, allow_nan=False)
        self.publish("profile", profile)
        self.last["profile"] = now()

    def positions(self):
        active = self.active
        if not active:
            return
        uid, user = min(active.items(), key=lambda x: self.last.get(x[0], 0))
        state = self.hl("clearinghouseState", user)
        self.publish("positions", (uid, state))
        self.last[uid] = now()

    def verify(self):
        if self.confirm.empty():
            return
        uid, user, ts, tid = self.confirm.get_nowait()
        if now() - ts > 12000:
            return
        rows = self.hl("userFillsByTime", user, startTime=ts, endTime=ts + 1)
        for f in rows:
            if f["tid"] == tid:
                self.publish("fill", (uid, f))

    def users(self):
        current = self.follow
        if not current:
            return
        with connect(
            "wss://api.hyperliquid.xyz/ws", close_timeout=2, open_timeout=8
        ) as ws:
            for a in current.values():
                ws.send(
                    json.dumps(
                        {
                            "method": "subscribe",
                            "subscription": {"type": "userFills", "user": a},
                        }
                    )
                )
            while current == self.follow:
                try:
                    m = json.loads(ws.recv(timeout=10))
                except TimeoutError:
                    ws.send('{"method":"ping"}')
                    continue
                if m.get("channel") == "error":
                    raise ValueError("Subscription")
                if m.get("channel") != "userFills":
                    continue
                d = m["data"]
                self.last["users"] = now()
                if not d.get("isSnapshot"):
                    for f in d["fills"]:
                        if f["coin"] in COINS:
                            self.publish("fill", (self.uid(d["user"]), f))

    def trades(self):
        with connect(
            "wss://api.hyperliquid.xyz/ws", close_timeout=2, open_timeout=8
        ) as ws:
            for c in COINS:
                ws.send(
                    json.dumps(
                        {
                            "method": "subscribe",
                            "subscription": {"type": "trades", "coin": c},
                        }
                    )
                )
            while True:
                m = json.loads(ws.recv(timeout=18))
                if m["channel"] == "error":
                    raise ValueError("Subscription")
                if m["channel"] != "trades":
                    continue
                self.last["trades"] = now()
                self.publish("trades", m["data"])

    def rules(self):
        rows = read("https://api.bybit.eu/v5/market/instruments-info?category=spot")[
            "result"
        ]["list"]
        specs = {}
        for x in rows:
            if x["symbol"].endswith("USDC") and x["status"] == "Trading":
                lot = x["lotSizeFilter"]
                specs[x["symbol"][:-4]] = tuple(
                    float(lot[k])
                    for k in ("basePrecision", "minOrderAmt", "minOrderQty")
                )
        if not specs:
            raise ValueError("Missing rules")
        self.spec = specs
        self.last["rules"] = now()

    def spot(self):
        with self.lock:
            self.books = {}
        with connect(
            "wss://stream.bybit.eu/v5/public/spot", open_timeout=8, close_timeout=2
        ) as ws:
            ws.send(
                json.dumps(
                    {
                        "op": "subscribe",
                        "args": ["orderbook.50." + c + "USDC" for c in COINS],
                    }
                )
            )
            while True:
                m = json.loads(ws.recv(timeout=15))
                if m.get("success") is False:
                    raise ValueError("Subscription")
                if "topic" in m:
                    with self.lock:
                        c = m["data"]["s"][:-4]
                        self.books.setdefault(c, Book()).apply(m)
                        self.last["spot"] = now()

    def quotes(self):
        combined = dict(self.books)
        for c, b in self.fallback.items():
            if c not in combined or b.stamp > combined[c].stamp:
                combined[c] = b
        return combined

    def refresh_books(self):
        with self.lock:
            books = self.quotes()
            stale = [
                c for c in COINS if c not in books or now() - books[c].stamp > 2500
            ]
        for c in stale:
            d = read(
                "https://api.bybit.eu/v5/market/orderbook?category=spot&limit=50&symbol="
                + c
                + "USDC"
            )["result"]
            b = Book()
            b.apply({"type": "snapshot", "ts": d["ts"], "data": d})
            with self.lock:
                self.fallback[c] = b

    def discovery(self):
        d = read("http://discovery:8772/discovery")
        if d["gap"] or abs(now() - d["bar"]) > 85000:
            raise ValueError("Stale")
        self.context = {
            v["symbol"][:-4]: {
                "flow": v["flow"],
                "liq": v["liq"],
                "trend": d["regime"] == "Trend" and (v["move"] or 0) > 0,
            }
            for v in d["live"]
        }
        self.last["context"] = d["bar"]

    def external(self):
        if now() - self.last.get("markets", 0) > 3600000:
            rows = read("https://arbitrum-api.gmxinfra.io/markets")["markets"]
            self.names = {
                x["marketToken"].lower(): x["name"].split("/")[0]
                for x in rows
                if x.get("isListed")
            }
            self.last["markets"] = now()
        data = read(
            "https://gmx-io-628c7d7.dedicated.hyperindex.xyz/v1/graphql",
            {
                "query": '{TradeAction(where:{chainId:{_eq:42161},eventName:{_eq:"OrderExecuted"},orderType:{_in:[2,3]}},order_by:{timestamp:desc},limit:100){timestamp isLong sizeDeltaUsd marketAddress}}'
            },
        )
        agg = Counter()
        for v in data["data"]["TradeAction"]:
            c = self.names.get(v["marketAddress"].lower())
            if c in COINS and 0 <= now() - int(v["timestamp"]) * 1000 <= 300000:
                agg[c] += (
                    (1 if v["isLong"] else -1) * float(v["sizeDeltaUsd"] or 0) / 1e30
                )
        self.gmx = dict(agg)
        self.last["gmx"] = now()

    def dydx(self):
        data = read("https://indexer.dydx.trade/v4/vault/v1/megavault/historicalPnl")[
            "megavaultPnl"
        ]
        row = max(
            data,
            key=lambda x: (
                x["blockHeight"]
                if isinstance(x["blockHeight"], int)
                else int(x["blockHeight"])
            ),
        )
        self.dy = {
            k: row[k] for k in ("totalPnl", "equity", "netTransfers", "blockTime")
        }
        self.last["dydx"] = now()

    def run(self, fn, interval):
        while True:
            try:
                fn()
            except (
                OSError,
                ValueError,
                TypeError,
                KeyError,
                IndexError,
                AttributeError,
                ArithmeticError,
                HTTPException,
                WebSocketException,
                queue.Full,
            ) as exc:
                self.errors[fn.__name__] += 1
                if self.errors[fn.__name__] in (1, 10, 100):
                    print(fn.__name__, type(exc).__name__)
                time.sleep(4 if not isinstance(exc, TimeoutError) else 12)
                if interval >= 600:
                    time.sleep(40)
                    continue
            time.sleep(interval)

    def start(self):
        for target, interval in [
            (self.rules, 3600),
            (self.refresh_books, 1),
            (self.trades, 3),
            (self.spot, 3),
            (self.users, 5),
            (self.positions, 2),
            (self.profiles, 24),
            (self.verify, 1),
            (self.external, 40),
            (self.discovery, 20),
            (self.dydx, 600),
        ]:
            threading.Thread(
                target=self.run, args=(target, interval), daemon=True
            ).start()
