"""P21: paired chronological replays. No orders, interpolation or generated prices."""

import copy
import hashlib
from datetime import UTC, datetime

from regime_engine import direction, market, move, regime
from risklab_engine import OPS, value
from smart_rules import COINS
from trail_engine import CASES, account, step

RULES = ("Referenz 2×", "Bestätigung 2×", "Referenz 1×", "Bestätigung 1×")
BASE, CONF = RULES[:2]
ADAPTIVE = "Bestätigung flexibel"
GOAL, LIMIT = 0.0618, 0.20


def alias(uid):
    return hashlib.sha256(("p21/" + str(uid)).encode()).hexdigest()[:16]


def new_account(lev):
    a = account(CASES[0], lev, False)
    a.update(costs={"fees": 0.0, "slip": 0.0, "funding": 0.0, "gross": 0.0}, closed=0)
    return a


def fresh(mix=False):
    accounts = {k: new_account(int(k[-2])) for k in RULES}
    if mix:
        accounts[ADAPTIVE] = new_account(2)
    return {
        "accounts": accounts,
        "exclusions": {},
        "pending": [],
        "prior": {},
        "proxy": {},
        "last": {},
        "day": 0,
        "volume": [0, 0],
        "gaps": {},
        "stops": [],
        "signals": {},
        "trades": [],
        "incidents": 0,
        "blocked": 0,
        "mix": {
            "copy": new_account(2),
            "legs": [market(c, 25.0, False, False) for c in ("BTC", "ETH")],
            "controls": {
                k: {"series": [100.0], "peak": 100.0, "dd": 0.0}
                for k in ("Copy + Cash", "Copy + BTC + Cash")
            },
            "series": [100.0],
            "parts": [],
            "peak": 100.0,
            "dd": 0.0,
        }
        if mix
        else None,
    }


def measure(series, dd, final):
    n = len(series) - 1
    monthly = (max(0, series[-1]) / 100) ** (365 / (12 * n)) - 1 if n >= 30 else None
    status = (
        "Offen"
        if not final or monthly is None
        else "Ziel verfehlt"
        if dd >= LIMIT or monthly < GOAL
        else "Weitere Prüfung"
    )
    return {"net": series[-1] / 100 - 1, "dd": dd, "monthly": monthly, "status": status}


def start_day(s, history):
    mix = s["mix"]
    if mix:
        if not s["day"]:
            mix["copy"]["cash"] = 50.0
        for p in mix["legs"]:
            p.update(pending=True, side=direction(p["c"], history[p["c"]]))
        mix["copy"]["budget"] = max(0, value(mix["copy"]))
    for a in [*s["accounts"].values(), *s["exclusions"].values()]:
        a["budget"] = max(0, value(a))


def mark_day(a):
    ops = min(OPS, max(0, value(a)))
    a["cash"] -= ops
    a["ops"] += ops
    a["series"].append(max(0, value(a)))
    a["dd"] = max(a["dd"], 1 - a["series"][-1] / a["peak"])


def close_trade(s, a, rule):
    p = a["journal"].pop()
    for k in a["costs"]:
        a["costs"][k] += p[k]
    a["closed"] += 1
    if rule:
        s["trades"].append(
            dict(
                rule=rule,
                wallet=alias(p["uid"]),
                coin=p["coin"],
                side="Long" if p["side"] > 0 else "Short",
                signal=p["signal"],
                month=datetime.fromtimestamp(p["end"] * 60, UTC).strftime("%Y-%m"),
                **{
                    k: p[k]
                    for k in (
                        "start",
                        "end",
                        "px",
                        "exit",
                        "reason",
                        "gross",
                        "fees",
                        "slip",
                        "funding",
                        "net",
                    )
                },
            )
        )


def gap_check(s, m, bars):
    for c in COINS:
        if m in bars[c]:
            s["last"][c] = m
            continue
        row = s["gaps"].setdefault(
            c,
            {"count": 0, "longest": 0, "exposed": 0, "exit": 0, "entries": 0, "age": 0},
        )
        row["count"] += 1
        age = m - s["last"].get(c, s["first"] - 1)
        row["longest"] = max(row["longest"], age)
        for a in s["accounts"].values():
            p = a["positions"].get("2")
            if p and p["coin"] == c:
                row["exposed"] += 1
                row["age"] = max(row["age"], age)
                row["exit"] += int(bool(p.get("out") or m - p["start"] >= p["hold"]))
                s["incidents"] += 1


def stop_audit(s, p, m, ticks, rule, bars):
    if not ticks:
        return
    c = p["coin"]
    crossing, tid, _ = next(
        x for x in ticks(c, m) if (x[2] - p["threshold"]) * p["side"] <= 0
    )
    t, px, usd = ticks.after(c, crossing, tid)
    s["stops"].append(
        {
            "rule": rule,
            "signal": p["signal"],
            "coin": c,
            "cross": crossing,
            "threshold": p["threshold"],
            "next": t,
            "price": px,
            "usd": usd,
            "delayMs": (m + 1) * 60000 - crossing,
            "nextOpen": bars[c].get(m + 1, [None])[0],
        }
    )


def advance(s, a, m, bars, rates, candidates, final, ticks, rule=None, omit=None):
    before = a["positions"].get("2")
    choices = []
    for sig in candidates:
        e = sig["e"]
        if e[0] == omit:
            continue
        c = e[1]
        if rule:
            entry = sig["audit"]
            entry[rule + " Versuch"] = m
            if before or final:
                entry[rule] = "Belegt" if before else "Ende"
                s["blocked"] += int(bool(before))
            elif c not in s["prior"] or s["prior"][c] <= 0 or m not in bars[c]:
                entry[rule] = "Datenlücke"
                row = s["gaps"].setdefault(
                    c,
                    {
                        "count": 0,
                        "longest": 0,
                        "exposed": 0,
                        "exit": 0,
                        "entries": 0,
                        "age": 0,
                    },
                )
                row["entries"] += 1
                s["incidents"] += 1
            else:
                size = min(a["budget"], max(0, value(a))) * 0.5 * a["lev"]
                entry[rule] = (
                    "Mindestgröße"
                    if size < 10
                    else "Liquidität"
                    if s["prior"][c] < 10 * size
                    else "Anderes Signal"
                )
                if c in s["proxy"] and size >= 10:
                    entry[rule + " Volumen"] = [s["prior"][c], s["proxy"][c], 10 * size]
                    s["volume"][0] += 1
                    s["volume"][1] += int(
                        (s["prior"][c] >= size * 10) != (s["proxy"][c] >= size * 10)
                    )
        choices.append(e)
    # Do not let the shared engine settle a missing final bar at a stale mark.
    settle = final and not (before and m not in bars[before["coin"]])
    step(a, m, bars, rates, {}, choices, (0, 0, 1), s["prior"], ticks, settle)
    p = a["positions"].get("2")
    if p and not before:
        sig = next(x for x in candidates if x["e"][:2] == [p["uid"], p["coin"]])
        p["signal"] = sig["audit"]["id"]
        if rule:
            sig["audit"][rule] = "Einstieg"
            sig["audit"][rule + " UTC"] = m
    if p and rule and p.get("trigger") == m:
        stop_audit(s, p, m, ticks, rule, bars)
    if a["journal"]:
        close_trade(s, a, rule)


def run(
    s,
    start,
    events,
    people,
    bars,
    rates,
    history,
    ticks=None,
    final=False,
    exclusions=False,
    proxy=None,
):
    if any(len(bar) != 5 for series in bars.values() for bar in series.values()):
        raise ValueError("expected OHLC and turnover")
    if s.setdefault("first", start) + 1440 * s["day"] != start:
        raise ValueError("non-consecutive UTC day")
    if ticks:
        for item in s["stops"]:
            if (
                item["next"] is None
                and (start - 1440) * 60000 <= item["cross"] < start * 60000
            ):
                item["next"], item["price"], item["usd"] = ticks.after(
                    item["coin"], item["cross"], -1
                )
            if item["cross"] // 60000 == start - 1:
                item["nextOpen"] = bars[item["coin"]].get(start, [None])[0]
    start_day(s, history)
    mix = s["mix"]
    # Records within the same minute are ordered by fill time, wallet and coin.
    for m in range(start, start + 1440):
        last = final and m == start + 1439
        gap_check(s, m, bars)
        raw, ready, waiting = [], [], []
        for sig in s["pending"]:
            due = sig["m"] + 6
            if m == sig["m"] + 1:
                raw.append(sig)
            if m < due:
                waiting.append(sig)
            elif not s["prior"].get(sig["e"][1]):
                sig["audit"]["confirmation"] = "Datenlücke"
                s["incidents"] += 1
            elif (s["close"][sig["e"][1]] - sig["price"]) * sig["e"][3] > 0:
                sig["audit"]["confirmation"] = "Bestätigt"
                ready.append(sig)
            else:
                sig["audit"]["confirmation"] = "Kein Momentum"
        s["pending"] = waiting
        # Branch before the first eligible entry; every subsequent order is replayed.
        if exclusions and ready and not s["accounts"][CONF]["positions"]:
            for sig in ready:
                uid = sig["e"][0]
                if uid not in s["exclusions"]:
                    s["exclusions"][uid] = copy.deepcopy(s["accounts"][CONF])
        for uid, a in s["exclusions"].items():
            if a["positions"] or ready:
                advance(s, a, m, bars, rates, ready, last, ticks, omit=uid)
        for k, a in s["accounts"].items():
            if k == ADAPTIVE and ready and not a["positions"]:
                side = regime(history["BTC"])
                a["lev"] = 2 if ready[0]["e"][3] * side > 0 else 1
            advance(
                s,
                a,
                m,
                bars,
                rates,
                ready if k.startswith("Best") else raw,
                last,
                ticks,
                k,
            )
        if mix:
            a = mix["copy"]
            advance(s, a, m, bars, rates, ready, last, ticks)
            for p in mix["legs"]:
                c = p["c"]
                bar = bars[c].get(m)
                move(
                    p, bar, rates[c].get(m, 0), s["prior"].get(c, 0), last and bool(bar)
                )
            if m == start + 1439:
                mark_day(a)
                mix["parts"].append([value(a)] + [p["cash"] for p in mix["legs"]])
                mix["series"].append(sum(mix["parts"][-1]))
            v = value(a) + sum(p["cash"] for p in mix["legs"])
            mix["peak"] = max(mix["peak"], v)
            mix["dd"] = max(mix["dd"], 1 - v / mix["peak"])
            for label, control in mix["controls"].items():
                equity = value(a) + (
                    50.0 if label == "Copy + Cash" else 25.0 + mix["legs"][0]["cash"]
                )
                control["peak"] = max(control["peak"], equity)
                control["dd"] = max(control["dd"], 1 - equity / control["peak"])
                if m == start + 1439:
                    control["series"].append(equity)
        for c in COINS:
            bar = bars[c].get(m)
            s["prior"][c] = bar[4] if bar else 0
            if bar:
                s.setdefault("close", {})[c] = bar[3]
            if bar and proxy is not None:
                s["proxy"][c] = proxy[c][m]
            else:
                s["proxy"].pop(c, None)
        for e in events.get(m, []):
            uid, c, before, after, _, _, _, hours, reset = e
            for sig in s["pending"][:]:
                if sig["e"][:2] == e[:2] and (reset or sig["e"][3] * after <= 0):
                    sig["audit"]["confirmation"] = "Quelle beendet"
                    s["pending"].remove(sig)
            if (
                uid in people
                and hours >= 4
                and after
                and (before * after <= 0 or reset)
            ):
                key = f"{m}-{alias(uid)}-{c}"
                row = {
                    "id": key,
                    "minute": m,
                    "wallet": alias(uid),
                    "coin": c,
                    "side": "Long" if after > 0 else "Short",
                }
                s["signals"][key] = row
                if s["prior"][c]:
                    s["pending"].append(
                        {"m": m, "e": e, "price": bars[c][m][3], "audit": row}
                    )
                else:
                    row["confirmation"] = "Datenlücke"
                    s["incidents"] += 1
    for a in [*s["accounts"].values(), *s["exclusions"].values()]:
        mark_day(a)
    s["day"] += 1
