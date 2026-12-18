"""Compare the five-minute confirmation on the common historical universe."""

import os
from pathlib import Path
from unittest.mock import patch
from .feeds import COINS, MIN, confirm
from .service import ingest, ready
from p23.data import connect, read_day
from p22_engine import book, candidates


def compare(root, days):
    reference = book([])
    state = dict(
        books=[],
        waiting={},
        recent=[],
        expired=0,
        partial=False,
        signals=0,
        confirmed=0,
        until=10**14,
    )
    old = set()
    new = set()
    missing = set()
    bars = {c: {} for c in COINS}

    def check(item):
        t = item["stamp"] // MIN
        c = item["coin"]
        rows = [
            dict(t=i * MIN, s=c, c=str(bars[c][i][3]), v=str(bars[c][i][4]))
            for i in range(t, t + 6)
            if i in bars[c] and bars[c][i][4] > 0
        ]
        key = (t, item["alias"], c)
        if len(rows) < 6:
            missing.add(key)
            return False
        with patch("p28.feeds.read", return_value=rows):
            result = confirm(item)
        if result:
            new.add(key)
        return result

    with connect(root, True) as db:
        for i in range(days):
            item = read_day(db, i)
            start = item["source"]["day"] // MIN
            people = set(item["people"])
            for c in COINS:
                bars[c] = {k: v for k, v in bars[c].items() if k >= start - 6}
                bars[c].update(item["bars"][c])
            for m, events in candidates(
                reference, item["events"], people, start, item["bars"]
            ):
                old.update((m - 6, e[0], e[1]) for e in events if e[1] in COINS)
                if state["waiting"]:
                    state["cursor"] = m * MIN
                    with patch("p28.service.clock", return_value=m * MIN):
                        ready(state, m * MIN, check)
                for e in item["events"].get(m, []):
                    uid, c, before, after = e[:4]
                    if c in COINS:
                        crossing = before * after <= 0 or e[8]
                        direction = int(after > 0) - int(after < 0)
                        if crossing and uid not in people:
                            direction = 0
                        ingest(state, [(m * MIN, 0, uid, c, direction, True, crossing)])
    print(
        dict(
            days=days,
            common=len(old & new),
            reference=len(old),
            observed=len(new),
            incomplete=len(missing),
            unexplained=len((old ^ new) - missing),
        )
    )
    if not new or (old ^ new) - missing:
        raise ValueError("Confirmation parity")


if __name__ == "__main__":
    compare(Path(os.environ["P23_INPUTS"]), 180)
