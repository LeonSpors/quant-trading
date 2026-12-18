import unittest

from . import realtime as rt, selection as sel


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.engine = rt.paper.Engine(":memory:")
        self.addCleanup(self.engine.db.close)
        self.now = rt.clock()
        self.state = rt.initial()
        sel.start(self.state, self.now, rt.paper.ledger)
        self.deck = self.state["analysis"]
        self.a = self.state["accounts"][0]

    def test_limit(self):
        pace = sel.Budget()
        accepted = [i for i in range(6000) if not pace.delay(i / 100)]
        self.assertEqual(len(accepted), 90)
        self.assertGreater(pace.delay(59.999), 0)
        self.assertEqual(pace.delay(60), 0)

    def test_resume_no_forced_sale(self):
        self.a["position"] = dict(coin="ETH", alias="A", qty="-1")
        self.a["source"] = dict(direction=1)
        self.a["waitCost"] = 9999
        d = rt.Desk(self.engine, self.state)
        d.receive("reset", "Hyperliquid", self.now)
        d.receive("reset", "Bybit", self.now)
        d.advance(self.now + 100)
        self.assertIsNone(self.a["waitCost"])
        self.assertNotIn("exit", self.a["position"])
        d.receive(
            "state", "A", dict(stamp=self.now + 110, amounts={"ETH": "-2"}, lev=1)
        )
        self.assertNotIn("exit", self.a["position"])
        self.assertEqual(self.deck["resumes"], 1)
        d.receive("down", "Bybit", self.now + 200)
        self.assertIn("exit", self.a["position"])

    def test_resume_closed(self):
        self.a["position"] = dict(coin="ETH", alias="A", qty="1")
        d = rt.Desk(self.engine, self.state)
        d.receive("reset", "Hyperliquid", self.now)
        d.receive("state", "A", dict(stamp=self.now + 100, amounts={}, lev=1))
        self.assertIn("exit", self.a["position"])

    def test_rank_uses_prior_closes_and_groups(self):
        p = self.a["portfolio"]
        for alias in ("A", "B"):
            sel.expand(
                self.state,
                dict(alias=alias, kind="Mehr", checked=self.now),
                rt.paper.ledger,
            )
            a = self.deck["shadows"][alias][0]
            a["rounds"] = [
                dict(time=self.now - sel.DAY * (i % 3 + 1), net=1, fees=0.1, held=70000)
                for i in range(10)
            ]
            a["rounds"].append(dict(time=self.now, net=-50, fees=0.01, held=1))
        rows = sel.rank(self.deck, p, {"A": "B"}, self.now)
        self.assertEqual(sum(r["eligible"] for r in rows), 1)
        self.assertEqual(rows[0]["basis"], 10)
        self.assertEqual(rows[0]["adjusted"], 8)
        self.assertEqual(rows[0]["net"], -40)
        a["rounds"][0]["net"] = -9
        self.assertFalse(
            next(x for x in sel.rank(self.deck, p, {}, self.now) if x["alias"] == "B")[
                "eligible"
            ]
        )

    def test_analysis_isolation(self):
        d = rt.Desk(self.engine, self.state)
        self.engine.live_specs = {"Hyperliquid/ETH": dict(bps=4.5)}
        d.receive("reset", "Hyperliquid", self.now)
        for name in ("A", "B"):
            d.signal(
                dict(
                    alias=name,
                    coin="ETH",
                    kind="Neu",
                    stamp=self.now - 300,
                    first=self.now - 300,
                    seen=self.now - 100,
                    direction=1,
                    lev=1,
                    px="1440.8",
                )
            )
        self.assertEqual(len(self.deck["shadows"]), 2)
        self.assertFalse(any(a["pending"] for a in self.deck["selected"]))
        d.save(self.now)
        x = self.engine.view()["pulse"]
        self.assertEqual(len(x["rows"]), 12)
        self.assertNotIn("analysis", x)
        self.assertEqual(x["selection"]["after"]["receive"]["median"], 200)
        self.assertEqual(len(x["selection"]["portfolios"]["hl-180"]["rows"]), 2)
