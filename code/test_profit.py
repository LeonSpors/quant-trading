import json
import sqlite3
import unittest

import numpy as np
from profit import restore, save
from profit_engine import account, earned, limit_order, match, plan, tick, trigger
from profit_rules import (
    DAY,
    MIN,
    SYMBOLS,
    TRIALS,
    WINDOW,
    candidates,
    decision,
    registry,
)
from profit_study import (
    advance,
    block_test,
    evaluate,
    fingerprint,
    initial,
    public,
    release,
    window,
)


def quote(t, mid=10):
    return {
        "ts": t,
        "mid": mid,
        "mark": mid,
        "ask": mid + 0.001,
        "bid": mid - 0.001,
        "bids": [(mid - 0.001, 10000)],
        "asks": [(mid + 0.001, 10000)],
        "step": 0.01,
        "minimum": 5,
        "minqty": 0.01,
        "due": DAY,
        "period": DAY,
        "rate": 0.001,
        "prints": [],
        "oi": 100,
        "liq": 0,
    }


def signal():
    return {
        "base": {"X": 1},
        "entries": [{"X": 1}] * 6,
        "neutral": {"X": 1, "Y": -1},
        "rank": 0.8,
        "ratio": 4,
        "vol": 0.002,
    }


class ProfitTests(unittest.TestCase):
    def test_protocol(self):
        self.assertEqual(len(fingerprint()), 64)
        self.assertEqual(len(registry()), 30)
        self.assertEqual(TRIALS, 138)
        with sqlite3.connect(":memory:") as db:
            d = restore(db, 10, "a")
            d["current"]["gaps"] = 3
            save(db, d, None)
            self.assertEqual(restore(db, 20, "a"), d)
            with self.assertRaises(ValueError):
                restore(db, 20, "b")

    def test_percentiles(self):
        self.assertEqual(
            [decision("1." + str(i), signal())[1] for i in range(6)],
            [True, True, True, False, True, False],
        )

    def test_entries(self):
        z = {
            "change": 0.01,
            "vol": 0.003,
            "quality": 2,
            "ratio": 5,
            "rate": 0.001,
            "breakout": True,
            "last": 0.001,
            "shock": -0.02,
            "liquid": 15000,
            "basis": 0.005,
            "oi": -0.02,
        }
        f = {k: z.copy() for k in "ABCD"}
        f["D"]["change"] = -0.03
        p = candidates(f, [1] * 10)
        self.assertEqual(p["rank"], 1)
        self.assertEqual([len(x) for x in p["entries"]], [1, 1, 1, 2, 1, 2])
        self.assertEqual(sum(p["neutral"].values()), 0)

    def test_minute_clock_and_replay(self):
        d = initial(1000, "abc")
        for minute in range(32):
            t = 1000 + minute * MIN
            q = {k: quote(t, 10 + minute * 0.01) for s in SYMBOLS for k in [s, "@" + s]}
            advance(d, t, q)
            advance(d, t + 1, q)
            for x in q.values():
                x["ts"] = t + 2000
            advance(d, t + 2000, q)
            d = json.loads(json.dumps(d, allow_nan=False))
        self.assertEqual(d["current"]["opportunities"], 1)
        self.assertEqual(d["current"]["accounts"]["5.0"][0]["fills"], 1)
        self.assertEqual(d["current"]["accounts"]["0.0"][0]["fills"], 0)

    def test_gates(self):
        d = initial(0, "a")
        release(d, WINDOW)
        d["current"]["accounts"]["0.0"][0]["gross"] = 1234567
        self.assertNotIn("1234567", json.dumps(public(d, {})))
        self.assertTrue(public(d, {})["sealed"])
        release(d, WINDOW * 2)
        self.assertEqual(len(public(d, {})["periods"]), 2)
        self.assertTrue(public(d, {})["sealed"])
        release(d, 3 * WINDOW)
        self.assertFalse(public(d, {})["sealed"])
        self.assertEqual(len(public(d, {})["periods"]), 3)
        self.assertTrue(
            all(x["status"] == "Unzureichend" for x in public(d, {})["registry"])
        )

    def test_statistics(self):
        p = block_test(np.array([[0.01, 0, -0.02]] * 30))
        self.assertLess(p[0], 0.05)
        self.assertEqual(p[1], 1)
        self.assertEqual(p[2], 1)
        w = window()
        w["samples"] = 43200
        w["days"] = [[i * 0.001] + [0.001 * i] * 30 for i in range(1, 31)]
        for pair in w["accounts"].values():
            for a in pair:
                a.update(closed=30, gross=3)
        r = evaluate(w)
        self.assertEqual(r[0]["verdict"], "Positiv")
        self.assertEqual(r[1]["verdict"], "Verworfen")
        self.assertAlmostEqual(r[0]["beta"], 0)
        json.dumps(r, allow_nan=False)
        w["invalid"] = 1
        self.assertEqual(evaluate(w)[0]["verdict"], "Datenlücke")

    def test_ledger(self):
        a = account()
        plan("5.0", a, signal(), {"X": quote(0)}, 0, 100, False)
        tick(a, {"X": quote(0)}, 500, 500, 100, {})
        self.assertEqual(a["fills"], 0)
        tick(a, {"X": quote(600)}, 600, 600, 100, {})
        x = quote(2000, 10.2)
        tick(a, {"X": x}, 2000, 2000, 100, {})
        self.assertEqual(a["closed"], 0)
        x["ts"] = 3000
        tick(a, {"X": x}, 3000, 3000, 100, {})
        self.assertEqual(a["closed"], 1)
        self.assertAlmostEqual(a["gross"], 1)
        self.assertAlmostEqual(earned(a), 1 - a["taker"] - a["slip"])
        self.assertGreater(a["taker"], 0)

    def test_funding_and_stress(self):
        pair = [account(), account()]
        for i, a in enumerate(pair):
            plan("5.0", a, signal(), {"X": quote(0)}, 0, 100, i)
            for t in (1000, 2000, DAY, DAY + 1000):
                tick(a, {"X": quote(t)}, t, t, 100, {})
            self.assertAlmostEqual(a["funding"], 0.05)
        self.assertGreater(pair[1]["slip"], pair[0]["slip"])
        self.assertGreater(pair[1]["taker"], pair[0]["taker"])

    def test_neutral(self):
        a = account()
        q = {"X": quote(1000), "Y": quote(1000)}
        plan("4.0", a, signal(), q, 0, 100, False)
        q["Y"]["asks"] = []
        q["Y"]["bids"] = []
        tick(a, q, 1000, 1000, 100, {})
        self.assertEqual(a["fills"], 0)
        self.assertEqual(a["taker"], 0)
        q["Y"] = quote(2000)
        tick(a, q, 2000, 2000, 100, {})
        self.assertEqual(a["active"]["notional"], 80)
        q["Y"]["minimum"] = 41
        b = account()
        plan("4.0", b, signal(), q, 0, 100, False)
        self.assertEqual(b["small"], 1)

    def test_spot(self):
        a = account()
        p = signal()
        p["entries"][5] = {"X": -1, "@X": 1}
        q = {"X": quote(1000), "@X": quote(1000, 9.95)}
        q["@X"]["due"] = 0
        plan("2.5", a, p, q, 0, 100, False)
        tick(a, q, 1000, 1000, 100, {})
        self.assertAlmostEqual(sum(x["qty"] for x in a["active"]["legs"].values()), 0)
        self.assertGreater(a["taker"], 0.06)

    def test_later_prints(self):
        x = quote(0)
        o = limit_order(x, 3, 1000)
        x["prints"] = [
            (1030, 9, 10, True),
            (1200, 9.999, 9999, True),
            (1220, 9.999, 2, True),
            (1250, 9, 2, False),
        ]
        self.assertEqual(match(o, x, 3, 1300), 1)
        self.assertEqual(match(o, x, 2, 1300), 0)

    def test_missed_and_partial(self):
        for size in (0, 1):
            a = account()
            plan("0.0", a, signal(), {"X": quote(0)}, 0, 100, False)
            for t in (1000, 20000, 30 * MIN):
                x = quote(t, 11 if t == 30 * MIN else 10)
                x["prints"] = [(2000, 9.95, size, True)]
                tick(a, {"X": x}, t, t, 100, {})
            self.assertEqual(a["partial"], size)
            self.assertEqual(a["misses"], 1 - size)
            self.assertEqual(a["missed"], 5 - size)

    def test_exits(self):
        for i in range(6):
            tr = {"key": "3." + str(i), "vol": 0.002, "high": 0.02, "half": False}
            self.assertEqual(trigger(tr, 0, 30 * MIN, False), "exit")
            if i == 2:
                self.assertEqual(trigger(tr, 0.01, 1000, False), "exit")
            if i == 4:
                self.assertEqual(trigger(tr, 0, 1000, True), "exit")
            if i == 5:
                self.assertEqual(trigger(tr, 0.006, 1000, False), "partial")

    def test_expired_signal(self):
        a = account()
        plan("5.0", a, signal(), {"X": quote(0)}, 0, 100, False)
        tick(a, {"X": quote(MIN)}, MIN, MIN, 100, {})
        self.assertIsNone(a["active"])
        self.assertEqual(a["fills"], 0)
        self.assertEqual(a["misses"], 1)
