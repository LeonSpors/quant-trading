"""Paper-only ETHUSDT linear perpetual, USD and USDT at par."""

import itertools
import math
from statistics import mean, pstdev

HOUR = 3600000
DAY = HOUR * 24
FEE = 0.00055
SLIP = 0.0002


def signal(bars):
    """Four-hour regime and hourly breakout or reversion, closed data only."""
    prices = [b["c"] for b in bars]
    four = [b["c"] for b in bars if (b["t"] + HOUR) % (4 * HOUR) == 0]
    if len(four) < 120:
        raise ValueError("Insufficient warm-up")
    p = prices[-1]
    atr = (
        sum(
            max(b["h"], a["c"]) - min(b["l"], a["c"])
            for a, b in zip(bars[-25:-1], bars[-24:])
        )
        / 24
    )
    distance = max(0.005 * p, atr * 2)
    if atr / p > 0.025 or atr / p < 0.001:
        return "volatile" if atr / p > 0.025 else "range", "cash", 0, distance
    trend = sum(four[-30:]) * 4 / sum(four[-120:]) - 1
    if abs(trend) > 0.02:
        long = trend > 0
        extreme = (
            max(b["h"] for b in bars[-25:-1])
            if long
            else min(b["l"] for b in bars[-25:-1])
        )
        enter = p > extreme if long else p < extreme
        return (
            ("up" if long else "down"),
            "trend",
            (1 if long else -1) if enter else 0,
            distance,
        )
    z = (p - mean(prices[-24:])) / max(0.01, pstdev(prices[-24:]))
    return "range", "range", (-1 if z > 2 else 1 if z < -2 else 0), distance


def account(now, monthly):
    return {
        "started": now,
        "updated": 0,
        "last_bar": 0,
        "status": "starting",
        "price": 0,
        "regime": "unknown",
        "strategy": "cash",
        "initial": 100.0,
        "cash": 100.0,
        "equity": 100.0,
        "net": 100.0,
        "peak": 100.0,
        "day_base": 100.0,
        "week_base": 100.0,
        "fees": 0.0,
        "funding": 0.0,
        "monthly": monthly,
        "overhead": 0.0,
        "drawdown": 0.0,
        "daily": 0.0,
        "leverage": 0.0,
        "position": 0.0,
        "entry": 0.0,
        "stop": 0.0,
        "target": 0.0,
        "pause_until": 0,
        "halt": False,
        "decision": 0,
        "paid": 0,
        "opened": 0,
        "held_rule": "cash",
    }


class Broker:
    def __init__(self, state, now, bid, ask):
        if not (math.isfinite(ask) and 0 < bid <= ask):
            raise ValueError("Invalid book")
        self.s = state
        self.now = now
        self.bid, self.ask = bid, ask
        self.orders = []
        self.alerts = []
        self.closed = False

    def mark(self):
        s = self.s
        q = s["position"]
        mid = (self.ask + self.bid) / 2
        eq = s["cash"] + q * (mid - s["entry"])
        cost = (self.now - s["started"]) * s["monthly"] * 12 / (365 * DAY)
        net = eq - cost
        peak = max(s["peak"], net)
        s.update(
            price=mid,
            equity=eq,
            overhead=cost,
            net=net,
            peak=peak,
            drawdown=1 - net / peak,
            daily=(net - s["day_base"]) / max(0.01, s["day_base"]),
            leverage=abs(q) * mid / max(0.01, eq),
        )

    def trade(self, qty, reason, reference=None):
        s = self.s
        px = reference if reference is not None else (self.ask if qty > 0 else self.bid)
        px *= 1 + math.copysign(SLIP, qty)
        fee = abs(qty) * px * FEE
        s["fees"] += fee
        s["cash"] -= fee
        if s["position"]:
            s["cash"] += s["position"] * (px - s["entry"])
            s.update(position=0.0, entry=0.0, stop=0.0, target=0.0, held_rule="cash")
            self.closed = True
        else:
            s.update(position=qty, entry=px, opened=self.now, held_rule=s["strategy"])
        self.orders.append(
            {"t": self.now, "quantity": qty, "price": px, "fee": fee, "reason": reason}
        )
        self.alerts.append(f"{reason} · {qty:+.2f} ETH · {px:.2f} USDT")
        self.mark()

    def guard(self, manual):
        s = self.s
        self.mark()
        if manual or s["drawdown"] >= 0.25 or s["equity"] <= 0:
            if not s["halt"]:
                self.alerts.append("Notstopp aktiv")
            s["halt"] = True
        week = (self.now // DAY + 3) // 7
        until = s["pause_until"]
        if s["daily"] <= -0.03:
            until = max(until, (self.now // DAY + 1) * DAY)
        if s["net"] <= s["week_base"] * 0.93:
            until = max(until, ((week + 1) * 7 - 3) * DAY)
        if s["drawdown"] >= 0.15 and not s["halt"] and not s.get("dd_pause"):
            until = max(until, self.now + DAY)
            s["dd_pause"] = True
        if s["drawdown"] < 0.15:
            s["dd_pause"] = False
        if until > s["pause_until"]:
            self.alerts.append("Risikopause aktiv")
        s["pause_until"] = until
        status = "halted" if s["halt"] else "paused" if self.now < until else "running"
        s["status"] = status
        if status != "running" and s["position"]:
            self.trade(-s["position"], "Risikostopp")
        return status == "running"

    def protect(self, low, high, opening=None):
        s = self.s
        q = s["position"]
        if not q:
            return
        stop, target = s["stop"], s["target"]
        hit_stop = low <= stop if q > 0 else high >= stop
        hit_target = high >= target if q > 0 else low <= target
        if hit_stop or hit_target:
            price = None
            if opening is not None:
                price = stop if hit_stop else target
                if hit_stop:
                    price = min(opening, stop) if q > 0 else max(opening, stop)
            self.trade(-q, "Stop" if hit_stop else "Ziel", price)

    def settle(self, t, rate, price):
        s = self.s
        if t > s["paid"] and t % (HOUR * 8) == 0:
            if s["position"] and s["opened"] < t:
                amount = s["position"] * price * rate
                s["funding"] += amount
                s["cash"] -= amount
            s["paid"] = t

    def step(self, bars, rate=0.0, manual=False, review=True, retrospective=True):
        s = self.s
        boundary = bars[-1]["t"] + HOUR
        if (
            boundary != self.now // HOUR * HOUR
            or self.now < s["updated"]
            or (
                review
                and any(b["t"] - a["t"] != HOUR for a, b in itertools.pairwise(bars))
            )
            or (s["last_bar"] and bars[0]["t"] > s["last_bar"])
        ):
            raise ValueError("Stale or incomplete candles")
        previous = s["updated"] or self.now
        if previous // DAY != self.now // DAY:
            s["day_base"] = s["net"]
        if (previous // DAY + 3) // 7 != (self.now // DAY + 3) // 7:
            s["week_base"] = s["net"]
        if boundary != s["last_bar"]:
            for b in bars:
                if b["t"] < s["last_bar"]:
                    continue
                self.settle(b["t"], b["funding"], b["o"])
                # Never use the pre-entry range of a partially observed candle.
                if retrospective and s["position"] and b["t"] >= s["opened"]:
                    self.protect(b["l"], b["h"], b["o"])
            self.settle(boundary, rate, bars[-1]["c"])
            s["last_bar"] = boundary
        px = self.bid if s["position"] > 0 else self.ask
        self.protect(px, px)
        allowed = self.guard(manual)
        if review and s["decision"] != boundary:
            regime, rule, side, d = signal(bars)
            if rule != s["strategy"]:
                self.alerts.append(f"Strategie · {rule}")
            s.update(regime=regime, strategy=rule, decision=boundary)
            q = s["position"]
            if q:
                if (
                    rule != s["held_rule"]
                    or (rule == "trend" and (q > 0) != (regime == "up"))
                    or q * side < 0
                ):
                    self.trade(-q, "Wechsel")
                elif rule == "trend":
                    s["stop"] = (
                        max(s["stop"], self.bid - d)
                        if q > 0
                        else min(s["stop"], self.ask + d)
                    )
            if (
                allowed
                and not self.closed
                and not s["position"]
                and side
                and self.ask - self.bid <= self.bid * 0.001
                and self.now - boundary <= 5 * 60000
            ):
                ref = self.ask if side > 0 else self.bid
                qty = (
                    math.floor(
                        100
                        * min(
                            s["equity"] * 0.01 / (d + 2 * (FEE + SLIP) * ref),
                            s["equity"] * 3 / (ref * 1.003),
                        )
                    )
                    / 100
                )
                if qty * ref >= 5:
                    self.trade(side * qty, "Einstieg")
                    s.update(
                        stop=s["entry"] - side * d, target=s["entry"] + side * 2 * d
                    )
        s["updated"] = self.now
        self.mark()
        return s
