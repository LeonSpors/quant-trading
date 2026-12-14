"""Ten separate virtual ledgers. All order matching happens in memory."""

import math

from lab_book import match
from lab_signals import BLOCK, DAY, NAMES, QUARTER

MAKER = 0.0002
TAKER = 0.00055
CADENCE = [DAY, BLOCK, BLOCK, DAY, QUARTER]


def initial(now):
    return [
        {
            "id": f"{i + 1}{style[0]}",
            "pair": i,
            "name": name,
            "style": style,
            "started": now,
            "cash": 100.0,
            "equity": 100.0,
            "net": 100.0,
            "daily": 0.0,
            "day_base": 100.0,
            "week_base": 100.0,
            "peak": 100.0,
            "dd": 0.0,
            "max_dd": 0.0,
            "fees": 0.0,
            "funding": 0.0,
            "overhead": 0.0,
            "qty": 0.0,
            "entry": 0.0,
            "symbol": None,
            "stop": 0.0,
            "last": now,
            "decision": -1,
            "status": "ready",
            "pending": None,
            "attempts": 0,
            "entries": 0,
            "misses": 0,
            "partial": 0,
            "until": 0,
            "halt": False,
            "signal": None,
            "detail": "",
            "mid": 0.0,
            "paid": now,
        }
        for i, name in enumerate(NAMES)
        for style in ("Maker", "Taker")
    ]


class Lab:
    def __init__(self, accounts):
        self.accounts = accounts
        self.events = []

    def event(self, a, now, reason, **details):
        self.events.append(dict(id=a["id"], t=now, reason=reason, **details))

    def cancel(self, a, now, why):
        order = a["pending"]
        if order:
            if order["left"] == abs(order["qty"]):
                a["misses"] += 1
            else:
                a["partial"] += 1
            self.event(a, now, why, order=order.copy())
            a["pending"] = None

    def fill(self, a, now, qty, px, maker=False, trade=None):
        charge = abs(qty) * px * (MAKER if maker else TAKER)
        if not a["qty"]:
            a["entries"] += 1
        a["entry"] = (a["qty"] * a["entry"] + qty * px) / (a["qty"] + qty)
        a["qty"] = round(a["qty"] + qty, 10)
        a["fees"] += charge
        a["cash"] -= charge
        sign = 1 if qty > 0 else -1
        stop = a["entry"] * (1 - sign * a["distance"])
        a["stop"] = stop if not a["stop"] else sign * max(sign * a["stop"], sign * stop)
        self.event(
            a,
            now,
            "Maker-Fill" if maker else "Taker-Fill",
            qty=qty,
            price=px,
            fee=charge,
            symbol=a["symbol"],
            trade=trade,
            order=a["pending"].copy() if maker else None,
        )

    def prints(self, trade):
        for a in self.accounts:
            order = a["pending"]
            if order and (qty := match(order, trade)):
                self.fill(a, trade["T"], qty, order["price"], True, trade)
                if order["left"] <= 0:
                    a["pending"] = None

    def close(self, a, book, now, why):
        self.cancel(a, now, why)
        q = a["qty"]
        if not q:
            return True
        px = book.sweep(-q)
        if px is None:
            a["status"] = "depth"
            return False
        charge = abs(q) * px * TAKER
        a["cash"] += q * (px - a["entry"]) - charge
        a["fees"] += charge
        self.event(a, now, why, qty=-q, price=px, symbol=a["symbol"], fee=charge)
        a.update(
            qty=0.0,
            entry=0.0,
            stop=0.0,
            symbol=None,
            equity=a["cash"],
            net=a["cash"] - a["overhead"],
        )
        return True

    def mark(self, a, now, book):
        if now // DAY != a["last"] // DAY:
            a["day_base"] = a["net"]
        if (now // DAY + 3) // 7 != (a["last"] // DAY + 3) // 7:
            a["week_base"] = a["net"]
        if book:
            a["mid"] = (book.bid + book.ask) / 2
        a["equity"] = a["cash"] + a["qty"] * (a["mid"] - a["entry"])
        a["overhead"] = (now - a["started"]) * 12 / (365 * DAY)
        a["net"] = a["equity"] - a["overhead"]
        a["peak"] = max(a["peak"], a["net"])
        a["dd"] = 1 - a["net"] / a["peak"]
        a["max_dd"] = max(a["max_dd"], a["dd"])
        a["daily"] = a["net"] / max(0.01, a["day_base"]) - 1
        a["last"] = now

    def tick(self, now, books, model, halt=False):
        for a in self.accounts:
            if a["pending"] and a["pending"]["expires"] <= now:
                self.cancel(a, now, "Abgelaufen")
            if not a["qty"] and not a["pending"]:
                a["symbol"] = None
            book = books.get(a["symbol"])
            if book and now - book.stamp > 4000:
                self.cancel(a, now, "Datenlücke")
                a["status"] = "stale"
                continue
            valid = model and model["at"] // QUARTER == now // QUARTER
            if (
                a["qty"]
                and not valid
                and a["paid"] // a.get("interval", 8 * 3600000)
                < now // a.get("interval", 8 * 3600000)
            ):
                self.cancel(a, now, "Funding")
                a["status"] = "waiting"
                continue
            if a["qty"]:
                if not book:
                    self.cancel(a, now, "Datenlücke")
                    a["status"] = "stale"
                    continue
                # Settlement happens before any decision at the boundary.
                if valid:
                    spec = model["specs"][a["symbol"]]
                    for t, rate in sorted(spec["fund"].items()):
                        if a["paid"] < t <= now:
                            amount = a["qty"] * rate * (book.bid + book.ask) / 2
                            a["funding"] += amount
                            a["cash"] -= amount
                            self.event(
                                a,
                                now,
                                "Funding",
                                amount=amount,
                                symbol=a["symbol"],
                                settlement=t,
                            )
                    a["paid"] = now
            else:
                a["paid"] = now
            self.mark(a, now, book)
            if a["dd"] >= 0.25 or halt:
                a["halt"] = True
            if a["daily"] <= -0.03:
                a["until"] = max(a["until"], (now // DAY + 1) * DAY)
            if a["net"] <= a["week_base"] * 0.93:
                a["until"] = max(a["until"], ((now // DAY + 3) // 7 * 7 + 4) * DAY)
            if a["dd"] >= 0.15 and not a.get("paused_dd"):
                a["until"] = max(a["until"], now + DAY)
                a["paused_dd"] = True
            if a["dd"] < 0.15:
                a["paused_dd"] = False
            if a["halt"] or a["until"] > now:
                if self.close(a, book, now, "Risikostopp"):
                    a["status"] = "halted" if a["halt"] else "paused"
                continue
            if a["qty"]:
                sign = 1 if a["qty"] > 0 else -1
                px = book.bid if sign > 0 else book.ask
                if sign * (px - a["stop"]) <= 0:
                    self.close(a, book, now, "Stop")
                    continue
                a["stop"] = sign * max(
                    sign * a["stop"], sign * px * (1 - sign * a["distance"])
                )
            if not valid:
                a["status"] = "waiting"
                continue
            i = a["pair"]
            slot = now // CADENCE[i]
            a["status"] = "running"
            if a["decision"] == slot:
                continue
            choice = model["choices"][i]
            sym = choice["symbol"]
            side = choice["side"]
            new = books.get(sym)
            if sym and (not new or now - new.stamp > 4000):
                a["status"] = "stale"
                continue
            if (
                a["qty"]
                and (
                    a["symbol"] != sym
                    or a["qty"] * side <= 0
                    or choice.get("daily_exit")
                )
                and not self.close(a, book, now, "Wechsel")
            ):
                continue
            self.cancel(a, now, "Neues Signal")
            a.update(decision=slot, signal=choice.copy(), detail=choice["detail"])
            if a["qty"] or not sym or choice.get("drain"):
                continue
            if new.ask / new.bid > 1.001:
                self.event(a, now, "Spread", symbol=sym)
                continue
            spec = model["specs"][sym]
            step = spec["step"]
            ref = new.ask if side > 0 else new.bid
            distance = choice["stop"]
            risk = 0.005 if a["dd"] >= 0.08 else 0.01
            risk *= choice.get("scale", 1.0)
            size = (
                math.floor(
                    min(3 / 1.003, risk / (distance + 0.0015))
                    * a["equity"]
                    / ref
                    / step
                )
                * step
            )
            if size < spec["min_qty"] or size * new.bid < spec["minimum"]:
                self.event(a, now, "Mindestgröße", symbol=sym)
                continue
            a.update(
                symbol=sym,
                interval=spec["interval"],
                distance=distance,
                mid=(new.bid + new.ask) / 2,
            )
            qty = side * size
            if a["style"] == "Maker":
                a["attempts"] += 1
                a["pending"] = new.post(
                    sym,
                    qty,
                    now,
                    min(
                        QUARTER,
                        (slot + 1) * CADENCE[i] - now,
                        spec["interval"] - now % spec["interval"],
                    ),
                    step,
                )
                self.event(a, now, "Limit", order=a["pending"].copy())
            elif (px := new.sweep(qty)) is not None:
                a["attempts"] += 1
                self.fill(a, now, qty, px)
                self.mark(a, now, new)
            else:
                self.event(a, now, "Markttiefe", symbol=sym)
