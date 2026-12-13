import sqlite3
import unittest
from decimal import Decimal as D
from unittest.mock import patch

import bybit_spot as spot


class SpotTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE fills (time_ms, asset, quantity, price, fee, cash)")
        self.quote = dict(ask1Price="10", bid1Price="9", ask1Size="10", bid1Size="10")
        limits = dict(basePrecision="0.01", minOrderQty="0.01", minOrderAmt="5",
                      maxMarketOrderQty="50", maxOrderAmt="500")
        self.info = dict(status="Trading", lotSizeFilter=limits)

    def trade(self, side="buy", budget="10"):
        with patch.object(spot, "market", side_effect=[(1, [self.info]), (2, [self.quote])]):
            spot.fill(self.db, "BTCUSDC", side, D(budget), 25)

    def test_round_trip(self):
        self.trade()
        self.assertEqual(spot.balances(self.db)["BTC"], D("0.99"))
        self.trade("sell")
        wallet = spot.balances(self.db)
        self.assertEqual(wallet["BTC"], 0)
        self.assertEqual(wallet["USDC"], 100 - D("9.90") * D("1.0025") + D("8.91") * D("0.9975"))

    def test_rejections_leave_balance_unchanged(self):
        for budget in ("4", "101", "-1", "NaN"):
            with self.assertRaises(ValueError):
                self.trade(budget=budget)
        with self.assertRaises(ValueError):
            self.trade("sell")
        self.quote["ask1Size"] = "0.1"
        with self.assertRaises(ValueError):
            self.trade()
        self.assertEqual(spot.balances(self.db)["USDC"], 100)

    def test_closed_days_only(self):
        rows = [[day * spot.DAY, 0, 0, 0, str(day)] for day in (3, 2, 1)]
        with patch.object(spot, "market", return_value=(3 * spot.DAY + 1, rows)):
            self.assertEqual(list(spot.daily_closes("BTCUSDC", 2).values()), [1, 2])
            rows.pop(1)
            with self.assertRaises(ValueError):
                spot.daily_closes("BTCUSDC", 2)
