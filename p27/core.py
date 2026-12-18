"""One deterministic ledger for live paper observations and recorded quote replay."""

from decimal import Decimal as D
from .accounts import VENUES, valid

MODES = ("Trend", "Ausbruch")
MAX_AGE = 20000


def initial(venue, capital):
    return dict(
        id=f"{venue}-{capital}",
        venue=venue,
        capital=capital,
        cash=str(capital),
        qty="0",
        fees="0",
        equity=str(capital),
        peak=str(capital),
        dd="0",
        maxDD="0",
        locked=False,
        paused=False,
        pending="",
        revision=1,
        mode="Trend",
        budget=25,
        limit=10,
        entry=None,
        reason="Aufwärmen",
        count=0,
    )


def revise(a, cmd):
    valid(
        isinstance(cmd, dict)
        and set(cmd) == {"id", "revision", "mode", "budget", "limit", "paused"}
    )
    valid(
        cmd["id"] == a["id"]
        and type(cmd["revision"]) is int
        and cmd["revision"] == a["revision"]
    )
    valid(cmd["mode"] in MODES and type(cmd["paused"]) is bool)
    for k, options in (("budget", (10, 25, 50)), ("limit", (5, 10, 15))):
        valid(type(cmd[k]) is int and cmd[k] in options)
    changed = any(cmd[k] != a[k] for k in ("mode", "budget", "limit"))
    valid(not changed or not D(a["qty"]))
    valid(changed or a["paused"] != cmd["paused"])
    a.update(cmd)
    a["revision"] += 1
    if a["pending"] == "buy":
        a["pending"] = ""


def market(history, q, now):
    stamp, bid, size, ask, depth = q
    valid(type(stamp) is int and 0 <= now - stamp <= MAX_AGE)
    b, s, p, t = map(D, (bid, size, ask, depth))
    valid(all(x.is_finite() and x > 0 for x in (b, s, p, t)) and b < p)
    valid(not history or stamp > history[-1][0])
    gap = bool(history and stamp - history[-1][0] > MAX_AGE)
    if gap:
        history.clear()
    fresh = not history or stamp // 60000 != history[-1][0] // 60000
    closes = [D(h[1]) for h in history] if fresh else []
    if not fresh:
        history.pop()
    history.append([stamp, str((b + p) / 2)])
    del history[:-17]
    return gap, closes, b, s, p, t


def strategy(mode, prices):
    if mode == "Trend":
        ratio = sum(prices[-5:]) * 3 / sum(prices[-15:])
        return "buy" if ratio > D("1.001") else "sell" if ratio < D("0.999") else ""
    if prices[-1] > max(prices[-16:-1]):
        return "buy"
    if prices[-1] < min(prices[-6:-1]):
        return "sell"
    return ""


def mark(a, bid):
    value = D(a["cash"]) + D(a["qty"]) * bid
    peak = max(value, D(a["peak"]))
    dd = 1 - value / peak
    a.update(
        equity=str(value), peak=str(peak), dd=str(dd), maxDD=str(max(dd, D(a["maxDD"])))
    )
    if dd * 100 >= a["limit"]:
        a["locked"] = True


def step(a, tick, stamp):
    gap, closes, b, s, p, t = tick
    v = VENUES[a["venue"]]
    fee = D(v["bps"]) / 10000
    mark(a, b)
    qty = D(a["qty"])
    side = a["pending"]
    if gap or (side == "buy" and (a["locked"] or a["paused"])):
        side = a["pending"] = ""
    event = None
    if side:
        buy = side == "buy"
        price, depth = (p, t) if buy else (b, s)
        size = (
            (D(a["cash"]) * a["budget"] / 100 / price).quantize(
                D(v["step"]), rounding="ROUND_DOWN"
            )
            if buy
            else qty
        )
        cost = price * size
        if size > depth or cost < v["minimum"] or (buy and (p - b) / b > D("0.002")):
            a["reason"] = "Tiefe, Spread oder Mindestwert"
            if buy:
                a["pending"] = ""
        else:
            charge = cost * fee
            a.update(
                qty=str(size if buy else 0),
                cash=str(D(a["cash"]) + (-cost if buy else cost) - charge),
                fees=str(D(a["fees"]) + charge),
                entry=str(price) if buy else None,
                pending="",
                count=a["count"] + 1,
                reason="Paper",
            )
            mark(a, b)
            event = dict(
                id=a["id"],
                revision=a["revision"],
                side=side,
                price=str(price),
                size=str(size),
                fee=str(charge),
                stamp=stamp,
                signal=a["signal"],
            )
    if a["locked"]:
        a["reason"] = "Risikolimit"
        if D(a["qty"]) and not a["pending"]:
            a.update(pending="sell", signal=stamp)
    elif gap:
        a["reason"] = "Datenlücke"
    elif closes and len(closes) >= 16 and not a["pending"]:
        signal = strategy(a["mode"], closes)
        a["reason"] = "Beobachten"
        if (signal == "buy" and not D(a["qty"]) and not a["paused"]) or (
            signal == "sell" and D(a["qty"])
        ):
            a.update(pending=signal, signal=stamp, reason="Signal")
    return event
