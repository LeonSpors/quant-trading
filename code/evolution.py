"""Bounded rule evolution and prospective paper tournaments."""

import json
import math
from concurrent.futures import ThreadPoolExecutor
from random import Random
from statistics import mean

from lab_research import (
    BASE,
    TARGET,
    TEST,
    TRAIN,
    WARM,
    features,
    history,
    replay,
    signal,
)
from lab_signals import DAY, SYMBOLS

GENES = {
    "kind": ("Ausbruch", "Stärke", "Rücklauf", "Funding", "Trend", "Adaptiv"),
    "length": (12, 24, 42, 60, 84),
    "width": (0.5, 0.6, 0.8, 1.0, 1.2),
    "threshold": (0.01, 0.02, 0.03),
    "filter": ("Alle", "Trend", "Seitwärts", "Ruhig"),
    "exit": ("Folgestopp", "Tagesausstieg"),
}
PAIRS = ("1", "4")
FLOW = {"kind": "Orderfluss", "pressure": 0.25}


def regime(stats):
    _, vol, trend = stats["BTCUSDT"]
    return "Turbulent" if vol > 0.045 else "Trend" if abs(trend) > 0.02 else "Seitwärts"


def decide(rule, stats, rates):
    if "filter" not in rule:
        return signal(rule, stats)
    market = regime(stats)
    mode = rule["filter"]
    kind = rule["kind"]
    if kind == "Adaptiv":
        kind = {"Trend": "Stärke", "Seitwärts": "Rücklauf", "Turbulent": "Ausbruch"}[
            market
        ]
    flat = {"symbol": None, "side": 0, "stop": 0.01, "detail": market + " · " + kind}
    if mode not in ("Alle", market) and not (mode == "Ruhig" and market != "Turbulent"):
        return flat
    n = rule["length"]
    threshold = rule["threshold"]
    changes = {s: p[-1] / p[-1 - n] - 1 for s, (p, _, _) in stats.items()}
    center = mean(changes.values())
    best = 0
    choice = flat
    for s, (p, vol, trend) in stats.items():
        change = changes[s]
        side = 1 if change > 0 else -1
        score = abs(change) / vol
        if kind == "Trend":
            if trend * side <= threshold:
                continue
        elif kind == "Stärke":
            diff = change - center
            if diff * side < threshold:
                continue
            score = abs(diff) / vol
        elif kind == "Ausbruch":
            window = p[-n - 1 : -1]
            if min(window) <= p[-1] <= max(window) or abs(change) < threshold:
                continue
        elif kind == "Rücklauf":
            stretch = p[-1] / mean(p[-n:]) - 1
            if abs(stretch) < max(threshold, vol) or abs(trend) > 0.04:
                continue
            side = -1 if stretch > 0 else 1
            score = abs(stretch) / vol
        elif kind == "Funding":
            rate = rates.get(s)
            if rate is None or abs(rate) < threshold / 100 or rate * change <= 0:
                continue
            side = -side
            score *= abs(rate) * 10000
        else:
            raise ValueError("Invalid rule")
        if score > best:
            best = score
            choice = {
                **flat,
                "symbol": s,
                "side": side,
                "stop": min(0.06, max(0.0075, rule["width"] * vol)),
                "daily_exit": rule["exit"] == "Tagesausstieg",
                "scale": 0.75,
            }
    return choice


def breed(day, evaluate, inherited=()):
    rng = Random(day)
    rows = []

    def add(rule, g, parents):
        if any(x["rule"] == rule for x in rows):
            return
        rows.append(
            {
                "id": len(rows) + 1,
                "rule": rule,
                "generation": g,
                "parents": parents,
                **evaluate(rule),
            }
        )

    for kind in GENES["kind"]:
        for n in (12, 24, 42, 84):
            add(
                {
                    "kind": kind,
                    "length": n,
                    "threshold": 0.01 * (1 + day % 3),
                    "width": 0.6,
                    "filter": "Alle",
                    "exit": "Folgestopp",
                },
                0,
                [],
            )
    for old in inherited[:2]:
        add(old["rule"], 0, [f"Vortag #{old['id']}"])
    seeds = len(rows)
    for g in (1, 2):
        elite = sorted(rows, key=fitness, reverse=True)[:8]
        for _ in range(120):
            a, b = rng.sample(elite, 2)
            rule = {key: rng.choice((a, b))["rule"][key] for key in GENES}
            key = rng.choice(list(GENES))
            rule[key] = rng.choice([v for v in GENES[key] if v != rule[key]])
            add(rule, g, [a["id"], b["id"]])
            if len(rows) >= seeds + 12 * g:
                break
    return sorted(rows, key=fitness, reverse=True)


def fitness(row):
    t = row["train"]
    return (t["entries"] >= 15, t["net"] - t["dd"])


def observed(days, pair, after):
    rates = []
    for d in days:
        if not d["complete"] or d["day"] * DAY < after:
            continue
        values = [a["daily"] for a in d["ranking"] if a["id"][0] == pair]
        if len(values) == 2 and None not in values:
            rates.append(mean(values))
    return rates


def select(study, slots, days, market):
    end = study["end"]
    finalists = []
    for x in study["candidates"]:
        t = x["train"]
        # A family only earns a forward weight from completed days in this regime.
        rates = [
            r["performance"][pair]
            for r in days
            if r["complete"] and r.get("regime") == market
            for pair, kind in r.get("families", {}).items()
            if kind == x["rule"]["kind"] and pair in r.get("performance", {})
        ]
        x["samples"] = len(rates)
        x["forward"] = mean(rates) if rates else None
        score = t["daily"] - t["dd"] / TRAIN
        x["score"] = 0.75 * mean(rates) + 0.25 * score if len(rates) >= 3 else score
        x["validation"] = validate(x)
        x["reason"] = (
            "Training negativ"
            if t["net"] <= 0
            else "Zu wenige Einstiege"
            if t["entries"] < 15
            else "Reserveliste"
        )
        if x["reason"] == "Reserveliste":
            finalists.append(x)
    finalists.sort(key=lambda x: x["score"], reverse=True)
    plans = {}
    occupied = [s["rule"] for s in slots.values()]

    def performance(pair):
        if pair not in slots:
            return -math.inf
        values = observed(days, pair, slots[pair]["since"])
        return mean(values[:7]) if values else math.inf

    for pair in sorted(PAIRS, key=performance):
        current = slots.get(pair)
        rates = observed(days, pair, current["since"] if current else end)
        plan = {"days": len(rates), "paper": mean(rates[:7]) if rates else None}
        plans[pair] = plan
        if current and (
            len(rates) < 7
            or any(
                not r["complete"] or r["day"] != end // DAY - i - 1
                for i, r in enumerate(days[:7])
            )
        ):
            plan["reason"] = "Sieben vollständige Tage abwarten"
            continue
        if current and math.prod(1 + r for r in rates[:7]) >= (1 + TARGET) ** 7:
            plan["reason"] = "Ziel im Paper-Test erreicht"
            continue
        if current and any("next" in p for p in plans.values()):
            plan["reason"] = "Maximal ein Ersatz pro Tag"
            continue
        # Freeze the shortlist before looking at holdout returns.
        eligible = [x for x in finalists if x["rule"] not in occupied]
        different = [
            x for x in eligible if all(r["kind"] != x["rule"]["kind"] for r in occupied)
        ]
        if not eligible:
            plan["reason"] = "Kein Trainingskandidat"
            continue
        x = (different or eligible)[0]
        occupied.append(x["rule"])
        plan["candidate"] = x["id"]
        reason = validate(x)
        # Initial entrants are a paper experiment. They must still pass
        # drawdown and activity checks and have a positive continuous run.
        if not current and reason and not validate(x, probation=True):
            plan["warning"] = reason
            reason = ""
        if current and not reason:
            baseline = study["incumbents"][pair]["test"]
            if x["test"]["daily"] < TARGET or x["test"]["net"] <= baseline["net"]:
                reason = "Test unter Ziel oder bisheriger Regel"
        if reason:
            x["reason"] = plan["reason"] = reason
        else:
            plan["next"] = x["rule"]
            x["reason"] = plan["reason"] = (
                "Paar " + pair + " · Paper-Probe"
                if not current
                else "Paar " + pair + " · Ersatz"
            )
    flow = slots.get("5")
    rates = observed(days, "5", flow["since"] if flow else end)
    plans["5"] = {
        "days": len(rates),
        "paper": mean(rates[:7]) if rates else None,
        "reason": "Orderbuch · laufende Probe",
    }
    if not flow:
        plans["5"]["next"] = FLOW
    elif len(rates) >= 7 and mean(rates[:7]) < TARGET:
        plans["5"].update(
            next={
                "kind": "Orderfluss",
                "pressure": 0.4 if flow["rule"]["pressure"] == 0.25 else 0.25,
            },
            reason="Schwelle ändern · Wochenziel verfehlt",
        )
    return plans


def validate(x, probation=False):
    if x["test"]["entries"] < 8:
        return "Test mit weniger als 8 Einstiegen"
    if max(x[k]["dd"] for k in ("train", "test", "stress", "full")) >= 0.15:
        return "Rückgang ab 15 %"
    if x["full"]["net"] <= 0:
        return "Gesamtergebnis negativ oder null"
    if not probation and min(x[k]["net"] for k in ("test", "stress")) <= 0:
        return "Test oder Stress nicht positiv"
    return ""


def search(end, slots, days, inherited=()):
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(lambda s: history(s, end), SYMBOLS))
    data = {
        "start": end - (TRAIN + TEST) * DAY,
        "bars": {s: r[0] for s, r in zip(SYMBOLS, rows)},
        "specs": {s: r[1] for s, r in zip(SYMBOLS, rows)},
    }
    inputs = []
    for i in range(TRAIN + TEST):
        t = data["start"] + i * DAY
        stats = {
            s: features([r[3] for r in bars[i * 6 : i * 6 + WARM]])
            for s, bars in data["bars"].items()
        }
        rates = {s: v["fund"][t - v["interval"]] for s, v in data["specs"].items()}
        inputs.append((stats, rates))

    def train(rule):
        signals = [decide(rule, *v) for v in inputs[:TRAIN]]
        return {"train": replay(data, signals, 0, TRAIN), "signals": signals}

    candidates = breed(end // DAY, train, inherited)
    incumbents = {
        p: {"rule": s["rule"], **train(s["rule"])}
        for p, s in slots.items()
        if p in PAIRS
    }
    reference = {"rule": BASE, **train(BASE)}
    for x in [*candidates, *incumbents.values(), reference]:
        signals = x.pop("signals") + [decide(x["rule"], *v) for v in inputs[TRAIN:]]
        x.update(
            full=replay(data, signals, 0, TRAIN + TEST),
            test=replay(data, signals, TRAIN, TRAIN + TEST),
            stress=replay(data, signals, TRAIN, TRAIN + TEST, True),
        )
    market = regime(
        {s: features([r[3] for r in bars[-WARM:]]) for s, bars in data["bars"].items()}
    )
    result = {
        "end": end,
        "incumbent": reference,
        "incumbents": incumbents,
        "candidates": candidates,
        "regime": market,
    }
    result["plans"] = select(result, slots, days, market)
    return result


class Flow:
    """Aggregate public aggressive trades into bounded one-second buckets."""

    def __init__(self):
        self.buckets = {s: {} for s in SYMBOLS}

    def add(self, s, trade):
        t = trade["T"] // 1000
        buckets = self.buckets[s]
        if t not in buckets:
            for old in [k for k in buckets if k < t - 65]:
                del buckets[old]
            buckets[t] = [0.0, 0.0, float(trade["p"]), float(trade["p"]), 0]
        row = buckets[t]
        row[0 if trade["S"] == "Buy" else 1] += float(trade["v"])
        row[3] = float(trade["p"])
        row[4] += 1

    def choose(self, now, books, pressure):
        best = 0
        choice = {
            "symbol": None,
            "side": 0,
            "stop": 0.0075,
            "detail": "Kein bestätigter Orderfluss",
        }
        second = now // 1000
        for s, b in books.items():
            ticks = [
                v
                for t, v in sorted(self.buckets[s].items())
                if second - 60 <= t < second
            ]
            if (
                len(ticks) < 10
                or not any(second - 5 <= t < second for t in self.buckets[s])
                or sum(v[4] for v in ticks) < 30
                or not 0 <= now - b.stamp <= 4000
            ):
                continue
            bid = sum(b.bids[p] for p in sorted(b.bids, reverse=True)[:10])
            ask = sum(b.asks[p] for p in sorted(b.asks)[:10])
            depth = (bid - ask) / (bid + ask)
            buys = sum(v[0] for v in ticks)
            sells = sum(v[1] for v in ticks)
            if buys + sells <= 0:
                continue
            flow = (buys - sells) / (buys + sells)
            move = ticks[-1][3] / ticks[0][2] - 1
            if abs(depth) < pressure or abs(flow) < pressure:
                continue
            absorbed = depth * flow < 0 and abs(move) < 0.0005
            if not absorbed and depth * flow < 0:
                continue
            score = abs(flow * depth)
            if score > best:
                best = score
                label = "Absorption" if absorbed else "Buchdruck"
                choice = {
                    "symbol": s,
                    "side": 1 if depth > 0 else -1,
                    "stop": 0.0075,
                    "detail": f"{label} · Buch {depth:+.0%} · Fluss {flow:+.0%}",
                }
        return choice


def adapt(db, model, now, halt, flow, books):
    s = db.state
    slots = s.setdefault("slots", {})
    day = now // DAY
    row = db.db.execute(
        "SELECT payload FROM tournaments WHERE day=?", (day,)
    ).fetchone()
    plans = json.loads(row[0])["plans"] if row else {}
    stats = {k: features(p) for k, p in model["prices"].items()}
    market = regime(stats)
    rates = {k: v.get("prior") for k, v in model["specs"].items()}
    s["regime"] = market
    for key in (*PAIRS, "5"):
        index = int(key) - 1
        pair = db.lab.accounts[2 * index : 2 * index + 2]
        current = slots.get(key)
        new = plans.get(key, {}).get("next")
        waiting = new and (
            not current or current["since"] < day * DAY and current["rule"] != new
        )
        if (
            waiting
            and not halt
            and all(
                a["status"] == "running"
                and not a["qty"]
                and not a["pending"]
                and not a["halt"]
                and a["until"] <= now
                for a in pair
            )
        ):
            for a in pair:
                previous = current["rule"] if current else a["name"]
                a["name"] = (
                    new["kind"]
                    + " · "
                    + (
                        str(new["length"] // 6) + " T"
                        if key != "5"
                        else f"{new['pressure']:.0%}"
                    )
                )
                db.lab.event(a, now, "Strategiewechsel", previous=previous, rule=new)
            current = slots[key] = {"since": now, "rule": new}
            waiting = False
        if current:
            rule = current["rule"]
            if key == "5":
                choice = flow.choose(now, books, rule["pressure"])
            else:
                choice = decide(rule, stats, rates)
            model["choices"][index] = choice
        elif key == "1" and "active" in s:
            model["choices"][index] = signal(s["active"], stats)
        # Keep the no-entry flag over midnight until the next search.
        # An expired proposal may never change the rule.
        pending = s.setdefault("draining", {})
        if waiting:
            pending[key] = day
        elif row:
            pending.pop(key, None)
        if waiting or pending.get(key) == day - 1 and now % DAY < 15 * 60000:
            model["choices"][index] = {**model["choices"][index], "drain": True}
        if (
            current
            and key in PAIRS
            and current["since"] < day * DAY
            and current.get("recorded") != day
            and not waiting
        ):
            current["recorded"] = day
            db.lab.event(
                pair[0], now, "Marktphase", regime=market, kind=current["rule"]["kind"]
            )


def annotate(result, events):
    families = {}
    performance = {}
    for e in events:
        if e["reason"] != "Marktphase":
            continue
        pair = e["id"][0]
        if any(
            v["reason"] == "Strategiewechsel" and v["id"][0] == pair for v in events
        ):
            continue
        rates = [x["daily"] for x in result["ranking"] if x["id"][0] == pair]
        if result["complete"] and len(rates) == 2 and None not in rates:
            families[pair] = e["kind"]
            performance[pair] = mean(rates)
            result["regime"] = e["regime"]
    result.update(families=families, performance=performance)
    return result
