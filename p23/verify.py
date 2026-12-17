"""Rebuild ranks and control books from the raw archive in a disposable database."""

from pathlib import Path
from tempfile import TemporaryDirectory
from .data import MIN, SPLIT, inputs, manifest, market, p21, require, wallet
from .engine import RULES, BASE, FLEX, replay
import p21_engine as old
import p22_engine as current


def compare(state, ref, mapping, label):
    for name, key in mapping.items():
        a, b = state["accounts"][name], ref["accounts"][key]
        for field in ("cash", "ops", "series", "dd", "peak", "closed"):
            require(a[field] == b[field], f"{label} {name} {field}")

        def position(account):
            p = account["positions"].get("2", {})
            return [
                p.get(k)
                for k in (
                    "uid",
                    "coin",
                    "start",
                    "side",
                    "q",
                    "px",
                    "mark",
                    "fees",
                    "slip",
                    "funding",
                    "limit",
                    "out",
                )
            ]

        require(position(a) == position(b), f"{label} {name} open position")

        def trades(s, rule):
            return [
                [
                    t[k]
                    for k in (
                        "wallet",
                        "side",
                        "coin",
                        "start",
                        "end",
                        "reason",
                        "gross",
                        "fees",
                        "slip",
                        "funding",
                        "net",
                    )
                ]
                for t in s["trades"]
                if t["rule"] == rule
            ]

        require(trades(state, name) == trades(ref, key), f"{label} {name} trades")


def verify(root, days, *, paper=None, stream=None):
    rows = manifest(root, False)
    first = second = None
    with (
        TemporaryDirectory(prefix="p23-control-") as tmp,
        wallet.connect(Path(tmp)) as db,
    ):
        market.schema(db)

        def control(i, item, state, history, final):
            nonlocal first, second
            if i in (0, SPLIT):
                first = old.fresh(True)
                second = current.book(RULES)
            source = item["source"]
            day = source["day"]
            path, rates = inputs(root, rows[i], day)
            bars, n, proxy = p21.extract(db, path, day)
            group = p21.eligible(market.cohort(db, day))
            label = f"Day {i + 1}"
            require(
                source["sha"] == rows[i]["lfs"]["oid"]
                and n == source["fills"]
                and rates == item["rates"]
                and source["funding"] == p21.digest(rates),
                label + " sources",
            )
            require(
                sorted(group) == item["people"]
                and source["cohort"] == p21.digest(sorted(group)),
                label + " wallets",
            )
            require(p21.digest(bars) == p21.digest(item["bars"]), label + " bars")
            feed = p21.group_events(db, p21.active_people([first], group))
            old.run(
                first,
                day // MIN,
                feed,
                group,
                bars,
                rates,
                history,
                p21.tick_reader(db),
                final,
                False,
                proxy,
            )
            current.replay(
                db, [(second, group, final)], day, bars, rates, history["BTC"]
            )
            for k in ("signals", "confirmed", "missing", "queue", "trades"):
                require(state[k] == second[k], label + " P22 " + k)
            require(len(first["signals"]) == state["signals"], label + " P21 signals")
            require(
                sum(
                    r.get("confirmation") == "Bestätigt"
                    for r in first["signals"].values()
                )
                == state["confirmed"],
                label + " P21 confirmations",
            )
            confirmed = [
                r["id"]
                for r in first["signals"].values()
                if r.get("confirmation") == "Bestätigt"
            ]
            require(
                confirmed
                == [
                    key
                    for o in state["orders"]
                    if o["rule"] == BASE
                    for key in o["candidates"]
                ],
                label + " P21 signal order",
            )
            for o in state["orders"]:
                if o["filled"] and o["rule"] in (BASE, FLEX):
                    key = old.CONF if o["rule"] == BASE else old.ADAPTIVE
                    require(
                        first["signals"][o["selected"]].get(key + " UTC")
                        == o["earliest"],
                        label + " P21 entry time",
                    )
            compare(state, first, {BASE: old.CONF, FLEX: old.ADAPTIVE}, label + " P21")
            compare(state, second, {k: k for k in RULES}, label + " P22")
            if stream is not None:
                from .stream import check_day

                check_day(stream, item, paper, state, final)
            market.save_day(db, day, path)

        return replay(root, days, control, paper=paper)
