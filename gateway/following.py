"""Separate observational cohort. Only verified changes can trigger paper entries."""

import json
import os
import re
import time
from decimal import Decimal as D
from pathlib import Path
from urllib.request import urlopen
from p27.accounts import INFO, read, valid
from p28.feeds import COINS

if __package__:
    from . import readiness as rd
else:
    import readiness as rd

MARKETS = ("BTC", "ETH", "SOL")
MODES = ("Neue Position", "Aufstockung", "Marktkosten")


def discover(seed, count=12, prefix="L"):
    seen = {p["address"].lower() for p in seed}
    extra = []
    with urlopen(
        "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard", timeout=10
    ) as response:
        raw = (
            response.read(512000 if count <= 12 else 4000000)
            .decode(errors="ignore")
            .split("[", 1)[1]
        )
    decoder = json.JSONDecoder()
    while len(extra) < count:
        raw = raw.lstrip(", \n\t\r")
        row, n = decoder.raw_decode(raw)
        raw = raw[n:]
        addr = row["ethAddress"].lower()
        stats = dict(row["windowPerformances"])
        if addr in seen or not re.fullmatch("0x[0-9a-f]{40}", addr):
            continue
        if (
            D(row["accountValue"]) >= 10000
            and D(stats["week"]["vlm"]) > 0
            and D(stats["month"]["pnl"]) > 0
        ):
            seen.add(addr)
            extra.append(dict(address=addr, alias=prefix + "%02d" % (len(extra) + 1)))
    return extra


def verify(before, after, rows, coin, start, end):
    changes = sorted(
        [f for f in rows if f["coin"] == coin and start < f["time"] <= end],
        key=lambda f: (f["time"], int(f["tid"])),
    )
    if not changes or len(rows) >= 2000:
        return None
    qty = before
    seen = set()
    crossed = False
    for f in changes:
        if (
            f["tid"] in seen
            or D(f["startPosition"]) != qty
            or f["side"] not in ("A", "B")
            or D(f["sz"]) <= 0
        ):
            return None
        seen.add(f["tid"])
        new = qty + D(f["sz"]) * (1 if f["side"] == "B" else -1)
        crossed |= qty * new <= 0
        qty = new
    if qty != after:
        return None
    kind = (
        "Zu"
        if not after
        else "Neu"
        if not before
        else "Wechsel"
        if before * after < 0
        else "Wiedereinstieg"
        if crossed
        else "Mehr"
        if abs(after) > abs(before)
        else "Weniger"
    )
    return dict(
        coin=coin,
        kind=kind,
        direction=int(after > 0) - int(after < 0),
        stamp=changes[-1]["time"],
        first=changes[0]["time"],
        fills=len(changes),
    )


def sample(person, report, now):
    alias = person["alias"]
    state = rd.limited(
        2, read, INFO, dict(type="clearinghouseState", user=person["address"])
    )
    stamp = state["time"]
    valid(-10000 <= now - stamp <= 20000)
    amounts = {
        a["position"]["coin"]: a["position"]["szi"]
        for a in state["assetPositions"]
        if a["position"]["coin"] in COINS and D(a["position"]["szi"])
    }
    margin = state["marginSummary"]
    value = D(margin["accountValue"])
    leverage = float(D(margin["totalNtlPos"]) / value) if value > 0 else None
    old = report["sources"].get(alias)
    current = dict(stamp=stamp, amounts=amounts, leverage=leverage)
    if old and stamp <= old["stamp"]:
        return
    if old and stamp - old["stamp"] <= 300000:
        changed = [
            c for c in COINS if D(old["amounts"].get(c, "0")) != D(amounts.get(c, "0"))
        ]
        if changed:
            rows = rd.limited(
                25,
                read,
                INFO,
                dict(
                    type="userFillsByTime",
                    user=person["address"],
                    startTime=old["stamp"] + 1,
                    endTime=stamp,
                ),
            )
            observed = int(time.time() * 1000)
            for coin in changed:
                event = verify(
                    D(old["amounts"].get(coin, "0")),
                    D(amounts.get(coin, "0")),
                    rows,
                    coin,
                    old["stamp"],
                    stamp,
                )
                if event:
                    event.update(alias=alias, observed=observed, leverage=leverage)
                    report["events"] = [event] + report["events"][:99]
                    report["verified"] += 1
                else:
                    report["unverified"] += 1
    elif old:
        report["gaps"] += 1
    report["sources"][alias] = current


def watch(engine):
    people = json.loads(Path(os.environ["PUBLIC_WATCH"]).read_text())["people"]
    with engine.lock:
        extra = engine.load("cohort")
    report = json.loads(
        json.dumps(
            engine.research.get(
                "flow",
                dict(
                    sources={},
                    events=[],
                    verified=0,
                    unverified=0,
                    gaps=0,
                    errors=0,
                    scans=0,
                ),
            )
        )
    )
    while True:
        if not extra:
            try:
                extra = discover(people)
                with engine.lock, engine.db:
                    engine.write("cohort", extra)
            except Exception:
                extra = []
        roster = people + extra
        report["total"] = len(roster)
        for person in roster:
            try:
                sample(person, report, int(time.time() * 1000))
                report["scans"] += 1
            except Exception:
                report["errors"] += 1
            engine.publish(dict(flow=json.loads(json.dumps(report))))
            time.sleep(4)


def setup(p, ledger, now):
    if any(a.get("pilot") for a in p["lab"]):
        return
    for label in MODES:
        a = ledger(
            p["region"],
            p["capital"],
            "Ausbruch" if label == MODES[2] else "Wallet-Limit",
        )
        a.update(
            label=label,
            pilot=True,
            trial=True,
            started=now,
            since=now,
            budget=16,
            limit=12,
            topTwo=[],
            rejects={},
            cursor=now,
        )
        p["lab"].append(a)


def follow(a, flow, now, stop):
    active = a["position"] or a["pending"]
    if active:
        src = flow.get("sources", {}).get(active["alias"], {})
        q = D(src.get("amounts", {}).get(active["coin"], "0"))
        direction = D(active["qty"]) if "qty" in active else active["direction"]
        if (
            now - src.get("stamp", 0) > 300000
            or q * direction <= 0
            or abs(q) < D(a["sourceSize"])
        ):
            stop(a, now)
            a["reason"] = "Quelle reduziert oder veraltet"
        else:
            a["sourceSize"] = str(abs(q))
        return []
    signals = []
    for event in reversed(flow.get("events", [])):
        if event["observed"] <= a["cursor"] or event["stamp"] > event["observed"]:
            continue
        src = flow["sources"][event["alias"]]
        qty = D(src["amounts"].get(event["coin"], "0"))
        if event["kind"] not in (
            ("Neu", "Wechsel", "Wiedereinstieg")
            if a["label"] == MODES[0]
            else ("Mehr",)
        ):
            continue
        if (
            event["coin"] not in MARKETS
            or not 0 <= now - event["first"] <= 180000
            or not 0 <= now - event["observed"] <= 30000
            or qty * event["direction"] <= 0
            or event["stamp"] <= a["since"]
            or event["stamp"] <= a["started"]
        ):
            continue
        lev = src.get("leverage")
        if lev is None or lev > 3:
            a["reason"] = "Quellrisiko"
            continue
        a["budget"] = max(5, int(16 / max(1, lev)))
        a["sourceSize"] = str(abs(qty))
        signals.append(dict(event, eligible=True))
        break
    a["cursor"] = max([a["cursor"]] + [e["observed"] for e in flow.get("events", [])])
    return signals


def select(a, frames, specs):
    if a["position"] or a["pending"]:
        return
    choices = []
    budget = min(D(a["capital"]), D(a["cash"])) * a["budget"] / 100
    for coin in MARKETS:
        key = a["pair"] + "/" + coin
        if key not in frames:
            continue
        _, closes, b, bq, ask, aq = frames[key][1]
        if (
            len(closes) < 16
            or rd.minimum(specs[key], ask) > budget
            or min(b * bq, ask * aq) < budget
        ):
            continue
        cost = (ask - b) / b * 10000 + 2 * D(str(a["rates"][coin]))
        choices.append((cost, coin))
    a["target"] = min(choices)[1] if choices else "BTC"
    a["ready"] = bool(choices)
