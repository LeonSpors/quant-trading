"""Forward-only comparison accounts and bounded, non-executable hypotheses."""

import math

from lab_signals import request

DAY = 86400
ETH = "ETHUSDT"
WINDOW = 30 * DAY
BASE = {"family": "trend", "lookback": 15, "threshold": 20, "duration": 30, "stop": 50}
CHOICES = {
    "family": ["trend", "reversal", "breakout"],
    "lookback": [15, 30, 60],
    "threshold": [10, 20, 40],
    "duration": [15, 30, 60],
    "stop": [30, 50, 80],
}


def validate(rule):
    if set(rule) != set(CHOICES) or any(
        type(rule[k]) != type(v[0]) or rule[k] not in v for k, v in CHOICES.items()
    ):
        raise ValueError("Unknown rule")
    return rule


def similar(rule, existing):
    return any(
        other["family"] == rule["family"]
        and sum(rule[k] != other[k] for k in CHOICES) <= 1
        for other in [BASE, *existing]
    )


def public_quote(spec, t):
    x = request("tickers", ETH)[0]
    lot = spec["lotSizeFilter"]
    bid, ask = float(x["bid1Price"]), float(x["ask1Price"])
    if not 0 < bid <= ask or ask / bid > 1.01:
        raise ValueError("Invalid price")
    return {
        "t": t,
        "bid": bid,
        "ask": ask,
        "mid": (bid + ask) / 2,
        "depth": min(float(x["bid1Size"]), float(x["ask1Size"])),
        "period": int(spec["fundingInterval"]) * 60,
        "rate": float(x["fundingRate"]),
        "due": int(x["nextFundingTime"]) // 1000,
        "step": float(lot["qtyStep"]),
        "minimum": float(lot["minNotionalValue"]),
        "minqty": float(lot["minOrderQty"]),
    }


def account(start):
    return {
        "start": start,
        "qty": 0,
        "gross": 0,
        "fees": 0,
        "funding": 0,
        "slip": 0,
        "ops": 0,
        "closed": 0,
        "wins": 0,
        "skipped": 0,
        "dd": 0,
        "peak": 100,
        "pending": None,
        "mark": 0,
        "exit": False,
        "net": 100,
    }


def signal(rule, prices):
    n = rule["lookback"]
    if len(prices) < n + 1:
        return 0
    tail = prices[-n - 1 :]
    diff = tail[-1] / tail[0] - 1
    if abs(diff) < rule["threshold"] / 10000:
        return 0
    if rule["family"] == "breakout" and min(tail[:-1]) <= tail[-1] <= max(tail[:-1]):
        return 0
    return (1 if diff > 0 else -1) * (-1 if rule["family"] == "reversal" else 1)


def step(a, x, rule, side=0, factor=1):
    t = x["t"]
    mid = x["mid"]
    qty = a["qty"]
    if qty and a["due"] <= t:
        a["funding"] += qty * mid * a["rate"]
        a["due"] = max(x["due"], a["due"] + x["period"])
    if qty and x["due"] == a["due"]:
        a["rate"] = x["rate"]

    def fill(q):
        px = (x["ask"] if q > 0 else x["bid"]) * (1 + math.copysign(0.0001, q))
        a["slip"] += q * (px - mid)
        a["fees"] += abs(q) * px * 0.00055

    if a["exit"] and qty and t > a["exit"] and abs(qty) <= x["depth"]:
        fill(-qty)
        a["gross"] += qty * (mid - a["entry"])
        a["closed"] += 1
        a["wins"] += int(
            a["gross"] - a["fees"] - a["slip"] - a["funding"] > a["before"]
        )
        a.update(qty=0, exit=False)
    elif qty:
        if (mid / a["entry"] - 1) * (1 if qty > 0 else -1) <= -rule[
            "stop"
        ] / 10000 or t - a["opened"] >= 60 * rule["duration"]:
            a["exit"] = a["exit"] or t
    elif a["pending"] and t > a["pending"][0]:
        stamp, weight = a["pending"]
        size = (
            math.floor(
                max(0, min(100, a["net"])) * 0.5 * abs(weight) / x["ask"] / x["step"]
            )
            * x["step"]
        )
        if (
            t - stamp <= 60
            and x["minqty"] <= size <= x["depth"]
            and size * x["bid"] >= x["minimum"]
            and x["due"] > t
        ):
            a.update(
                entry=mid,
                opened=t,
                qty=math.copysign(size, weight),
                rate=x["rate"],
                due=x["due"],
                before=a["gross"] - a["fees"] - a["slip"] - a["funding"],
            )
            fill(a["qty"])
        else:
            a["skipped"] += 1
        a["pending"] = None
    elif side and factor:
        a["pending"] = [t, side * factor]
    elif side:
        a["skipped"] += 1
    a["mark"] = a["qty"] * (mid - a.get("entry", mid))
    a["ops"] = 12 * max(0, t - a["start"]) / (365 * DAY)
    a["net"] = (
        100 + a["gross"] + a["mark"] - a["slip"] - a["fees"] - a["funding"] - a["ops"]
    )
    a["peak"] = max(a["peak"], a["net"])
    a["dd"] = max(a["dd"], 1 - a["net"] / a["peak"])


def new_state():
    return {
        "history": [],
        "trials": [],
        "accounts": [],
        "missed": 0,
        "paired": 0,
        "last": 0,
    }


def propose(s, t, rule, title, approved):
    validate(rule)
    if similar(rule, [v["rule"] for v in s["trials"]]):
        status = "Duplikat"
    elif not approved:
        status = "Verworfen"
    else:
        status = "Beobachtung"
    s["trials"].append(
        {
            "title": title,
            "start": t,
            "status": status,
            "rule": rule,
            "books": [account(t), account(t)] if status == "Beobachtung" else [],
            "results": [],
            "gaps": 0,
        }
    )


def advance(s, x, context):
    t = x["t"]
    gap = s["last"] and t - s["last"] > 60
    if gap:
        s["history"] = []
    s["last"] = t
    h = s["history"]
    minute = t // 60
    fresh = not h or minute != h[-1][0]
    if fresh:
        h.append([minute, x["mid"]])
    s["history"] = h[-61:]
    prices = [v[1] for v in s["history"]]
    decision = fresh and minute % 60 == 0
    valid = context and 0 <= t - context["time"] < 13 * 3600
    if valid and not s["accounts"]:
        s["accounts"] = [account(t) for _ in range(3)]
    if s["accounts"]:
        side = signal(BASE, prices) if decision else 0
        if side:
            s["paired" if valid else "missed"] += 1
        factors = (
            [1, context["exposure"] / 100, int(context["allow"])] if valid else [0] * 3
        )
        for a, factor in zip(s["accounts"], factors):
            if not valid and a["pending"]:
                a["skipped"] += 1
                a["pending"] = None
            step(a, x, BASE, side, factor)
    for trial in s["trials"]:
        if not trial["books"]:
            continue
        if gap:
            trial["gaps"] += 1
        start = trial["start"] + len(trial["results"]) * WINDOW
        if t >= start + WINDOW:
            trial["results"].append(trial["books"])
            if len(trial["results"]) == 1:
                trial["status"] = "Versiegelt"
                trial["books"] = [account(start + WINDOW), account(start + WINDOW)]
            else:
                trial["books"] = []
                trial["status"] = "Abgeschlossen" if not trial["gaps"] else "Datenlücke"
            continue
        for a, rule in zip(trial["books"], [trial["rule"], BASE]):
            side = signal(rule, prices) if decision and t - start < WINDOW - 7200 else 0
            step(a, x, rule, side)


def view(s, api):
    def metrics(a):
        return {
            **{
                k: a[k]
                for k in (
                    "start",
                    "fees",
                    "slip",
                    "funding",
                    "closed",
                    "wins",
                    "dd",
                    "ops",
                    "net",
                    "mark",
                    "skipped",
                )
            },
            "gross": a["gross"] + a["mark"],
            "trading": a["net"] + a["ops"] - 100,
            "operational": a["net"] - 100,
            "standalone": a["net"] - 100 - api,
        }

    trials = []
    for v in s["trials"]:
        periods = v["results"] + ([v["books"]] if v["status"] == "Beobachtung" else [])
        trials.append(
            {
                "title": v["title"],
                "rule": v["rule"],
                "status": v["status"],
                "start": v["start"],
                "periods": [[metrics(a) for a in pair] for pair in periods],
            }
        )
    return {
        "accounts": [metrics(a) for a in s["accounts"]],
        "trials": trials,
        "paired": s["paired"],
        "missed": s["missed"],
        "last": s["last"],
    }
