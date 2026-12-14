"""Event driven paper ledger. Independent sleeves, never submit orders."""

import math

from profit_rules import MIN, OPERATING, WINDOW, decision, registry


def account():
    return {
        "gross": 0,
        "maker": 0,
        "taker": 0,
        "slip": 0,
        "funding": 0,
        "ops": 0,
        "signals": 0,
        "accepted": 0,
        "orders": 0,
        "fills": 0,
        "wins": 0,
        "closed": 0,
        "small": 0,
        "misses": 0,
        "missed": 0,
        "avoided": 0,
        "adverse": 0,
        "partial": 0,
        "forced": 0,
        "mae": 0,
        "mfe": 0,
        "peak": 0,
        "dd": 0,
        "active": None,
        "shadow": None,
    }


def books():
    return {v["id"]: [account(), account()] for v in registry()}


def earned(a):
    return a["gross"] - a["maker"] - a["taker"] - a["slip"] - a["funding"]


def mark(a, q):
    trade = a["active"]
    if not trade:
        return 0
    return sum(
        leg["qty"] * (q[s]["mid"] - leg["mid"])
        for s, leg in trade["legs"].items()
        if leg["qty"]
    )


def floor_size(q, step):
    return round(math.floor(q / step + 1e-9) * step, 12)


def plan(key, a, p, q, t, capital, stress):
    side, ok = decision(key, p)
    if not side:
        return
    a["signals"] += 1
    if not ok or a["active"] or a["shadow"]:
        return
    a["accepted"] += 1
    equity = capital + earned(a) - a["ops"]
    budget = min(capital, equity) * (0.8 if len(side) > 1 else 0.5) / len(side)
    if budget <= 0:
        return
    legs = {}
    for s, direction in side.items():
        if s not in q:
            return
        x = q[s]
        size = floor_size(budget / x["mid"], x["step"])
        if size < x["minqty"] or size * x["bid"] < x["minimum"]:
            a["small"] += 1
            return
        legs[s] = {
            "target": size * direction,
            "qty": 0,
            "mid": x["mid"],
            "step": x["step"],
        }
    if key == "2.5":
        size = min(abs(x["target"]) for x in legs.values())
        for s, x in legs.items():
            if (
                abs(floor_size(size, x["step"]) - size) > 1e-10
                or size * q[s]["bid"] < q[s]["minimum"]
                or size < q[s]["minqty"]
            ):
                a["small"] += 1
                return
            x["target"] = math.copysign(size, x["target"])
    if len(side) > 1:
        long = sum(v["target"] * v["mid"] for v in legs.values() if v["target"] > 0)
        short = -sum(v["target"] * v["mid"] for v in legs.values() if v["target"] < 0)
        if min(long, short) < 0.9 * max(long, short):
            a["small"] += 1
            return
    a["orders"] += 1
    a["active"] = {
        "key": key,
        "start": t,
        "stage": "entry",
        "legs": legs,
        "stress": stress,
        "wait": t + (1500 if stress else 250),
        "vol": p["vol"],
        "before": earned(a),
        "high": 0,
        "low": 0,
        "half": False,
        "order": None,
    }
    if len(legs) == 1:
        s = next(iter(legs))
        a["shadow"] = {"s": s, "t": t, "qty": legs[s]["target"], "px": q[s]["mid"]}


def sweep(x, qty):
    remain = abs(qty)
    total = 0
    for px, size in x["asks"] if qty > 0 else x["bids"]:
        part = min(size, remain)
        total += part * px
        remain -= part
        if remain < 1e-10:
            return total / abs(qty)
    return None


def fees(a, t, s, qty, px, maker):
    k = "maker" if maker else "taker"
    rate = 0.001 if s.startswith("@") else 0.0002 if maker else 0.00055
    a[k] += abs(qty) * px * rate * (2 if t["stress"] else 1)


def transact(a, q, amounts, limit=None):
    tr = a["active"]
    opening = tr["stage"] == "entry"
    prices = {}
    for s, v in amounts.items():
        x = q[s]
        px = limit or sweep(x, v)
        if px is None:
            return False
        if opening and not limit and abs(v) * px < x["minimum"]:
            return False
        if not limit:
            px *= 1 + math.copysign(0.0004 if tr["stress"] else 0.0001, v)
        prices[s] = px
    for s, v in amounts.items():
        leg = tr["legs"][s]
        x = q[s]
        px = prices[s]
        fees(a, tr, s, v, px, limit is not None)
        mid = x["mid"]
        a["slip"] += v * (px - mid)
        if opening:
            old = leg["qty"]
            leg["mid"] = (mid * v + leg["mid"] * old) / (v + old)
            leg.update(due=x["due"], rate=x["rate"])
            if a["shadow"]:
                a["shadow"]["qty"] = round(a["shadow"]["qty"] - v, 12)
        else:
            a["gross"] -= v * (mid - leg["mid"])
        leg["qty"] = round(leg["qty"] + v, 12)
    return True


def limit_order(x, v, t):
    side = x["bids"] if v > 0 else x["asks"]
    return {
        "px": side[0][0],
        "ahead": side[0][1],
        "start": t,
        "cursor": t + 150,
        "volume": 0,
    }


def match(order, x, v, until):
    sign = 1 if v > 0 else -1
    cursor = order["cursor"]
    for stamp, px, size, sell in x["prints"]:
        if (
            not cursor < stamp <= until
            or sell != (v > 0)
            or (px - order["px"]) * sign > 0
        ):
            continue
        if (px - order["px"]) * sign < 0:
            order["ahead"] = 0
        used = min(order["ahead"], size)
        order["ahead"] -= used
        order["volume"] += size - used
        order["cursor"] = max(order["cursor"], stamp)
    qty = min(abs(v), floor_size(order["volume"], x["step"]))
    order["volume"] -= qty
    return qty * sign


def execute(a, q, t):
    tr = a["active"]
    key = tr["key"]
    entry = tr["stage"] == "entry"
    amounts = {
        s: (leg["target"] - leg["qty"] if entry else -leg["qty"])
        for s, leg in tr["legs"].items()
    }
    if tr["stage"] == "partial":
        s = next(iter(amounts))
        v = amounts[s]
        part = floor_size(abs(v) / 2, q[s]["step"])
        if part < q[s]["minqty"] or part * q[s]["mid"] < q[s]["minimum"]:
            a["small"] += 1
            tr["stage"] = "open"
            return
        if transact(a, q, {s: math.copysign(part, v)}):
            tr["stage"] = "open"
        return
    passive = (entry and (key.startswith(("0.", "1.")))) or (
        not entry and key in ("0.1", "0.2")
    )
    if passive:
        s = next(iter(amounts))
        x = q[s]
        v = amounts[s]
        if not tr["order"]:
            tr["order"] = limit_order(x, v, t)
            return
        order = tr["order"]
        ttl = (60 if key == "0.4" else 15) * 1000 if entry else 45000
        expiry = tr["posted"] + ttl
        size = match(order, x, v, min(t, expiry))
        if size:
            transact(a, q, {s: size}, order["px"])
        left = round(v - size, 12)
        if left and t < expiry:
            if key == "0.3" and t - order["start"] >= 3000:
                tr["order"] = limit_order(x, left, t)
            return
        if left and not entry:
            if key == "0.1":
                tr.update(order=None, posted=t)
                return
            if not transact(a, q, {s: left}):
                return
            a["forced"] += 1
        if entry and left:
            if not tr["legs"][s]["qty"]:
                a["misses"] += 1
                a["active"] = None
                return
            a["partial"] += 1
    elif not transact(a, q, amounts):
        if entry and t - tr["start"] >= 15000:
            a["misses"] += 1
            a["active"] = None
        return
    if entry:
        a["fills"] += 1
        tr.update(
            stage="open",
            order=None,
            opened=t,
            notional=sum(abs(x["qty"]) * x["mid"] for x in tr["legs"].values()),
            checked=False,
        )
    else:
        a["closed"] += 1
        a["wins"] += int(earned(a) > tr["before"])
        a["mfe"] += tr["high"]
        a["mae"] += tr["low"]
        a["active"] = None


def trigger(tr, ret, elapsed, reversed_signal):
    key = tr["key"]
    if elapsed >= 30 * MIN:
        return "exit"
    if key == "3.3":
        return None
    risk = min(0.015, max(0.002, tr["vol"] * math.sqrt(15))) if key == "3.1" else 0.005
    if ret <= -risk:
        return "exit"
    if key == "3.2":
        return "exit" if tr["high"] - ret >= risk else None
    if key == "3.4":
        return "exit" if reversed_signal else None
    if key == "3.5" and not tr["half"] and ret >= risk:
        tr["half"] = True
        return "partial"
    return "exit" if ret >= 2 * risk else None


def tick(a, q, t, elapsed, capital, signals):
    a["ops"] = OPERATING * elapsed / WINDOW
    shadow = a["shadow"]
    if shadow and t >= shadow["t"] + 30 * MIN and shadow["s"] in q:
        change = shadow["qty"] * (q[shadow["s"]]["mid"] - shadow["px"])
        a["missed"] += max(0, change)
        a["avoided"] += max(0, -change)
        a["shadow"] = None
    tr = a["active"]
    if tr and tr["stage"] == "entry" and not tr["order"] and t - tr["start"] > 15000:
        a["misses"] += 1
        a["active"] = None
        return False
    if tr and tr["legs"].keys() <= q.keys():
        for s, leg in tr["legs"].items():
            x = q[s]
            if leg["qty"] and leg["due"]:
                if t >= leg["due"]:
                    a["funding"] += leg["qty"] * x["mark"] * leg["rate"]
                    leg["due"] = max(leg["due"] + x["period"], x["due"])
                if x["due"] == leg["due"]:
                    leg["rate"] = x["rate"]
        if tr["stage"] == "open":
            ret = mark(a, q) / tr["notional"]
            tr["high"] = max(tr["high"], ret)
            tr["low"] = min(tr["low"], ret)
            if not tr["checked"] and t - tr["opened"] >= 10000:
                tr["checked"] = True
                a["adverse"] += int(ret < 0)
            s = next(iter(tr["legs"]))
            flip = signals.get(s, {}).get("change", 0) * tr["legs"][s]["qty"] < 0
            stage = trigger(tr, ret, t - tr["opened"], flip)
            if stage:
                tr.update(
                    stage=stage, wait=t + (1500 if tr["stress"] else 250), order=None
                )
        elif all(q[s]["ts"] > tr["wait"] for s in tr["legs"]):
            if not tr["order"]:
                tr["posted"] = t
            execute(a, q, t)
    if a["active"] and not a["active"]["legs"].keys() <= q.keys():
        return False
    a["floating"] = mark(a, q)
    delta = earned(a) + a["floating"] - a["ops"]
    a["peak"] = max(a["peak"], delta)
    a["dd"] = max(a["dd"], (a["peak"] - delta) / (capital + a["peak"]))
    return True
