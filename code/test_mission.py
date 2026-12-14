import json
import unittest

import numpy as np
from mission import advance, visible
from mission_books import accounts, targets, update, weights
from mission_feed import Execution, Feed, replay
from mission_sources import stress
from mission_stats import bootstrap, study


class MissionTests(unittest.TestCase):
    def setUp(self):
        self.quote = {
            "mark": 10,
            "bid": 9.99,
            "ask": 10.01,
            "rate": 0.001,
            "due": 1000,
            "period": 1000,
        }
        self.z = {"X": self.quote}
        self.spec = {"X": (0.1, 5, 0.1, 0.01, 10000, 10, 1000)}

    def test_seal(self):
        self.assertEqual(
            visible(
                {
                    "start": 1,
                    "updated": 1,
                    "unlock": 2,
                    "phase": "training",
                    "markets": 1,
                    "events": 3,
                    "gaps": 0,
                    "results": "secret",
                    "accounts": "secret",
                }
            ).get("results"),
            None,
        )

    def test_weights(self):
        for w in weights(
            16, np.random.default_rng(3).normal(100, 0.1, (55, 16)).tolist(), "Impuls"
        ):
            self.assertTrue(np.all(w >= 0))
            self.assertLessEqual(w.sum(), 1.000001)
        self.assertEqual(weights(16, [], "Impuls")[1].sum(), 0)

    def test_batch_minimum(self):
        self.z["Y"] = self.quote
        self.spec["Y"] = self.spec["X"]
        self.assertEqual(
            targets([1], [{"X": 1, "Y": 100}], self.z, self.spec, 100), ({}, 1)
        )

    def test_cash_margin_and_funding(self):
        a = accounts()[0]
        update(a, 0, 0, self.z, self.spec, ([1], [{"X": 1}]))
        self.assertLessEqual(a["margin"], 97)
        self.assertLess(a["net"], 100)
        update(a, 1000, 0, self.z, self.spec)
        update(a, 1001, 0, self.z, self.spec)
        self.assertAlmostEqual(a["funding"], a["margin"] * 0.001)
        update(a, 1010, 0, self.z, self.spec, ([1], [{}]))
        self.assertEqual(a["positions"], {})
        self.assertAlmostEqual(
            a["net"], 100 - a["fees"] - a["funding"] - a["cost"] - a["slip"]
        )

    def test_liquidation(self):
        a = accounts()[-1]
        update(a, 0, 0, self.z, self.spec, ([1], [{"X": 1}]))
        self.quote.update(mark=8, bid=7.99)
        update(a, 500, 0, self.z, self.spec)
        self.assertTrue(a["liquidated"])
        self.assertFalse(a["positions"])
        update(a, 600, 0, self.z, self.spec, ([1], [{"X": 1}]))
        self.assertFalse(a["positions"])

    def test_queue_partial_and_latency(self):
        depth = [(t, 50, [(10, 10)], [(11, 5)]) for t in (0, 50, 300, 550)]
        prints = [(100, 10, 12, True), (101, 10, 20, False)]
        self.assertEqual(replay(depth, prints, 200, 2, 10, True, 1, 0, 10, 0), (1, 0))
        self.assertEqual(replay(depth, prints, 200, 2, 10, True, 2, 0, 10, 0), (0, 0))
        self.assertIsNone(replay([], [], 0, 1, 10, False, 1, 0, 0, 0))
        self.assertEqual(replay(depth, [], 0, 7, 10, False, 1, 0, 0, 0), (5, 5))

    def test_duplicate(self):
        e = Execution()
        state = {"start": 1}
        data = {
            "events": [
                {
                    "t": 50,
                    "fee": 0.01,
                    "label": "Taker",
                    "q": 1,
                    "px": 10,
                    "symbol": "X",
                    "account": 0,
                }
            ]
        }
        for _ in range(2):
            e.observe(Feed(), state, 5000, {"events": []}, data)
        self.assertEqual(state["execution"][0]["n"], 1)
        self.assertEqual(state["execution"][1]["missing"], 1)

    def test_gap(self):
        d = {
            "hours": [[1]],
            "days": [[1]],
            "gaps": 0,
            "last": 0,
            "stats": [],
            "books": accounts(),
        }
        advance(d, 120000, [2], True)
        advance(d, 121000, [3], True)
        self.assertFalse(d["days"])
        self.assertEqual(d["gaps"], 1)

    def test_bootstrap(self):
        r = bootstrap(np.full(90, 0.003))
        self.assertEqual(r["paths"], 100000)
        self.assertEqual(r["goal"], 1)
        self.assertEqual(r["dd"], 0)
        self.assertEqual(bootstrap(np.full(90, -0.05), 100)["half"], 1)

    def test_guard(self):
        rng = np.random.default_rng(3)
        rows = [[i, [100] * 13, rng.normal(100, 1, 13)] for i in range(90)]
        self.assertFalse(study(rows[:-1]))
        report = study(rows, 200)
        json.dumps(report, allow_nan=False)
        self.assertEqual(len(report), 13)
        self.assertEqual(report[0]["trials"], 30)
        self.assertTrue(0 <= report[0]["pbo"] <= 1)
        self.assertFalse(study([[i * 2, a, b] for i, a, b in rows]))

    def test_next_open(self):
        bars = [[0, 0, 0, 100, 100] for i in range(55)]
        bars[24][4] = 110
        bars[25][3] = 110
        self.assertLess(stress(bars, 20)["gross"], 0)
        self.assertLess(stress(bars, 0)["net"], 0)
