"""Read-only BTC control for the recorded P27 and P28 paper tapes."""

import json
import sqlite3
import sys
from pathlib import Path
from decimal import Decimal as D
from p27.core import market
from p28.books import TECH
from .portfolio import ledger, apply_quote


def reader(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    db.execute("pragma query_only=ON")
    db.execute("begin")
    return db


def compare(root):
    spot = reader(root / "p27" / "paper.sqlite")
    perp = reader(root / "p28" / "follow.sqlite")
    checkpoint = json.loads(perp.execute("select body from checkpoint").fetchone()[0])
    specs = checkpoint["specs"]
    results = []
    for region, venue in [("global", "Bybit"), ("hl", "Hyperliquid")]:
        for is_spot in (True, False):
            key = venue + ("/spot" if is_spot else "/BTC")
            if is_spot:
                old = json.loads(
                    spot.execute(
                        "select body from snapshots where venue=?", (venue,)
                    ).fetchone()[0]
                )["accounts"]
                tape = [
                    (json.loads(x), {})
                    for (x,) in spot.execute(
                        "select body from ticks where venue=? order by stamp", (venue,)
                    )
                ]
            else:
                old = [
                    a
                    for a in checkpoint["books"]
                    if a["venue"] == venue and a["mode"] in TECH
                ]
                tape = [
                    (change["quote"], {int(k): v for k, v in change["rates"].items()})
                    for (body,) in perp.execute("select body from log order by rowid")
                    for change in json.loads(body)
                    if change.get("key") == key
                ]
            assert tape
            for source in old:
                assert source.get("revision", 1) == 1
                mode = ("Spot " if is_spot else "") + source["mode"]
                check = ledger(region, source["capital"], mode)
                check.update(
                    budget=source.get("budget", 50), limit=source.get("limit", 19)
                )
                trials = [ledger(region, n, mode) for n in (180, 500)]
                for a in trials:
                    a.update(budget=20, limit=12)
                history = []
                for q, rates in tape:
                    frames = {key: (q[0], market(history, q, q[0]))}
                    for a in [check, *trials]:
                        apply_quote(a, frames, specs, {key: rates}, False)
                for k in (
                    "cash",
                    "equity",
                    "fees",
                    "maxDD",
                    "dd",
                    *(("qty", "count") if is_spot else ("funding", "closed")),
                ):
                    assert D(check[k]) == D(source[k]), (source["id"], k)
                results.append(
                    dict(
                        id=source["id"],
                        ticks=len(tape),
                        closed=check["closed"],
                        trials=[
                            (x["capital"], x["closed"], round(float(x["equity"]), 5))
                            for x in trials
                        ],
                    )
                )
    return results


if __name__ == "__main__":
    print(json.dumps(compare(Path(sys.argv[1]))))
