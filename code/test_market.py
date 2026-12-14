import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lab_book import Book
from market import Session, Store, encode, replay
from market_engine import enter, initial, prints, pulse, queue
from market_rules import BTC, DAY, ETH, calculate, update_evidence, weights

T = DAY * 20000 + 600000
ALT = "SOLUSDT"
SPEC = {
    "tick": 0.01,
    "step": 0.001,
    "min_qty": 0.001,
    "minimum": 5,
    "max_qty": 1000,
    "interval": DAY,
    "rate": 0.0001,
    "oi": 100,
}


def book(t=T):
    b = Book()
    b.apply(
        {
            "data": {"b": [["99.99", "20"]], "a": [["100.01", "20"]], "u": 1},
            "ts": t,
            "type": "snapshot",
        }
    )
    return b


def pick(i):
    return {
        "symbol": ALT,
        "strategy": i,
        "side": 0 if i == 5 else 1,
        "risk": 0.003,
        "reason": "test",
        "other": ETH if i == 4 else None,
    }


def trade(price, side, t):
    return {"s": ALT, "T": t, "S": side, "v": "40", "p": str(price), "i": str(t)}


class MarketTests(unittest.TestCase):
    def setUp(self):
        self.state = initial(T)
        self.books = {s: book() for s in (ALT, ETH, BTC)}
        self.specs = {s: SPEC.copy() for s in self.books}

    def test_six_signals_and_spread_filter(self):
        smooth = [100 + math.sin(i) * 0.01 for i in range(60)]
        base = [100 + math.sin(i) * 1.5 for i in range(60)]
        stretched = [v * (1 + 0.003 * math.sin(i / 4)) for i, v in enumerate(base)]
        stretched[-1] *= 1.015
        for k in range(6):
            with self.subTest(strategy=k):
                rows = {
                    s: {
                        "minimum": 5,
                        "spread": 0.0002,
                        "depth": 400,
                        "volume": 2000,
                        "change": 0,
                        "book": 0.6,
                        "flow": 0.6,
                        "liquid": 0,
                    }
                    for s in self.books
                }
                p = {s: smooth for s in self.books}
                if k == 1:
                    p[ALT] = smooth[:-2] + [102, 99]
                    rows[ALT]["flow"] = -0.7
                elif k == 2:
                    rows[ALT]["liquid"] = 5000
                    p[ALT] = smooth[:-1] + [101]
                elif k == 3:
                    rows[BTC]["change"] = 0.003
                elif k == 4:
                    p[ALT], p[ETH] = stretched, base
                elif k == 5:
                    rows[ALT].update(flow=0.05, book=0.05)
                result = calculate(rows, p)[0][k]
                self.assertIsNotNone(result)
                if k == 4:
                    self.assertEqual(result["other"], ETH)
                for r in rows.values():
                    r["spread"] = 0.05
                self.assertIsNone(calculate(rows, p)[0][k])

    def test_all_six_delayed_parallel_entries_and_costs(self):
        a = self.state["accounts"]
        queue(self.state, [pick(i) for i in range(6)], T, "Ruhig")
        self.assertFalse(any(x["legs"] or x["orders"] for x in a))
        pulse(self.state, T + 1000, self.books, self.specs, {})
        self.assertEqual(len(a[4]["legs"]), 2)
        self.assertEqual(len(a[5]["orders"]), 2)
        self.assertFalse(a[6]["legs"] or a[6]["orders"])
        prints(self.state, self.books[ALT], trade(99, "Sell", T + 1100))
        self.assertFalse(a[0]["legs"])
        prints(self.state, self.books[ALT], trade(99, "Sell", T + 1500))
        self.assertTrue(all(x["legs"] for x in a[:6]))
        self.assertFalse(a[5]["orders"])
        pulse(self.state, T + 2000, self.books, self.specs, {})
        self.assertTrue(a[0]["orders"][0]["exit"])
        prints(self.state, self.books[ALT], trade(101, "Buy", T + 2500))
        pulse(self.state, T + 2700, self.books, self.specs, {}, True)
        self.assertTrue(
            all(x["closed"] == 1 and x["fees"] > 0 and not x["legs"] for x in a[:6])
        )
        self.assertEqual(a[0]["maker"], 2)
        self.assertEqual(a[4]["taker"], 4)
        pulse(self.state, T + 2900, self.books, self.specs, {})
        for x in a[:6]:
            self.assertAlmostEqual(x["net"], 100 + x["sum"] - x["overhead"])

    def test_pair_atomic_and_stale(self):
        a = self.state["accounts"][4]
        self.books[ETH].bids[99.99] = 0.001
        enter(self.state, a, T, pick(4), self.books, self.specs, 1)
        self.assertFalse(a["legs"])
        enter(self.state, a, T + 5000, pick(0), self.books, self.specs, 1)
        self.assertFalse(a["orders"])

    def test_allocation_requires_prospective_evidence(self):
        rows = [
            {
                "account": 0,
                "strategy": 0,
                "regime": "Ruhig",
                "t": T + i * DAY,
                "pnl": 0.1,
            }
            for i in range(20)
        ]

        def score(trades, regime):
            evidence = {}
            for r in trades:
                update_evidence(evidence, r)
            return weights(evidence, regime, T // DAY + 19)

        self.assertFalse(sum(score(rows[:-1], "Ruhig")))
        self.assertFalse(sum(score(rows, "Impuls")))
        self.assertEqual(score(rows, "Ruhig")[0], 1)
        for x in rows:
            x["pnl"] = -0.1
        self.assertFalse(sum(score(rows, "Ruhig")))

    @patch("market.RESERVE", 0)
    def test_archive_replay_and_rotation(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        store = Store(Path(temp.name) / "test.db")
        self.addCleanup(store.db.close)
        session = Session(store.state, self.specs)
        session.books = self.books
        store.begin(session)
        for msg in [
            {"topic": "publicTrade." + ALT, "data": [trade(100, "Buy", T)]},
            {"topic": "allLiquidation." + ALT, "data": [trade(100, "Buy", T)]},
            {"topic": "tickers." + ALT, "data": {"openInterest": "155"}},
            {"pulse": T + 1500, "halt": False},
        ]:
            session.handle(msg)
            store.buffer.extend(encode(msg) + b"\n")
        store.save(session, T + 1500)
        restored, n = replay(store.db)
        self.assertEqual(n, 5)
        self.assertEqual(restored, json.loads(store.view)["state"])
        self.assertEqual(restored["liquidations"], 1)
        self.assertEqual(session.radar[ALT]["oi"], 155)
        store.cap = 1
        store.save(session, T + 6000)
        self.assertLessEqual(store.total, 1)
        self.assertEqual(
            store.db.execute("SELECT COUNT(*) FROM minutes").fetchone()[0], 1
        )
