"""Chronological paper books. All times are UTC minutes except day stamps (ms)."""

from collections import defaultdict

from history_wallet import MIN
from mirror_data import COINS, events
from p21_engine import alias, mark_day, measure, new_account
from regime_engine import regime
from risklab_engine import value
from trail_engine import step

BASE, FLEX, CAP, CASH, BRAKE = (
    "Bestätigung 2×",
    "Flexibel",
    "Wallet-Limit",
    "50 % Cash",
    "DD-Bremse",
)
CORE = [BASE, FLEX, CAP, CASH, BRAKE]
RULES = CORE + ["Nur Long", "Nur Short"] + ["Ohne " + c for c in COINS]
PHASES = {-1: "Abwärts", 0: "Neutral / Schock", 1: "Aufwärts"}


def book(rules):
    accounts = {}
    for rule in rules:
        a = new_account(2)
        a.update(last={}, scaled=0, exposed=0, missed=0)
        if rule == CASH:
            a.update(cash=50.0, peak=50.0)
        accounts[rule] = a
    return {
        "accounts": accounts,
        "queue": [],
        "prior": {},
        "close": {},
        "days": 0,
        "trades": [],
        "missing": 0,
        "signals": 0,
        "confirmed": 0,
    }


def candidates(s, batch, people, start, bars):
    # Confirm at the close of minute +5. Only then can +6 use the next open.
    for m in range(start, start + 1440):
        ready = []
        waiting = []
        for t, e, price in s["queue"]:
            coin = e[1]
            if m < t + 6:
                waiting.append([t, e, price])
            elif not s["prior"].get(coin):
                s["missing"] += 1
            elif (s["close"][coin] - price) * e[3] > 0:
                ready.append(e)
        s["confirmed"] += len(ready)
        yield m, ready
        for c in COINS:
            bar = bars[c].get(m)
            s["prior"][c] = bar[4] if bar else 0
            if bar:
                s["close"][c] = bar[3]
        for e in batch.get(m, []):
            uid, c, before, after = e[:4]
            waiting = [
                x
                for x in waiting
                if not (x[1][:2] == e[:2] and (e[8] or x[1][3] * after <= 0))
            ]
            if uid in people and after and (before * after <= 0 or e[8]):
                s["signals"] += 1
                if s["prior"][c]:
                    waiting.append([m, e, bars[c][m][3]])
                else:
                    s["missing"] += 1
        s["queue"] = waiting


def accept(rule, e):
    if rule == "Nur Long":
        return e[3] > 0
    if rule == "Nur Short":
        return e[3] < 0
    return rule != "Ohne " + e[1]


def advance(s, rule, a, m, ready, bars, rates, trend, last):
    pos = a["positions"].get("2")
    if not pos and not ready:
        return
    if pos:
        choices = []
        if not bars[pos["coin"]].get(m, [0] * 5)[4]:
            a["exposed"] += 1
            last = False  # no closing a position on a stale mark
    else:
        choices = [e for e in ready if accept(rule, e)]
        if not choices or last:
            return
        if any(
            not s["prior"].get(e[1]) or not bars[e[1]].get(m, [0] * 5)[4]
            for e in choices
        ):
            a["missed"] += 1
        # Same first-candidate convention as the archived flexible control.
        a["lev"] = 2 if rule == BASE or choices[0][3] * trend > 0 else 1
        scale = 1.0
        if rule == BRAKE:
            dd = 1 - value(a) / a["peak"]
            scale = 0.25 if dd >= 0.15 else 0.5 if dd >= 0.10 else 1.0
        if rule == CAP:
            # Size and filter one candidate at a time; a skipped order must not
            # transfer its wallet's limit to the next candidate.
            for e in choices:
                scale = 0.5 if m - a["last"].get(e[0], -(10**9)) < 43200 else 1.0
                lev = 2 if e[3] * trend > 0 else 1
                size = min(value(a), a["budget"]) * 0.5 * lev * scale
                if size >= 10 and s["prior"].get(e[1], 0) >= 10 * size:
                    a["lev"] = lev
                    choices = [e]
                    break
            else:
                return
        a["lev"] *= scale
    step(a, m, bars, rates, {}, choices, (0, 0, 1), s["prior"], None, last)
    now = a["positions"].get("2")
    if now and not pos:
        now.update(phase=PHASES[trend], lev=a["lev"])
        a["last"][now["uid"]] = m
        a["scaled"] += int(scale < 1)
    if a["journal"]:
        p = a["journal"].pop()
        a["closed"] += 1
        s["trades"].append(
            dict(
                rule=rule,
                wallet=alias(p["uid"]),
                side="Long" if p["side"] > 0 else "Short",
                **{
                    k: p[k]
                    for k in (
                        "coin",
                        "start",
                        "end",
                        "net",
                        "gross",
                        "fees",
                        "slip",
                        "funding",
                        "phase",
                        "lev",
                        "reason",
                    )
                },
            )
        )


def replay(db, runs, day, bars, rates, history):
    pool = {}
    for s, people, _ in runs:
        pool.update(people)
        for _, e, _ in s["queue"]:
            pool.setdefault(e[0], [None, 0, 0])
    batch = events(db, {"accounts": [], "pending": []}, pool)
    trend = regime(history)
    for s, people, final in runs:
        accounts = s["accounts"]
        for a in accounts.values():
            a["budget"] = max(0, value(a))
        for m, ready in candidates(s, batch, people, day // MIN, bars):
            for rule, a in accounts.items():
                advance(
                    s,
                    rule,
                    a,
                    m,
                    ready,
                    bars,
                    rates,
                    trend,
                    final and m == day // MIN + 1439,
                )
                if rule == CASH:
                    total = value(a) + 50
                    a["totalPeak"] = max(a.get("totalPeak", 100.0), total)
                    a["totalDD"] = max(a.get("totalDD", 0), 1 - total / a["totalPeak"])
        for rule, a in accounts.items():
            mark_day(a)
            if rule == CASH:
                a["series"][-1] += 50
                a["totalDD"] = max(a["totalDD"], 1 - a["series"][-1] / a["totalPeak"])
        s["days"] += 1


def breakdown(trades, field):
    groups = defaultdict(list)
    for t in trades:
        groups[t[field]].append(t["net"])
    return [
        {"name": k, "trades": len(v), "wins": sum(x > 0 for x in v), "net": sum(v)}
        for k, v in sorted(groups.items())
    ]


def concentration(trades):
    winners = sorted([x for x in trades if x["net"] > 0], key=lambda t: -t["net"])
    top = sum(x["net"] for x in winners[:2])
    net = sum(x["net"] for x in trades)
    positive = sum(x["net"] for x in winners)
    return {
        "net": net,
        "top": top,
        "share": top / positive if positive else None,
        "remaining": net - top,
        "winners": winners[:3],
        "groups": {
            k: breakdown(trades, k)
            for k in ("wallet", "side", "coin", "phase")
            if trades and k in trades[0]
        },
    }


def report(s, details=False):
    rows = []
    for rule, a in s["accounts"].items():
        dd = a.get("totalDD", a["dd"])
        closed = [t for t in s["trades"] if t["rule"] == rule]
        if (
            not a["positions"]
            and abs(sum(t["net"] for t in closed) - a["ops"] + 100 - a["series"][-1])
            > 1e-6
        ):
            raise ValueError("unreconciled ledger")
        r = measure(a["series"], dd, False)
        r.pop("status")
        rows.append(
            dict(
                rule=rule,
                **r,
                trades=a["closed"],
                open=len(a["positions"]),
                scaled=a["scaled"],
                gaps=a["exposed"] + a["missed"] + s["missing"],
                ops=a["ops"],
                series=a["series"],
            )
        )
    out = {
        "days": s["days"],
        "rows": rows,
        "signals": s["signals"],
        "confirmed": s["confirmed"],
    }
    if details:
        out["analysis"] = {
            k: concentration([t for t in s["trades"] if t["rule"] == k])
            for k in [BASE, FLEX, CAP]
        }
        out["trades"] = s["trades"]
    return out


def choose(blocks):
    # Freeze before the first test minute. Never select on a test block.
    if len(blocks) < 2:
        return None
    train = blocks[-2:]
    scores = {}
    for rule in CORE:
        rows = [next(r for r in x["daily"] if r["rule"] == rule) for x in train]
        if any(r["open"] for r in rows) or not sum(r["trades"] for r in rows):
            continue
        scores[rule] = (
            (1 + rows[0]["net"]) * (1 + rows[1]["net"]) - 1 - max(r["dd"] for r in rows)
        )
    return {
        "start": train[0]["start"],
        "scores": scores,
        "rule": max(scores, key=scores.get) if scores else None,
    }
