"""Forward-only diagnostics and independent paper challengers."""

import statistics
import time
from collections import deque, Counter
from decimal import Decimal as D, ROUND_CEILING
from threading import Lock
from urllib.error import HTTPError

from p28.feeds import DAY, COINS

lock = Lock()
reads = deque()
retry = 0
denied = 0


def limited(cost, fn, *args):
    """Rolling gateway allowance for supplemental market and research reads."""
    global retry, denied
    with lock:
        now = time.monotonic()
        while reads and reads[0][0] <= now - 60:
            reads.popleft()
        if now < retry or sum(x[1] for x in reads) + cost > 180:
            denied += 1
            raise TimeoutError("Read budget")
        reads.append((now, cost))
    try:
        return fn(*args)
    except HTTPError as exc:
        if exc.code == 429:
            with lock:
                retry = time.monotonic() + 90
        raise


def activity(fills):
    counts = Counter()
    for f in fills:
        if f["coin"] not in COINS:
            continue
        a = D(f["startPosition"])
        b = a + D(f["sz"]) * (1 if f["side"] == "B" else -1)
        kind = (
            "open"
            if not a
            else "close"
            if not b
            else "flip"
            if a * b < 0
            else "add"
            if abs(b) > abs(a)
            else "reduce"
        )
        counts[kind] += 1
    return dict(counts)


def returns(series, cut):
    values = dict(series["accountValueHistory"])
    end = {}
    for t, pnl in sorted(series["pnlHistory"]):
        if cut - 91 * DAY <= t < cut and t in values:
            end[t // DAY] = t, D(pnl), D(values[t])
    out = {}
    for day, (t, pnl, value) in end.items():
        if day - 1 not in end:
            continue
        prev, base, capital = end[day - 1]
        delta = pnl - base
        # Reject long sampling gaps, nonpositive equity and external cash flows.
        if (
            DAY / 2 <= t - prev <= DAY * 1.5
            and min(value, capital) > 0
            and abs(value - capital - delta) <= max(D(".01"), capital * D(".001"))
        ):
            out[day] = float(delta / capital)
    return out


def windows(daily, cut):
    result = {}
    for n in (30, 60, 90):
        seq = [daily.get(i) for i in range(cut // DAY - n, cut // DAY)]
        if None in seq:
            continue
        peak = value = 1.0
        dd = 0.0
        for r in seq:
            value *= 1 + r
            peak = max(value, peak)
            dd = max(dd, 1 - value / peak)
        wins = [x for x in seq if x > 0]
        result[str(n)] = dict(
            net=value - 1,
            dd=dd,
            stability=len(wins) / n,
            top=max(wins) / sum(wins) if wins else 1,
            adjusted=statistics.mean(seq) / max(0.001, statistics.pstdev(seq)),
        )
    return result


def rank(rows):
    for a, _ in rows:
        a.update(selected=False, exclusion="30 Tage fehlen")
        w = a.get("windows", {}).get("30")
        if not w:
            continue
        leverage = a.get("leverage")
        actions = a.get("actions")
        if leverage is None or actions is None:
            a["exclusion"] = "Daten fehlen"
        elif leverage > 3 or w["dd"] >= 0.12:
            a["exclusion"] = "Risiko"
        elif w["net"] <= 0 or w["top"] > 0.5:
            a["exclusion"] = "Ertrag / Konzentration"
        elif not actions.get("open", 0) + actions.get("flip", 0):
            a["exclusion"] = "Kein Einstieg"
        else:
            # Latency and depth are execution checks, never imputed rank inputs.
            a["quality"] = round(
                25 * min(1, max(0, w["adjusted"]))
                + 20 * (1 - w["dd"] / 0.12)
                + 15 * w["stability"]
                + 10 * (1 - w["top"])
                + 10 * (1 - leverage / 3),
                2,
            )
            a["exclusion"] = ""
    chosen = []
    for a, x in sorted(rows, key=lambda pair: -pair[0].get("quality", -1)):
        if a["exclusion"]:
            continue
        for b, y in chosen:
            keys = sorted(x.keys() & y.keys())[-30:]
            try:
                corr = statistics.correlation(
                    [x[i] for i in keys], [y[i] for i in keys]
                )
            except statistics.StatisticsError:
                corr = 1
            if abs(corr) >= 0.8:
                a["exclusion"] = "Gruppe " + b["alias"]
                break
        else:
            if len(chosen) < 5:
                chosen.append((a, x))
                a["selected"] = True
            else:
                a["exclusion"] = "Rang > 5"


TRIALS = (
    ("Wallet-Limit", "Referenz"),
    ("Kombiniert", "Limit + DD"),
    ("Wallet-Limit", "Dynamischer Pool"),
    ("Ausbruch", "Volatilität"),
    ("Ausbruch", "Kostenfilter"),
    ("Ausbruch", "Marktwahl"),
)


def setup(p, ledger, now):
    if "lab" in p:
        return
    p["lab"] = []
    for mode, label in TRIALS:
        a = ledger(p["region"], p["capital"], mode)
        a.update(
            label=label,
            started=now,
            since=now,
            budget=16,
            limit=12,
            topTwo=[],
            rejects={},
            trial=True,
        )
        p["lab"].append(a)


def minimum(spec, price):
    step = D(spec["step"])
    units = max(D(spec["size"]), D(spec["minimum"]) / price)
    return (units / step).to_integral_value(rounding=ROUND_CEILING) * step * price


def reject(a, reason):
    a["pending"] = None
    a["missed"] += 1
    a["reason"] = reason
    counts = a.setdefault("rejects", {})
    counts[reason] = counts.get(reason, 0) + 1


def choose(a, frames, specs):
    if a["label"] != "Marktwahl" or a["position"] or a["pending"]:
        return
    a["target"] = "BTC"
    k = a["pair"] + "/BTC"
    if (
        k in frames
        and minimum(specs[k], frames[k][1][4])
        > min(D(a["cash"]), D(a["capital"])) * a["budget"] / 100
    ):
        a["target"] = "ETH"


def filter_entry(a, frame, spec):
    if not a["pending"]:
        return
    _, closes, b, _, ask, _ = frame
    spread = (ask - b) / b
    if a["label"] == "Volatilität":
        vol = statistics.pstdev([float(y / x - 1) for x, y in zip(closes, closes[1:])])
        if not 0.0003 <= vol <= 0.003:
            reject(a, "Volatilität")
    elif a["label"] == "Kostenfilter":
        distance = abs(closes[-1] / closes[-2] - 1)
        if distance <= spread + 2 * D(str(spec["bps"])) / 10000:
            reject(a, "Kosten")


def evidence(a, now):
    days = (now - a["started"]) / DAY
    net = float(a["equity"]) - a["capital"]
    adjusted = net - sum(a["topTwo"])
    monthly = (
        (1 + net / a["capital"]) ** (30.4375 / days) - 1
        if days >= 30 and net > -a["capital"]
        else None
    )
    reasons = []
    if days < 30:
        reasons.append("30 Tage")
    if a["closed"] < 50:
        reasons.append("50 Abschlüsse")
    if adjusted <= 0:
        reasons.append("Netto ohne Top 2")
    if float(a["maxDD"]) >= 0.12:
        reasons.append("DD")
    if monthly is not None and monthly < 0.0618:
        reasons.append("Monatsziel")
    if a["exposed"] or a["reason"] == "Funding offen":
        reasons.append("Daten")
    return dict(adjusted=adjusted, monthly=monthly, missing=reasons)
