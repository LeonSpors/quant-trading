"""Local queue estimates. No order endpoints or credentials."""

import math
from collections import deque


class Book:
    def __init__(self):
        self.bids = {}
        self.asks = {}
        self.stamp = 0
        self.update = 0
        self.recent = deque(maxlen=4096)
        self.ids = set()

    def apply(self, message):
        data = message["data"]
        version = int(data["u"])
        reset = message["type"] == "snapshot" or version == 1
        if reset:
            self.bids.clear()
            self.asks.clear()
        elif not self.update:
            raise ValueError("Missing depth snapshot")
        elif version <= self.update:
            return False
        for side, updates in ((self.bids, data["b"]), (self.asks, data["a"])):
            for p, v in updates:
                price, size = float(p), float(v)
                if not 0 < price < math.inf or not 0 <= size < math.inf:
                    raise ValueError("Invalid book")
                if size:
                    side[price] = size
                else:
                    side.pop(price, None)
        self.bid = max(self.bids)
        self.ask = min(self.asks)
        if self.bid >= self.ask:
            raise ValueError("Crossed depth")
        self.stamp = message["ts"]
        self.update = version
        return reset

    def unique(self, trade):
        uid = trade["i"]
        if uid in self.ids or trade.get("BT") or trade.get("RPI"):
            return False
        if len(self.recent) == self.recent.maxlen:
            self.ids.discard(self.recent[0])
        self.recent.append(uid)
        self.ids.add(uid)
        return True

    def sweep(self, qty):
        side = self.asks if qty > 0 else self.bids
        left = abs(qty)
        total = 0.0
        for price in sorted(side, reverse=qty < 0):
            size = min(left, side[price])
            left -= size
            total += size * price
            if left < 1e-10:
                return total / abs(qty)
        return None

    def post(self, symbol, qty, now, ttl, step):
        price = self.bid if qty > 0 else self.ask
        ahead = (self.bids if qty > 0 else self.asks)[price]
        return {
            "symbol": symbol,
            "qty": qty,
            "left": abs(qty),
            "price": price,
            "step": step,
            "ahead": ahead,
            "initial_ahead": ahead,
            "opened": now,
            "expires": now + ttl,
            "update": self.update,
            "book_time": self.stamp,
            "matched": 0.0,
        }


def match(order, trade):
    """Only later opposite taker prints advance the queue. Ignore cancellations."""
    side = 1 if order["qty"] > 0 else -1
    if (
        trade["s"] != order["symbol"]
        or trade["S"] != ("Sell" if side == 1 else "Buy")
        or trade["T"] <= order["opened"] + 150
        or trade["T"] >= order["expires"]
    ):
        return 0.0
    price, size = float(trade["p"]), float(trade["v"])
    if not (0 < price < math.inf and 0 < size < math.inf):
        raise ValueError("Invalid trade")
    edge = (price - order["price"]) * side
    if edge > 0:
        return 0.0
    if edge < 0:
        # A print through the limit clears the earlier price level.
        order["ahead"] = 0.0
    used = min(size, order["ahead"])
    order["ahead"] -= used
    order["matched"] += size - used
    step = order["step"]
    filled = min(order["left"], math.floor(order["matched"] / step + 1e-8) * step)
    order["matched"] -= filled
    order["left"] = round(order["left"] - filled, 10)
    return side * filled
