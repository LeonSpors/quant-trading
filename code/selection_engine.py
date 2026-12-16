"""Paired entry tests on the same UTC minutes, fills and operating costs."""

import hashlib
import itertools
import math
from statistics import stdev

import numpy as np
from risklab_engine import OPS, value
from risklab_report import metrics
from trail_engine import CASES, account, rejected, step

RULES = ["Referenz", "Volatilität", "Bestätigung", "Pause", "Positionsgröße"]
AUDIT = ["Einstieg fehlt", "Ausstieg später", "Beides"]
RANDOM = "Zufall"
REPEATS = 100


def fresh(forward=False):
    accounts = []
    for lev in (2, 3):

        def add(rule, mode=CASES[0], seed=None, base=lev):
            a = account(mode, base, False)
            a.update(
                rule=rule,
                base=base,
                seed=seed,
                skips=0,
                until=0,
                count=0,
                gross=0.0,
                cost=0.0,
                stops=0,
                omitted=[],
            )
            accounts.append(a)

        for rule in RULES:
            for case in [CASES[0]] if forward else CASES[:3]:
                add(rule, case)
        for i in range(REPEATS):
            add(RANDOM, seed=i)
        for rule in AUDIT:
            add(rule, CASES[3] if rule == AUDIT[2] else CASES[0])
    return {
        "days": 0,
        "fills": 0,
        "gaps": 0,
        "recent": {},
        "queue": {},
        "accounts": accounts,
        "prices": {},
        "vol": {},
        "signals": [],
        "people": 0,
    }


def skip(seed, e, m):
    key = f"{seed}/{e[0]}/{e[1]}/{m}".encode()
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "big") % 10 == 0


def leverage(a, vol):
    base = a["base"]
    if a["rule"] == RULES[1]:
        # Annualized volatility from 24 completed hourly returns.
        return min(base, 0.6 / max(0.001, vol)) if vol is not None else 1
    if a["rule"] == RULES[4]:
        equity = value(a)
        return base * (
            0.25
            if equity <= 0.85 * a["peak"]
            else 0.5
            if equity <= 0.90 * a["peak"]
            else 1
        )
    return base


def confirmed(s, m, changes):
    ready = []
    waiting = []
    for due, e, px in s["signals"]:
        uid, c, _, after, *_ = e
        update = changes.get((uid, c))
        # The queued opening itself is a reset. Only subsequent changes can cancel it.
        if m > due - 5 and update and (update[3] * after <= 0 or update[8]):
            continue
        if due > m:
            waiting.append([due, e, px])
        elif (
            due == m and s["recent"].get(c) and (s["prices"][c][-1][1] - px) * after > 0
        ):
            ready.append(e)
    s["signals"] = waiting
    return ready


def execute(a, m, bars, rates, changes, choices, s, ticks, last):
    rule = a["rule"]
    p = a["positions"].get("2")
    if not p:
        if not choices or last:
            return
        e = choices[0]
        uid, c = e[:2]
        if (rule == RANDOM and skip(a["seed"], e, m)) or (
            rule == RULES[3] and m < a["until"]
        ):
            a["skips"] += 1
            return
        if rule in (AUDIT[0], AUDIT[2]) and rejected(uid, c, m, "entry"):
            a["omitted"].append([m, c, uid])
            a["skips"] += 1
            if rule == AUDIT[0]:
                return
        a["lev"] = leverage(a, s["vol"].get(c))
        if rule == RULES[1]:
            choices = choices[:1]
    elif rule == AUDIT[1]:
        # Use the original failure schedule exclusively while in a position.
        a["mode"] = CASES[3]
    before = len(a["journal"])
    step(a, m, bars, rates, changes, choices, (0, 0, 1), s["recent"], ticks, last)
    if rule == AUDIT[1]:
        a["mode"] = CASES[0]
    if len(a["journal"]) > before:
        trade = a["journal"][-1]
        a["count"] += 1
        a["gross"] += trade["gross"]
        a["cost"] += trade["gross"] - trade["net"]
        a["stops"] += int(trade["reason"] == "Stop")
        if rule == RULES[3] and trade["net"] < 0:
            a["until"] = trade["end"] + 1440
        if rule == RANDOM:
            a["journal"].clear()


def update_price(s, c, m, b):
    s["recent"][c] = b[4] if b else 0
    if not b:
        return
    hist = s["prices"].setdefault(c, [])
    if m % 60 == 59:
        hist[:] = [v for v in hist if v[0] % 60 == 59][-24:]
        hist.append([m, b[3]])
        s["vol"][c] = (
            stdev(math.log(y[1] / x[1]) for x, y in itertools.pairwise(hist))
            * math.sqrt(8760)
            if len(hist) == 25 and hist[0][0] == m - 1440
            else None
        )
    else:
        if hist and hist[-1][0] % 60 != 59:
            hist.pop()
        hist.append([m, b[3]])


def run(s, start, signals, people, bars, rates, ticks, final=False):
    accounts = s["accounts"]
    for a in accounts:
        a["budget"] = max(0, value(a))
    for m in range(start, start + 1440):
        batch = s["queue"].pop(str(m), [])
        changes = {(e[0], e[1]): e for e, _, _ in batch}
        choices = [e for e, ok, _ in batch if ok]
        ready = confirmed(s, m, changes)
        last = final and m == start + 1439
        for a in accounts:
            execute(
                a,
                m,
                bars,
                rates,
                changes,
                ready if a["rule"] == RULES[2] else choices,
                s,
                ticks,
                last,
            )
        for c, series in bars.items():
            update_price(s, c, m, series.get(m))
        for e in signals.get(m, []):
            uid, c, before, after, _, _, _, hours, reset = e
            ok = bool(
                uid in people
                and hours >= 4
                and after
                and (before * after <= 0 or reset)
            )
            if ok and s["recent"].get(c):
                s["signals"].append([m + 6, e, bars[c][m][3]])
            s["queue"].setdefault(str(m + 1), []).append([e, ok, m])
    for a in accounts:
        cost = min(OPS, max(value(a), 0))
        a["cash"] -= cost
        a["ops"] += cost
        a["series"].append(max(0, value(a)))
        a["dd"] = max(a["dd"], 1 - a["series"][-1] / a["peak"])
    s["days"] += 1
    s["people"] = len(people)
    s["gaps"] += sum(1440 - len(b) for b in bars.values())


def report(a):
    x = metrics(a["series"])
    x.pop("months")
    x.pop("goal")
    x.update(
        rule=a["rule"],
        lev=a["base"],
        case=a["mode"],
        minuteDD=a["dd"],
        trades=a["count"],
        stops=a["stops"],
        skips=a["skips"],
        failures=a["failures"],
        gross=a["gross"],
        cost=a["cost"],
        ops=a["ops"],
        opened=len(a["positions"]),
    )
    x["pass"] = (
        None
        if x["monthly"] is None
        else bool(x["monthly"] >= 0.0618 and a["dd"] < 0.20)
    )
    return x


def snapshot(s):
    rows = [report(a) for a in s["accounts"] if a["rule"] != RANDOM]
    distribution = []
    omitted = []
    for lev in (2, 3):
        group = [a for a in s["accounts"] if a["base"] == lev]
        ref = group[0]
        trials = [a for a in group if a["rule"] == RANDOM]
        nets = [a["series"][-1] / 100 - 1 for a in trials]
        dds = [a["dd"] for a in trials]
        n = s["days"]
        distribution.append(
            {
                "lev": lev,
                "n": len(nets),
                "q": np.quantile(nets, [0.05, 0.5, 0.95]).tolist(),
                "dd": float(np.median(dds)),
                "better": sum(a["series"][-1] > ref["series"][-1] for a in trials),
                "hits": sum(
                    (1 + r) ** (365 / (12 * n)) >= 1.0618 and dd < 0.20
                    for r, dd in zip(nets, dds)
                )
                if n >= 30
                else None,
            }
        )
        for a in group:
            if a["rule"] not in (AUDIT[0], AUDIT[2]):
                continue
            for m, c, uid in a["omitted"]:
                trade = next(
                    (
                        p
                        for p in ref["journal"]
                        if (p["start"], p["coin"], p["uid"]) == (m, c, uid)
                    ),
                    None,
                )
                omitted.append(
                    {
                        "lev": lev,
                        "m": m,
                        "coin": c,
                        "rule": a["rule"],
                        "net": trade["net"] if trade else None,
                    }
                )
    return {
        "days": s["days"],
        "fills": s["fills"],
        "gaps": s["gaps"],
        "people": s["people"],
        "rows": rows,
        "random": distribution,
        "omitted": omitted,
        "accounts": len(s["accounts"]),
    }
