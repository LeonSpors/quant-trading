import unittest
from unittest.mock import patch
from decimal import Decimal as D
from . import readiness as r
from .portfolio import Engine, ledger, portfolio, apply_quote, prepare, clock
from .connections import taker, Refused


class Checks(unittest.TestCase):
    def test_calendar(self):
        days = {i: 0.001 for i in range(90)}
        self.assertEqual(len(r.windows(days, 90 * r.DAY)), 3)
        del days[60]
        self.assertFalse(r.windows(days, 90 * r.DAY))
        series = dict(
            accountValueHistory=[[0, 10], [r.DAY, 12], [2 * r.DAY, 30]],
            pnlHistory=[[0, 0], [r.DAY, 2], [2 * r.DAY, 3]],
        )
        self.assertEqual(r.returns(series, 3 * r.DAY), {1: 0.2})

    def test_group(self):
        x = {i: i * 0.0001 for i in range(30)}
        rows = [
            (
                dict(
                    alias=k,
                    leverage=1,
                    actions={"open": 1},
                    windows=r.windows(x, 30 * r.DAY),
                ),
                x,
            )
            for k in ("a", "b")
        ]
        r.rank(rows)
        self.assertTrue(rows[0][0]["selected"])
        self.assertEqual(rows[1][0]["exclusion"], "Gruppe a")

    def test_actions(self):
        self.assertEqual(
            r.activity(
                [
                    dict(startPosition=n, side="A", sz=2, coin="BTC")
                    for n in (0, -1, 1, 2, 3)
                ]
            ),
            dict(open=1, add=1, flip=1, close=1, reduce=1),
        )

    def test_budget(self):
        with patch.object(r, "reads", r.deque()), patch.object(r, "denied", 0):
            r.limited(180, int, 1)
            with self.assertRaises(TimeoutError):
                r.limited(1, int, 2)
            self.assertEqual(r.denied, 1)

    def test_minimum_and_fees(self):
        self.assertEqual(taker("0.00055"), 5.5)
        with self.assertRaises(Refused):
            taker("NaN")
        spec = dict(size=".001", minimum="5", step=".001")
        self.assertEqual(r.minimum(spec, D("3000")), D("6"))
        p = portfolio("global", 180)
        r.setup(p, ledger, clock())
        a = p["lab"][-1]
        r.choose(a, {"Bybit/BTC": (0, [None] * 4 + [D(40000)])}, {"Bybit/BTC": spec})
        self.assertEqual(a["target"], "ETH")

    def test_stale(self):
        p = portfolio("hl", 180)
        t = clock()
        r.setup(p, ledger, t)
        a = p["lab"][0]
        prepare(
            a,
            [dict(alias="x", eligible=True, stamp=t + 1, coin="BTC", direction=1)],
            t + 2,
        )
        apply_quote(a, {}, {}, {}, False)
        self.assertIsNone(a["pending"])
        self.assertIn("30 Tage", r.evidence(a, t)["missing"])

    def test_upgrade(self):
        engine = Engine(":memory:")
        specs = {v + "/BTC": dict(bps=5) for v in ("Bybit", "Hyperliquid")}
        with (
            patch("gateway.portfolio.signals", return_value=[]),
            patch("gateway.portfolio.fetch_frames", return_value=({}, {})),
        ):
            engine.tick(None, specs)
            first = engine.load("state")
            engine.tick(None, specs)
        self.assertEqual(len(engine.view()["items"][0]["lab"]), 6)
        self.assertEqual(first["items"][0]["lab"], engine.s["items"][0]["lab"])
        self.assertEqual(engine.s["quality"], "Gestört")
        engine.db.close()
