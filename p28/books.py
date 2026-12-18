"""Independent, unlevered-notional long/short paper comparisons."""

from decimal import Decimal as D, ROUND_DOWN
from p27.core import strategy
from .feeds import VENUES, DAY

RULES = (
    "Wallet",
    "Wallet-Limit",
    "DD-Bremse",
    "Kombiniert",
    "Nur Long",
    "Nur Short",
    "Pool 24",
    "Trend",
    "Ausbruch",
)
TECH = ("Trend", "Ausbruch")


def books():
    return [
        dict(
            id=f"{venue}-{capital}-{rule}",
            venue=venue,
            capital=capital,
            mode=rule,
            cash=str(capital),
            equity=str(capital),
            peak=str(capital),
            dd="0",
            maxDD="0",
            fees="0",
            funding="0",
            pending=None,
            position=None,
            closed=0,
            scaled=0,
            missed=0,
            locked=False,
            last={},
            exposed=0,
            reason="Beobachten",
        )
        for venue in VENUES
        for capital in (120, 200)
        for rule in RULES
    ]


def scale(a, uid, t):
    result = D(1)
    if (
        a["mode"] in ("Wallet-Limit", "Kombiniert")
        and uid in a["last"]
        and t - a["last"][uid] < 30 * DAY
    ):
        result /= 2
    if a["mode"] in ("DD-Bremse", "Kombiniert"):
        dd = D(a["dd"])
        result *= D("0.25") if dd >= D(".15") else D(".5") if dd >= D(".10") else 1
    return result


def offer(a, s, now):
    if a["locked"] or a["position"] or a["pending"]:
        return
    mode = a["mode"]
    if mode in TECH and s["alias"] != mode:
        return
    if mode not in TECH and (
        s["alias"] in TECH or (not s["eligible"] and mode != "Pool 24")
    ):
        return
    if (mode == "Nur Long" and s["direction"] < 0) or (
        mode == "Nur Short" and s["direction"] > 0
    ):
        return
    a.update(pending=dict(s, at=now), reason="Bestätigt")


def mark(a, mid):
    p = a["position"]
    equity = D(a["cash"])
    if p:
        equity += D(p["qty"]) * (mid - D(p["price"]))
    peak = max(D(a["peak"]), equity)
    dd = 1 - equity / peak
    a.update(
        equity=str(equity),
        peak=str(peak),
        dd=str(dd),
        maxDD=str(max(dd, D(a["maxDD"]))),
    )
    if dd >= D(a.get("limit", 19)) / 100:
        a["locked"] = True


def step(a, coin, frame, t, spec, rates):
    gap, closes, b, bsize, p, psize = frame
    pos = a["position"]
    mid = (b + p) / 2
    if pos and pos["coin"] != coin:
        return
    if gap:
        if pos:
            a["exposed"] += 1
        if a["pending"] and a["pending"]["coin"] == coin:
            a.update(pending=None, reason="Datenlücke")
            a["missed"] += 1
    event = None
    if pos:
        qty = D(pos["qty"])
        if a["reason"] == "Funding offen":
            a["reason"] = "Long" if qty > 0 else "Short"
        while pos["due"] <= t:
            pos.setdefault("settlement", str(mid))
            if pos["due"] not in rates:
                mark(a, mid)
                a["reason"] = "Funding offen"
                return
            cost = qty * D(pos["settlement"]) * D(rates[pos["due"]])
            a.update(cash=str(D(a["cash"]) - cost), funding=str(D(a["funding"]) + cost))
            pos["due"] += spec["interval"]
            pos.pop("settlement", None)
        mark(a, mid)
        if pos.get("exit") and t > pos["exit"]:
            if abs(qty) > (bsize if qty > 0 else psize):
                a["reason"] = "Tiefe fehlt"
                return
            price = b if qty > 0 else p
            fee = abs(qty) * price * D(str(spec["bps"])) / 10000
            net = qty * (price - D(pos["price"])) - fee
            a.update(
                cash=str(D(a["cash"]) + net),
                fees=str(D(a["fees"]) + fee),
                position=None,
                closed=a["closed"] + 1,
                reason="Geschlossen",
            )
            mark(a, mid)
            return dict(
                id=a["id"],
                coin=coin,
                stamp=t,
                kind="Exit",
                alias=pos["alias"],
                qty=str(-qty),
                price=str(price),
                fee=str(fee),
            )
        stop = D(pos["stop"])
        if a["locked"] or (mid - stop) * qty <= 0 or t - pos["start"] >= 7 * DAY:
            pos.setdefault("exit", t)
            a["reason"] = "Ausstieg"
        else:
            pos["stop"] = str(
                max(stop, mid * D(".95")) if qty > 0 else min(stop, mid * D("1.05"))
            )
    s = a["pending"]
    if s and s["coin"] == coin and t > s["at"]:
        a["pending"] = None
        long = s["direction"] == 1
        price, depth = (p, psize) if long else (b, bsize)
        factor = scale(a, s["alias"], t)
        budget = min(D(a["cash"]), D(a["capital"])) * factor
        budget = budget * a["budget"] / 100 if "budget" in a else budget / 2
        step_size = D(spec["step"])
        size = (budget / price / step_size).to_integral_value(
            rounding=ROUND_DOWN
        ) * step_size
        reason = (
            "Signal abgelaufen"
            if t - s["at"] > 30000
            else "Spread"
            if (p - b) / b > D(".002")
            else "Tiefe"
            if size > depth
            else "Mindestmenge"
            if size < D(spec["size"])
            else "Mindestwert"
            if price * size < D(spec["minimum"])
            else None
        )
        if reason in ("Tiefe", "Spread") and s.get("retryBook"):
            s["retry"] = reason
            a.update(pending=s, reason=reason)
            return
        if reason:
            counts = a.setdefault("rejects", {})
            counts[reason] = counts.get(reason, 0) + 1
            a.update(missed=a["missed"] + 1, reason=reason)
            return
        fee = size * price * D(str(spec["bps"])) / 10000
        q = size * s["direction"]
        a["last"][s["alias"]] = t
        a.update(
            position=dict(
                start=t,
                coin=coin,
                alias=s["alias"],
                price=str(price),
                qty=str(q),
                stop=str(price * (D(".95") if long else D("1.05"))),
                due=(t // spec["interval"] + 1) * spec["interval"],
            ),
            scaled=a["scaled"] + int(factor < 1),
            fees=str(D(a["fees"]) + fee),
            cash=str(D(a["cash"]) - fee),
            reason="Long" if long else "Short",
        )
        mark(a, mid)
        event = dict(
            id=a["id"],
            coin=coin,
            stamp=t,
            kind=a["reason"],
            alias=s["alias"],
            qty=str(q),
            price=str(price),
            fee=str(fee),
        )
    if coin == a.get("target", "BTC") and a["mode"] in TECH and len(closes) >= 16:
        signal = strategy(a["mode"], closes)
        if signal:
            direction = 1 if signal == "buy" else -1
            if pos and D(pos["qty"]) * direction < 0:
                pos.setdefault("exit", t)
            elif not pos:
                offer(
                    a, dict(alias=a["mode"], coin=coin, direction=direction, stamp=t), t
                )
    return event
