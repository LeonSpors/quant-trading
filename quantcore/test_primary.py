import unittest
from decimal import Decimal as D

from .diagnostic import returns, summary
from .history import DAY
from .primary import carry, clusters, pair_result, trend, wallet
from .research import gate, init


class PrimaryTests(unittest.TestCase):
    def test_calendar(self):
        prices = {i: 100 + i for i in range(91)}
        self.assertEqual(trend(prices, 91 * DAY), .2)
        prices[91] = 1
        self.assertEqual(trend(prices, 91 * DAY), .2)
        self.assertEqual(trend({i: 1 for i in prices}, 91 * DAY), 0)
        self.assertLess(trend({i: 100 - i for i in prices}, 91 * DAY), 0)
        del prices[50]
        self.assertIsNone(trend(prices, 91 * DAY))

    def test_cost_and_lag(self):
        bars = {c: {i: (100 + i, 100 + i) for i in range(110)} for c in ("BTC", "ETH")}
        rows = list(returns(bars))
        self.assertAlmostEqual(rows[0][0], .4 / 191)
        self.assertAlmostEqual(rows[0][0] - rows[0][1], .4 * .002)
        self.assertEqual(len(list(returns(bars, 2))), len(rows) - 1)
        self.assertLess(summary(rows)["net"], summary(rows)["gross"])

    def test_quorum(self):
        groups = clusters([(s, "BTC", 1, i * 60000) for s in "xy" for i in range(5)])
        votes = [dict(kind="Neu", source=s, coin="BTC", side=1, confirmed=5, known=6) for s in "xyz"]
        self.assertIsNone(wallet(votes[0], votes[:2], groups, "xyz", 2, 1, False)[0])
        self.assertGreater(wallet(votes[0], votes, groups, "xyz", 2, 1, False)[0], 0)
        self.assertIsNone(wallet(votes[0], votes, groups, "xyz", 1, 1, False)[0])
        self.assertIsNone(wallet(dict(kind="Mehr"), votes, groups, "xyz", 2, 1, False)[0])
        self.assertEqual(wallet(dict(kind="Zu"), [], {}, [], None, None, True)[0], 0)

    def test_pair(self):
        perp = dict(stream="Bybit/BTC", rules=dict(step=".01", size="0", minimum="5", bps=5),
                    levels=[[["100", "1"]], [["100.01", "1"]]], time=10)
        spot = dict(perp, stream="Bybit/BTC/spot")
        self.assertIsNone(carry(None, perp, 180, [".01"])[0])
        self.assertIsNone(carry(spot, perp, 180, ["-.001"])[0])
        entry, _ = carry(spot, perp, 180, [".01"])
        self.assertLess(entry["collateral"], 180)
        exit_pair, _ = carry(spot, perp, 180, [], False, entry["spot"][0])
        gross, net = pair_result(entry, exit_pair, [D("0")])
        self.assertLess(net, gross)
        self.assertLess(net, 0)
        self.assertIsNone(carry(spot, dict(perp, time=5000), 180, [".01"])[0])

    def test_gates(self):
        db = init(":memory:")
        self.addCleanup(db.close)
        for rule in "ABC":
            self.assertFalse(gate(rule, None)["eligible"])
