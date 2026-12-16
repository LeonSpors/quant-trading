"""Paper-only trailing exits. All timestamps are UTC epoch minutes unless marked ms."""

import hashlib
from functools import lru_cache

from risklab_engine import HOLDS, OPS, allocation, charge, finish, new, stop, value
from risklab_report import bootstrap, metrics

CASES = [
    "Folgeminute",
    "Tick +1 s",
    "Kosten ×2",
    "Ausfall 10 %",
    "Stresskurs",
    "Phase 17",
]
PRIMARY = (CASES[0], 3, False)


def account(case, lev, mix, slot=2):
    a = new()["accounts"][0]
    a.update(mode=case, lev=lev, mix=mix, slot=slot, failures=0)
    return a


def fresh(forward=False):
    return {
        "days": 0,
        "fills": 0,
        "gaps": 0,
        "recent": {},
        "queue": {},
        "people": 0,
        "accounts": [account(*PRIMARY)]
        if forward
        else [
            account(c, l, m) for c in CASES for l in (1, 2, 3) for m in (False, True)
        ],
        "legs": [] if forward else [account(CASES[0], 3, False, i) for i in range(3)],
    }


def rejected(uid, coin, minute, kind):
    return (
        int(hashlib.sha256(f"{uid}/{coin}/{minute}/{kind}".encode()).hexdigest(), 16)
        % 10
        == 0
    )


def tick_lookup(db):
    @lru_cache(maxsize=256)
    def minute(c, m):
        return db.execute(
            """select distinct t,tid,px from fills where c=? and t>=? and t<? order by t,tid""",
            [c, m * 60000, (m + 1) * 60000],
        ).fetchall()

    return minute


def execute_stop(p, case, bar, m, ticks):
    # The stop active in this candle is fixed before inspecting its range.
    trigger = stop(p, "Trailing", bar)
    if trigger is None:
        return None
    p["trigger"] = m
    p["threshold"] = p["limit"]
    if case == "Phase 17":
        return trigger
    if case == "Stresskurs":
        return bar[2] if p["side"] == 1 else bar[1]
    if case == "Tick +1 s":
        prints = ticks(p["coin"], m)
        crossing = next(t for t, _, px in prints if (px - p["limit"]) * p["side"] <= 0)
        p["due"] = crossing + 1000
        for t, _, px in prints:
            if t >= p["due"]:
                p["fill_ms"] = t
                return px
    p["out"] = "Stop"
    return None


def step(a, m, bars, rates, changes, choices, weights, prior, ticks, last):
    pos = a["positions"]
    case = a["mode"]
    for i, w in enumerate(weights):
        if not a["mix"]:
            if i != a["slot"]:
                continue
            w = 1.0
        k = str(i)
        p = pos.get(k)
        if p:
            c = p["coin"]
            volume = prior[c]
            bar = bars[c].get(m)
            if m % 60 == 0:
                fee = p["q"] * p["mark"] * rates[c][m]
                p["funding"] += fee
                a["cash"] -= fee
            change = changes.get((p["uid"], c))
            if i == 0 and change and (change[3] * p["side"] <= 0 or change[8]):
                p.setdefault("out", "Quelle")
            if i and m >= p["start"] + HOLDS[i]:
                p.setdefault("out", "Zeit")
            if not bar or not bar[4]:
                if last:
                    finish(a, k, m, p["mark"], 0, "Letzter Kurs")
                continue
            if p.get("out"):
                if (
                    not last
                    and case == "Ausfall 10 %"
                    and rejected(p["uid"], c, m, "exit")
                ):
                    a["failures"] += 1
                    p["mark"] = bar[3]
                    continue
                px = bar[0]
                if "due" in p:
                    hit = next(
                        ((t, x) for t, _, x in ticks(c, m) if t >= p["due"]), None
                    )
                    if hit:
                        p["fill_ms"], px = hit
                    elif not last:
                        p["mark"] = bar[3]
                        continue
                    else:
                        px = bar[3]
                finish(a, k, m, px, volume, p["out"])
                continue
        elif not last:
            for uid, c, _, after, *_ in choices:
                if case == "Ausfall 10 %" and rejected(uid, c, m, "entry"):
                    a["failures"] += 1
                    break
                volume = prior.get(c, 0)
                cap = min(a["budget"], max(0, value(a))) * 0.5 * a["lev"]
                size = min(
                    cap * w, cap - sum(abs(v["mark"] * v["q"]) for v in pos.values())
                )
                if size < 10 or volume < size * 10:
                    a["miss"] += 1
                    continue
                bar = bars[c].get(m)
                if not bar or not bar[4]:
                    a["miss"] += 1
                    break
                px = bar[0]
                side = 1 if after > 0 else -1
                p = {
                    "uid": uid,
                    "coin": c,
                    "side": side,
                    "start": m,
                    "px": px,
                    "mark": px,
                    "q": side * size / px,
                    "hold": HOLDS[i],
                    "fees": 0.0,
                    "slip": 0.0,
                    "funding": 0.0,
                    "realised": 0.0,
                    "limit": px * (1 - 0.05 * side),
                }
                pos[k] = p
                charge(a, p, p["q"], px, volume)
                break
        if p:
            px = execute_stop(p, case, bar, m, ticks)
            p["mark"] = bar[3]
            if px is not None:
                finish(a, k, m, px, volume, "Stop")
            elif last:
                finish(a, k, m + 1, bar[3], bar[4], "Ende")
    v = value(a)
    a["peak"] = max(a["peak"], v)
    a["dd"] = max(a["dd"], min(1, 1 - v / a["peak"]))
    if pos and v <= 0.1 * sum(abs(p["mark"] * p["q"]) for p in pos.values()):
        for p in pos.values():
            p["out"] = "Margin"


def run(s, start, signals, people, bars, rates, ticks, final=False):
    weights = allocation([a["series"] for a in s["legs"]]) if s["legs"] else [0, 0, 1]
    s["weights"] = weights
    accounts = s["accounts"] + s["legs"]
    for a in accounts:
        a["budget"] = max(0, value(a))
    for m in range(start, start + 1440):
        batch = s["queue"].pop(str(m), [])
        changes = {(e[0], e[1]): e for e, _, _ in batch}
        choices = [e for e, ok, _ in batch if ok]
        for a in accounts:
            step(
                a,
                m,
                bars,
                rates,
                changes,
                choices,
                weights,
                s["recent"],
                ticks,
                final and m == start + 1439,
            )
        for c, series in bars.items():
            b = series.get(m)
            s["recent"][c] = b[4] if b else 0
        for e in signals.get(m, []):
            uid, _, before, after, _, _, _, hours, reset = e
            ok = bool(
                uid in people
                and hours >= 4
                and after
                and (before * after <= 0 or reset)
            )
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


def result(a):
    trades = a["journal"]
    stops = [t for t in trades if t["reason"] == "Stop"]
    series = a["series"]
    summary = metrics(series)
    summary.pop("months")
    summary.pop("goal")
    return dict(
        **summary,
        case=a["mode"],
        lev=a["lev"],
        mix=a["mix"],
        minuteDD=a["dd"],
        closed=len(trades),
        opened=len(a["positions"]),
        miss=a["miss"],
        failures=a["failures"],
        stops=len(stops),
        gap=sum((t["threshold"] - t["exit"]) * t["q"] for t in stops),
        gross=sum(t["gross"] for t in trades),
        fees=sum(t["fees"] for t in trades),
        slip=sum(t["slip"] for t in trades),
        funding=sum(t["funding"] for t in trades),
        ops=a["ops"],
        latest=stops[-10:][::-1],
        mc=bootstrap(series) if len(series) == 366 else None,
    )


def snapshot(s):
    return {
        **{
            k: s.get(k)
            for k in ("days", "fills", "gaps", "seconds", "people", "weights")
        },
        "rows": [result(a) for a in s["accounts"]],
    }
