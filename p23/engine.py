"""One chronological signal stream, isolated paper accounts and an auditable ledger."""

from pathlib import Path
from .data import (
    CODE,
    MIN,
    SPLIT,
    TOTAL,
    connect,
    inventory,
    read_day,
    require,
    sha,
    source_id,
)
from p21 import digest
from p21_engine import mark_day, alias
from p22_engine import BASE, FLEX, BRAKE, book, candidates, advance
from regime_engine import regime
from risklab_engine import value

RULES = (BASE, FLEX, BRAKE)


def revision():
    files = [
        Path(__file__),
        *(
            CODE / (name + ".py")
            for name in (
                "p21_engine",
                "p22_engine",
                "trail_engine",
                "risklab_engine",
                "regime_engine",
            )
        ),
    ]
    return digest([source_id(), {p.name: sha(p) for p in files}])


def execute(state, item, trend, final, paper=None):
    start = item["source"]["day"] // MIN
    bars = item["bars"]
    if paper is not None:
        paper.begin(item)
    for account in state["accounts"].values():
        account["budget"] = max(0, value(account))
    for minute, ready in candidates(
        state, item["events"], set(item["people"]), start, bars
    ):
        last = final and minute == start + 1439
        if paper is not None:
            paper.advance(minute, ready, item, state["prior"], trend, last)
        ids = [f"{minute - 6}-{alias(e[0])}-{e[1]}" for e in ready]
        for rule, a in state["accounts"].items():
            before = a["positions"].get("2")
            prior_miss = a["miss"]
            advance(
                state,
                rule,
                a,
                minute,
                ready,
                bars,
                item["rates"],
                trend,
                last,
            )
            opened = a["positions"].get("2")
            if ready:
                entry = dict(
                    rule=rule,
                    signal=minute - 6,
                    confirmed=minute - 1,
                    earliest=minute,
                    candidates=ids,
                    occupied=bool(before),
                    rejected=a["miss"] - prior_miss,
                    filled=bool(opened and not before),
                )
                if opened and not before:
                    require(
                        opened["start"] == minute
                        and opened["px"] == bars[opened["coin"]][minute][0],
                        "Unexpected entry",
                    )
                    entry.update(
                        selected=f"{minute - 6}-{alias(opened['uid'])}-{opened['coin']}",
                        wallet=alias(opened["uid"]),
                        coin=opened["coin"],
                        price=opened["px"],
                        quantity=opened["q"],
                        leverage=opened["lev"],
                    )
                    require(entry["selected"] in ids, "Unconfirmed entry")
                state["orders"].append(entry)
            if before and not opened:
                trade = state["trades"][-1]
                require(
                    trade["end"] == minute + int(trade["reason"] == "Ende")
                    and bars[trade["coin"]].get(minute, [0] * 5)[4] > 0,
                    "Exit without observed bar",
                )
                for k in a["costs"]:
                    a["costs"][k] += trade[k]
    for a in state["accounts"].values():
        mark_day(a)
        balance(a)
    state["days"] += 1
    if paper is not None:
        paper.close_day(state["days"])


def balance(a):
    costs = a["costs"].copy()
    for p in a["positions"].values():
        costs["gross"] += (p["mark"] - p["px"]) * p["q"]
        for key in ("fees", "slip", "funding"):
            costs[key] += p[key]
    net = costs["gross"] - costs["fees"] - costs["slip"] - costs["funding"] - a["ops"]
    initial = a["series"][0]
    require(abs(initial + net - value(a)) < 1e-6, "Ledger imbalance")
    peak = initial
    dd = 0
    for v in a["series"]:
        peak = max(peak, v)
        dd = max(dd, 1 - v / peak)
    return dict(
        **costs,
        operations=a["ops"],
        net=net,
        equity=value(a),
        series=a["series"],
        minuteDD=None if a["exposed"] else a["dd"],
        observedDD=a["dd"],
        dailyDD=dd,
        exposedMinutes=a["exposed"],
        missed=a["missed"],
        scaled=a["scaled"],
        closed=a["closed"],
        open=len(a["positions"]),
    )


def replay(root, days, control=None, *, paper=None):
    require(1 <= days <= (SPLIT if paper is not None else TOTAL), "Unsupported period")
    history = {"BTC": [], "ETH": []}
    segments = []
    sources = []
    with connect(root, True) as db:
        hashes = inventory(db)
        require(len(hashes) >= days, "Incomplete input")
        for i in range(days):
            if i in (0, SPLIT):
                state = book(RULES)
                state["orders"] = []
            item = read_day(db, i)
            sources.append(item["source"])
            final = i + 1 in (SPLIT, TOTAL)
            execute(state, item, regime(history["BTC"]), final, paper)
            if control:
                control(i, item, state, history, final)
            for coin, h in history.items():
                bars = item["bars"][coin]
                h.append(bars[max(bars)][3])
                history[coin] = h[-21:]
            if final or i + 1 == days:
                segments.append(
                    dict(
                        kind="archive" if i < SPLIT else "extra",
                        days=state["days"],
                        firstUTCms=sources[-state["days"]]["day"],
                        initialUSD=100,
                        signals=state["signals"],
                        confirmed=state["confirmed"],
                        missing=state["missing"],
                        accounts={r: balance(a) for r, a in state["accounts"].items()},
                        orders=state["orders"],
                        trades=state["trades"],
                    )
                )
    return dict(
        mode="paper",
        variants=len(RULES),
        version=revision(),
        inputHash=digest(hashes[:days]),
        sources=sources,
        segments=segments,
        verifiedDays=days if control else 0,
    )
