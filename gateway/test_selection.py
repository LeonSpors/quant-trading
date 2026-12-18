import unittest
from unittest.mock import patch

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

    def comparison_entry(self, ask="100.01"):
        sel.start_comparison(self.deck, self.now, rt.paper.ledger)
        self.d = rt.Desk(self.engine, self.state)
        self.d.connected["Hyperliquid"] = True
        self.d.baseline["A"] = dict(stamp=self.now, amounts={"ETH": "1"})
        self.key = "Hyperliquid/ETH"
        self.engine.live_specs = {
            self.key: dict(
                bps=4.5, step=".001", size=".001", minimum="1", interval=10**14
            )
        }
        with patch.object(rt, "clock", return_value=self.now):
            self.d.signal(
                dict(
                    alias="A",
                    coin="ETH",
                    kind="Neu",
                    stamp=self.now - 10,
                    first=self.now - 10,
                    seen=self.now - 5,
                    lev=1,
                    px="100",
                    direction=1,
                    reference={},
                )
            )
        self.quote(0, "100.10")
        self.quote(1, ask)
        return {
            a["arm"]: a
            for a in self.deck["p54"]["accounts"]
            if a["portfolio"] == "hl-180"
        }

    def quote(self, offset, ask="100.01", bid="100"):
        t = self.now + offset
        self.d.receive("book", self.key, [t, bid, "10", ask, "10"])
        self.d.advance(t)

    def reduce(self, kind="Weniger"):
        with patch.object(rt, "clock", return_value=self.now + 100):
            event = dict(alias="A", coin="ETH", kind=kind)
            if kind not in ("Lücke", "Gegenhandel"):
                event.update(
                    lev=1,
                    first=self.now,
                    stamp=self.now,
                    seen=self.now + 10,
                    direction=-1,
                    px="100",
                    reference={},
                )
            self.d.signal(event)

    def test_cost_only_and_isolated_restart(self):
        arms = self.comparison_entry("100.04")
        self.assertIsNone(arms["cost"]["position"])
        self.assertEqual(sel.comparison(arms["cost"])["filtered"], 1)
        self.assertTrue(all(arms[k]["position"] for k in ("control", "hold")))
        self.d.save(self.now + 2)
        saved = self.engine.load("p48")["analysis"]
        sel.start_comparison(saved, self.now + 20, rt.paper.ledger)
        self.assertEqual(saved["p54"], self.deck["p54"])
        self.assertEqual(len(saved["p54"]["accounts"]), 12)
        self.assertTrue(
            self.engine.db.execute(
                "select count(*) from journal where body like '%p54%'"
            ).fetchone()[0]
        )

    def test_hold_only_and_net(self):
        arms = self.comparison_entry()
        self.reduce()
        self.quote(101)
        for k in ("control", "cost"):
            self.assertEqual(arms[k]["closed"], 1)
        self.quote(60001)
        self.assertTrue(arms["hold"]["position"])
        self.quote(60002)
        row = sel.comparison(arms["hold"])
        self.assertEqual(row["deferred"], 1)
        self.assertEqual(row["closed"], 1)
        self.assertAlmostEqual(row["net"], row["equityNet"])
        self.assertAlmostEqual(
            row["gross"] - row["fees"] - row["funding"] - row["spread"], row["net"]
        )

    def test_hold_never_blocks_protection(self):
        for kind in ("Zu", "Wechsel", "Lücke", "Gegenhandel"):
            with self.subTest(kind=kind):
                self.state = rt.initial()
                sel.start(self.state, self.now, rt.paper.ledger)
                self.deck = self.state["analysis"]
                a = self.comparison_entry()["hold"]
                self.reduce()
                self.reduce(kind)
                self.quote(101)
                self.assertIsNone(a["position"])
                self.assertEqual(a["rounds"][0]["exit"], kind)

    def test_hold_halt(self):
        a = self.comparison_entry()["hold"]
        self.reduce()
        self.engine.s["halt"] = True
        self.quote(200)
        self.assertEqual(a["position"]["exit"], self.now + 200)
        self.quote(201)
        self.assertIsNone(a["position"])

    def test_hold_disconnect(self):
        a = self.comparison_entry()["hold"]
        self.reduce()
        self.d.receive("down", "Hyperliquid", self.now + 200)
        self.assertIn("exit", a["position"])
        self.assertEqual(a["exitReason"], "Beobachtungslücke")

    def test_hold_stop_loss(self):
        a = self.comparison_entry()["hold"]
        self.reduce()
        self.quote(200, "90.01", "90")
        self.quote(201, "90.01", "90")
        self.assertIsNone(a["position"])
        self.assertEqual(a["rounds"][0]["exit"], "Risiko / Zeit")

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
