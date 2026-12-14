"""Event-driven paper execution. No private API or order transport."""

import math

from lab_book import match
from market_rules import DAY, MINUTE, NAMES, mid, update_evidence, weights

MAKER = 0.0002
TAKER = 0.00055


def initial(t):
    accounts = []
    for i, name in enumerate(NAMES):
        accounts.append(
            {
                "id": i,
                "name": name,
                "legs": {},
                "orders": [],
                "strategy": i,
                "net": 100.0,
                "cash": 100.0,
                "fees": 0.0,
                "funding": 0.0,
                "slippage": 0.0,
                "peak": 100.0,
                "dd": 0.0,
                "max_dd": 0.0,
                "day": t // DAY,
                "base": 100.0,
                "signals": 0,
                "posted": 0,
                "maker": 0,
                "taker": 0,
                "closed": 0,
                "wins": 0,
                "sum": 0.0,
                "squares": 0.0,
                "markouts": 0,
                "adverse": 0,
                "ready": 0,
                "status": "Anlauf",
                "halt": False,
                "paused": False,
                "queued": None,
            }
        )
    return {
        "start": t,
        "updated": t,
        "accounts": accounts,
        "symbols": {},
        "history": [],
        "events": [],
        "marks": [],
        "weights": [0] * 6,
        "regime": "Anlauf",
        "gaps": 0,
        "prints": 0,
        "changes": 0,
        "liquidations": 0,
        "reconnects": 0,
    }


def event(state, t, a, label, s, **values):
    events = state["events"]
    events.append({"t": t, "account": a["id"], "label": label, "symbol": s, **values})
    del events[:-80]


def size(spec, px, budget):
    step = spec["step"]
    qty = math.floor(min(budget / px, spec["max_qty"]) / step) * step
    return qty if qty >= spec["min_qty"] and qty * px >= spec["minimum"] else 0


def post(state, a, t, b, s, q, spec, exit_order=False, target=None):
    order = b.post(s, q, t, 45000 if exit_order else 15000, spec["step"])
    tick = spec["tick"]
    if target:
        # Keep quotes passive and round away from the spread.
        price = (
            min(b.bid, math.floor(target / tick) * tick)
            if q > 0
            else max(b.ask, math.ceil(target / tick) * tick)
        )
        if price <= 0:
            return
        order["price"] = price
        side = b.bids if q > 0 else b.asks
        order["ahead"] = order["initial_ahead"] = sum(
            v for p, v in side.items() if abs(price - p) < tick / 2
        )
        order["through"] = price < min(side) if q > 0 else price > max(side)
    if not exit_order and abs(q) * order["price"] < spec["minimum"]:
        return
    order["exit"] = exit_order
    a["orders"].append(order)
    a["posted"] += 1
    stats = state["symbols"].setdefault(s, {})
    stats["orders"] = stats.get("orders", 0) + 1
    event(state, t, a, "Limit", s, px=order["price"], ahead=order["ahead"])


def fill(state, a, t, s, q, px, b, maker, entry):
    if entry and not a["legs"]:
        a.update(opened=t, before=a["cash"], paid=t)
    fee = abs(q) * px * (MAKER if maker else TAKER)
    a["fees"] += fee
    a["cash"] -= fee
    a["maker" if maker else "taker"] += 1
    if maker:
        stats = state["symbols"].setdefault(s, {})
        stats["fills"] = stats.get("fills", 0) + 1
        state["marks"].append([t + 5000, a["id"], s, q, px])
    else:
        a["slippage"] += q * (px - mid(b))
    if entry:
        a["legs"][s] = {"q": q, "px": px}
    else:
        leg = a["legs"][s]
        a["cash"] -= q * (px - leg["px"])
        leg["q"] = round(leg["q"] + q, 10)
        if not leg["q"]:
            del a["legs"][s]
        if not a["legs"]:
            pnl = a["cash"] - a["before"]
            a["closed"] += 1
            a["wins"] += int(pnl > 0)
            a["sum"] += pnl
            a["squares"] += pnl * pnl
            a["ready"] = t + 30000
            stats = state["symbols"].setdefault(a["symbol"], {})
            stats["closed"] = stats.get("closed", 0) + 1
            stats["pnl"] = stats.get("pnl", 0) + pnl
            state["history"].append(
                {
                    "t": t,
                    "pnl": pnl,
                    "account": a["id"],
                    "strategy": a["strategy"],
                    "regime": a["regime"],
                    "symbol": a["symbol"],
                }
            )
            update_evidence(state.setdefault("evidence", {}), state["history"][-1])
            del state["history"][:-1000]
    event(state, t, a, "Maker" if maker else "Taker", s, px=px, q=q, fee=fee)


def prints(state, b, trade):
    for a in state["accounts"]:
        for order in a["orders"]:
            if order["symbol"] != trade["s"]:
                continue
            if order.get("through") and float(trade["p"]) == order["price"]:
                continue
            q = match(order, trade)
            if q:
                # On first fill cancel the remainder and any opposite quote.
                a["orders"] = []
                fill(
                    state,
                    a,
                    trade["T"],
                    trade["s"],
                    q,
                    order["price"],
                    b,
                    True,
                    not order["exit"],
                )
                if order["exit"] and a["legs"]:
                    a["force"] = True
                break


def fresh(books, s, t):
    return s in books and 0 <= t - books[s].stamp <= 3000


def close(state, a, books, t, why):
    a["orders"] = []
    a["force"] = True
    prices = {}
    for s, leg in a["legs"].items():
        if not fresh(books, s, t):
            return
        px = books[s].sweep(-leg["q"])
        if px is None:
            return
        prices[s] = px
    for s, px in prices.items():
        fill(state, a, t, s, -a["legs"][s]["q"], px, books[s], False, False)
    a["net"] = a["cash"] - a.get("overhead", 0)
    a["status"] = why
    a["force"] = False


def enter(state, a, t, pick, books, specs, weight):
    s = pick["symbol"]
    other = pick["other"]
    names = [s, other] if other else [s]
    if not all(
        fresh(books, k, t)
        and books[k].ask / books[k].bid - 1 < 0.0012
        and specs[k]["interval"] - t % specs[k]["interval"] > 2 * MINUTE
        for k in names
    ):
        return
    risk = pick["risk"]
    budget = min(0.9, 0.004 / risk) * max(0, a["net"]) * weight / len(names)
    qty = {k: size(specs[k], books[k].ask, budget) for k in names}
    if not all(qty.values()):
        return
    a.update(
        symbol=s,
        risk=risk,
        regime=state["regime"],
        strategy=pick["strategy"],
        reason=pick["reason"],
        force=False,
    )
    b = books[s]
    side = pick["side"]
    if other:
        signed = {s: side * qty[s], other: -side * qty[other]}
        notionals = [abs(v) * mid(books[k]) for k, v in signed.items()]
        if min(notionals) < 0.9 * max(notionals):
            return
        prices = {k: books[k].sweep(q) for k, q in signed.items()}
        if None in prices.values():
            return
        if any(abs(q) * prices[k] < specs[k]["minimum"] for k, q in signed.items()):
            return
        for k, q in signed.items():
            fill(state, a, t, k, q, prices[k], books[k], False, True)
        a["net"] = (
            a["cash"]
            - a.get("overhead", 0)
            + sum(q * (mid(books[k]) - prices[k]) for k, q in signed.items())
        )
        a["status"] = "Position"
    elif side:
        post(state, a, t, b, s, side * qty[s], specs[s])
    else:
        for sign in (-1, 1):
            post(
                state,
                a,
                t,
                b,
                s,
                sign * qty[s],
                specs[s],
                target=mid(b) * (1 - sign * risk * 0.35),
            )


def pulse(state, t, books, specs, radar, halt=False):
    state["updated"] = t
    for due, i, s, q, px in state["marks"][:]:
        if due > t:
            continue
        state["marks"].remove([due, i, s, q, px])
        if t - due <= 3000 and fresh(books, s, t):
            a = state["accounts"][i]
            a["markouts"] += 1
            a["adverse"] += int((mid(books[s]) - px) * q < 0)
    for a in state["accounts"]:
        legs = a["legs"]
        if a["day"] != t // DAY:
            a.update(day=t // DAY, base=a["net"], paused=False)
        if halt:
            a["halt"] = True
        a["orders"] = [
            o for o in a["orders"] if o["expires"] > t and fresh(books, o["symbol"], t)
        ]
        if any(not fresh(books, s, t) for s in legs):
            a.update(status="Datenlücke", orders=[], queued=None)
            continue
        pnl = notional = 0
        for s, leg in legs.items():
            px = mid(books[s])
            pnl += (px - leg["px"]) * leg["q"]
            notional += leg["px"] * abs(leg["q"])
            spec = specs[s]
            count = t // spec["interval"] - a["paid"] // spec["interval"]
            if count:
                amount = count * px * leg["q"] * spec["rate"]
                a["cash"] -= amount
                a["funding"] += amount
                event(state, t, a, "Funding geschätzt", s, fee=amount)
        a["paid"] = t
        a["overhead"] = max(0, t - state["start"]) * 12 / (365 * DAY)
        a["net"] = a["cash"] + pnl - a["overhead"]
        a["peak"] = max(a["peak"], a["net"])
        a["dd"] = 1 - a["net"] / a["peak"]
        a["max_dd"] = max(a["max_dd"], a["dd"])
        if a["dd"] >= 0.12:
            a["halt"] = True
        if a["net"] <= a["base"] * 0.97:
            a["paused"] = True
        if a["paused"] or a["halt"]:
            a.update(status="Risikostopp", orders=[], queued=None)
            if legs:
                close(state, a, books, t, "Risikostopp")
            continue
        if legs:
            a["status"] = "Position"
            s = a["symbol"]
            age = t - a["opened"]
            move = pnl / notional
            target = max(0.0015, 0.65 * a["risk"])
            z = radar.get(s, {}).get("z")
            resolved = (
                len(legs) == 2
                and z is not None
                and (z * legs[s]["q"] >= 0 or abs(z) < 0.4)
            )
            funding = any(
                specs[k]["interval"] - t % specs[k]["interval"] <= MINUTE for k in legs
            )
            if (
                a["force"]
                or move <= -a["risk"]
                or age >= 15 * MINUTE
                or funding
                or resolved
                or (len(legs) == 2 and move >= target)
            ):
                close(state, a, books, t, "Ausstieg")
            elif len(legs) == 1 and not a["orders"]:
                leg = legs[s]
                price = leg["px"] * (1 + math.copysign(target, leg["q"]))
                post(state, a, t, books[s], s, -leg["q"], specs[s], True, price)
        elif a["orders"]:
            a["status"] = "Limit"
            for o in a["orders"]:
                b = books[o["symbol"]]
                if b.ask / b.bid - 1 > 0.0012 or abs(mid(b) / o["price"] - 1) > 0.003:
                    a["orders"] = []
                    break
        elif a["queued"]:
            p = a["queued"]
            a["queued"] = None
            if 0 < t - p["at"] <= 2500:
                enter(state, a, t, p, books, specs, p["weight"])
        else:
            a["status"] = "Wartet"


def queue(state, picks, t, regime):
    state["regime"] = regime
    state["weights"] = weights(state.get("evidence", {}), regime, t // DAY)
    eligible = [i for i, p in enumerate(picks) if p and state["weights"][i] > 0]
    best = max(eligible, key=lambda i: state["weights"][i], default=None)
    for i, a in enumerate(state["accounts"]):
        k = best if i == 6 else i
        if k is None or not picks[k] or a["halt"] or a["paused"]:
            continue
        a["signals"] += 1
        if a["legs"] or a["orders"] or a["ready"] > t or a["queued"]:
            continue
        a["queued"] = {
            **picks[k],
            "at": t,
            "strategy": k,
            "weight": state["weights"][k] if i == 6 else 1,
        }
