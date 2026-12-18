import unittest
from . import realtime as rt


class RealTimeTests(unittest.TestCase):
    def setUp(self):
        self.engine = rt.paper.Engine(":memory:")
        self.addCleanup(self.engine.db.close)
        self.desk = rt.Desk(self.engine, rt.initial())
        self.t = rt.clock()
        self.trade = dict(
            stamp=self.t - 100,
            seen=self.t - 50,
            tid="1",
            coin="ETH",
            side=1,
            size="1",
            px="1440.8",
        )
        self.base = dict(stamp=self.t - 200, lev=1, amounts={"ETH": "1"})
        self.after = dict(stamp=self.t, lev=1, amounts={"ETH": "2"})
        self.desk.receive("reset", "Hyperliquid", self.t - 1000)
        self.engine.live_specs = {"Hyperliquid/ETH": dict(bps=4.5)}

    def test_matching(self):
        d = self.desk
        d.receive("state", "A", self.base)
        d.receive("trade", "A", self.trade)
        d.receive("trade", "A", self.trade)
        self.assertEqual(d.s["duplicates"], 1)
        self.assertFalse(d.s["events"])
        d.receive("state", "A", self.after)
        self.assertEqual(d.s["events"][0]["kind"], "Mehr")
        self.assertEqual(sum(bool(a["pending"]) for a in d.s["accounts"]), 2)
        d.advance(self.t)
        self.assertFalse(any(a["position"] for a in d.s["accounts"]))
        self.engine.s["halt"] = True
        d.advance(self.t)
        self.assertFalse(any(a["pending"] for a in d.s["accounts"]))

    def test_baseline_and_gaps(self):
        d = self.desk
        d.receive("trade", "A", self.trade)
        d.receive("state", "A", self.base)
        d.receive("state", "A", dict(self.after, amounts={}))
        d.advance(self.t + 500)
        self.assertEqual(d.s["unverified"], 1)
        self.assertFalse(d.s["events"])
        d.receive("down", "Hyperliquid", self.t)
        self.assertFalse(d.baseline)

    def test_restart_and_view(self):
        d = self.desk
        d.receive("trade", "A", self.trade)
        d.save(self.t)
        pulse = self.engine.view()["pulse"]
        self.assertEqual(len(pulse["rows"]), 12)
        self.assertNotIn("seen", pulse)
        restored = rt.Desk(self.engine, self.engine.load("p48"))
        restored.receive("trade", "A", self.trade)
        self.assertEqual(restored.s["duplicates"], 1)

    def test_consensus(self):
        a = dict(
            alias="a",
            stamp=100,
            checked=125,
            coin="ETH",
            lev=1,
            direction=1,
            kind="Mehr",
        )
        b = dict(a, alias="b", stamp=130)
        self.assertFalse(rt.consensus([a], a, {}))
        self.assertTrue(rt.consensus([a], b, {}))
        self.assertFalse(rt.consensus([a], b, {"a": "b"}))
        self.assertFalse(rt.consensus([a], dict(b, stamp=60101), {}))
        group = rt.clusters(dict(rows=[dict(alias="a", correlation=[0.9, "b"])]), [])
        self.assertEqual(group["a"], group["b"])

    def test_overtaken_trade(self):
        d = self.desk
        d.receive("state", "A", self.base)
        d.receive("state", "A", self.after)
        d.receive("trade", "A", self.trade)
        d.advance(self.t + 500)
        self.assertEqual(d.s["unverified"], 0)
        self.assertEqual(d.s["events"][0]["kind"], "Mehr")

    def test_first_sufficient_ask_and_recovery(self):
        d = self.desk
        key = "Hyperliquid/ETH"
        self.engine.live_specs[key].update(
            step=".001", size=".001", minimum="1", interval=3600000
        )
        d.receive("state", "A", self.base)
        d.receive("trade", "A", self.trade)
        d.receive("state", "A", self.after)
        t = d.s["events"][0]["checked"]
        a = next(a for a in d.all_accounts() if a["pending"])
        for dt, depth in [(0, "1"), (1, ".0001"), (2, "1")]:
            d.receive("book", key, [t + dt, "1440", "1", "1441", depth])
            d.advance(t + dt)
            self.assertEqual(bool(a["position"]), dt == 2)
        self.assertEqual(a["execution"], 2)
        d.save(t + 2)
        restored = rt.Desk(self.engine, self.engine.load("p48"))
        self.assertIn("A", restored.recover)
        restored.receive("trade", "A", self.trade)
        self.assertEqual(restored.s["duplicates"], 1)
        d.receive("state", "A", dict(self.after, stamp=t + 3, amounts={}))
        self.assertEqual(a["exitReason"], "Trade fehlt")
        self.assertIn("exit", a["position"])

    def test_filter(self):
        a = dict(label=rt.RULES[2])
        e = dict(lev=1, checked=10001, first=5000)
        self.assertEqual(rt.candidate(a, e, [], {}, None, 5), "Verzögerung")
        self.assertEqual(
            rt.candidate(a, dict(e, first=9900), [], {}, None, 5), "Kurs fehlt"
        )
        self.assertEqual(rt.candidate(a, dict(e, lev=4), [], {}, None, 5), "Hebel")
