import sqlite3
import unittest

from discovery import claim, fingerprint, question
from discovery_rules import (
    DAY,
    HORIZONS,
    MINUTE,
    WINDOW,
    advance,
    event,
    execution,
    features,
    signals,
)
from discovery_study import inference, release, setup, tick
from lab_signals import SYMBOLS

T = DAY * 20000


def quote(t, mid=100):
    return {
        "ts": t,
        "mid": mid,
        "bid": mid - 0.01,
        "ask": mid + 0.01,
        "asks": [(mid + 0.01, 1)],
        "bids": [(mid - 0.01, 2)],
        "rate": 0.0001,
        "due": T + 90000 + (480 * MINUTE if t >= T + 90000 else 0),
        "mark": mid,
        "period": 480 * MINUTE,
        "step": 0.01,
        "minimum": 5,
        "minqty": 0.01,
        "oi": 100,
        "liq": 0,
        "prints": [(t, mid, 1000, False)],
    }


def market(t, trigger=False):
    q = {}
    for i, s in enumerate(SYMBOLS):
        mid = 100 if not trigger or i == 6 else 100.2
        q[s] = quote(t, mid)
        q["@" + s] = quote(t, mid + (0.15 if trigger and i == 3 else 0))
        if trigger and i == 1:
            q[s].update(oi=95, liq=-50000)
        if trigger and i == 2:
            q[s].update(rate=0.0005)
    return q


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.s = setup(self.db, T, fingerprint())

    def test_six_independent_rules(self):
        base = features(T, market(T), {})
        self.assertFalse(any(signals(base)[0]))
        rows = features(T + MINUTE, market(T + MINUTE, True), base)
        picks, breadth, regime = signals(rows)
        self.assertEqual(len(picks), 6)
        self.assertTrue(all(picks))
        self.assertEqual(
            [x[2] > 0 for x in picks], [False, True, False, True, True, True]
        )
        self.assertEqual(breadth, 7 / 8)
        self.assertEqual(regime, "Trend")
        self.assertEqual(picks[5][1], SYMBOLS[6])
        rows[SYMBOLS[3]]["lead"] = None
        self.assertIsNone(signals(rows)[0][3])

    def test_delayed_fill_funding_and_fees(self):
        leg = event(0, T, (1, "ETHUSDT", 1), "Trend")["legs"][0]
        self.assertFalse(advance(leg, T, quote(T), 1, 100))
        self.assertNotIn("entry", leg)
        results = []
        for i in range(1, 63):
            t = T + 5000 * i
            results.extend(advance(leg, t, quote(t, 100 if i == 1 else 99), 1, 100))
        a, b = [r for h, r in results]
        self.assertEqual(a["entry"], T + 5000)
        self.assertAlmostEqual(a["mae"], -0.49)
        self.assertEqual(a["funding"], 0)
        self.assertAlmostEqual(b["funding"], 0.49 * 99 * 0.0001)
        self.assertGreater(b["slip"], 0)
        self.assertGreater(b["fees"], 0)
        self.assertAlmostEqual(
            b["net"], b["gross"] - b["fees"] - b["slip"] - b["funding"]
        )

    def test_missed_and_depth(self):
        self.assertIsNone(execution(quote(T), 2))
        e = event(1, T, (1, "X", -1), "Trend")
        self.assertTrue(1 <= e["delay"] <= 14)
        self.assertEqual(event(1, T, (1, "X", -1), "Trend"), e)
        self.assertEqual(
            advance(e["legs"][0], T + 16000, quote(T + 16000), -1, 100),
            [(h, None) for h in HORIZONS],
        )

    def test_full_path_and_held_out(self):
        for i in range(0, 77 * 12, 2):
            t = T + i * 5000
            tick(self.db, self.s, t, market(t, i >= 12))
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) FROM events").fetchone()[0], 6
        )
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) FROM outcomes").fetchone()[0], 60
        )
        rows = release(self.db, self.s)["periods"][0]["rows"]
        for r in rows:
            self.assertEqual([c["n"] for c in r["cells"]], [1] * 5)
            self.assertEqual(r["book"]["closed"], 1)
            self.assertLess(r["control"]["balance"], 100)
        self.db.execute(
            "INSERT INTO events VALUES(?,?,?,?,?,?)",
            (T + WINDOW + 1, 1, "SEALED", 1, "Stress", 9),
        )
        self.s["last"] = T + WINDOW + 1000
        data = release(self.db, self.s)
        self.assertTrue(data["sealed"])
        self.assertNotIn("SEALED", str(data))
        self.s["last"] = T + 2 * WINDOW
        self.assertIn("SEALED", str(release(self.db, self.s)["periods"][1]))
        self.assertEqual(len(release(self.db, self.s)["periods"]), 3)

    def test_freeze_and_recovery(self):
        tick(self.db, self.s, T, market(T))
        self.assertEqual(setup(self.db, T + DAY, fingerprint()), self.s)
        with self.assertRaises(ValueError):
            setup(self.db, T, "changed")
        tick(self.db, self.s, T + MINUTE, market(T + MINUTE, True))
        self.assertFalse(self.s["active"])
        self.assertEqual(self.s["gaps"], 1)

    def test_multiplicity(self):
        self.assertIsNone(inference({1: 1})["p"])
        self.assertAlmostEqual(inference(dict.fromkeys(range(10), -1))["p"], 60 / 1024)
        self.assertEqual(inference({i: (-1) ** i for i in range(10)})["p"], 1)

    def test_review_once_per_week(self):
        self.s["last"] = T + DAY
        data = dict(release(self.db, self.s), start=T, gap=False, updated=T + DAY)
        self.assertIsNone(claim(self.db, data, T + DAY))
        for r in data["periods"][0]["rows"]:
            r["cells"][2].update(n=200, edge=-0.043)
        self.assertLess(len(question(data)), 397)
        self.assertIsNotNone(claim(self.db, data, T + DAY))
        self.assertIsNone(claim(self.db, data, T + DAY))
        data.update(sealed=True, updated=T + WINDOW)
        self.assertIsNone(claim(self.db, data, T + WINDOW))
