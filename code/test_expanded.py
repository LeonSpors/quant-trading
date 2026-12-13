"""Regression tests for the four-hour data feed and daily rankings."""

import unittest
from unittest.mock import patch

import expanded as ex
import numpy as np
import pandas as pd


class MarketDataTests(unittest.TestCase):
    def setUp(self):
        stamp = ex.FIRST.value // 10**6
        self.spec = {
            "symbol": "ETHUSDT",
            "contractType": "LinearPerpetual",
            "lotSizeFilter": {
                "qtyStep": "0.01",
                "minNotionalValue": "5",
                "minOrderQty": "0.01",
            },
            "priceFilter": {"tickSize": "0.1"},
        }
        self.candles = [
            [stamp + i * 14400000, 10, 12, 8, 11, 300, 3300] for i in reversed(range(6))
        ]
        self.funding = [
            {
                "symbol": "ETHUSDT",
                "fundingRateTimestamp": stamp + i * 28800000,
                "fundingRate": "-0.001",
            }
            for i in reversed(range(3))
        ]

    def read(self):
        with (
            patch.object(ex, "END", ex.FIRST + pd.Timedelta(days=1)),
            patch.object(
                ex, "fetch", return_value=(self.spec, self.candles, self.funding)
            ),
        ):
            return ex.history(None, "ETHUSDT")

    def test_exact_funding_timestamps_and_lots(self):
        df = self.read()
        self.assertEqual(list(df.fund), [-0.001, 0] * 3)
        self.assertEqual(df.step.iloc[0], 0.01)
        self.assertEqual(df.tick.iloc[0], 0.1)
        self.assertEqual(df.minimum.iloc[0], 5)

    def test_funding_gap(self):
        self.funding.pop(1)
        with self.assertRaisesRegex(ValueError, "funding"):
            self.read()

    def test_missing_candle(self):
        self.candles.pop(1)
        with self.assertRaisesRegex(ValueError, "candle"):
            self.read()

    def test_invalid_prices(self):
        self.candles[0][2] = 5
        with self.assertRaisesRegex(ValueError, "candle"):
            self.read()


class SignalTests(unittest.TestCase):
    def test_feature_causality(self):
        idx = pd.date_range(ex.FIRST, periods=181, freq="4h")
        bar = pd.DataFrame(
            {"c": np.arange(100, 281, dtype=float), "turnover": 100.0, "fund": 0.001},
            index=idx,
        )
        features = ex.features({"A": bar})
        t = idx[150]
        self.assertEqual(features["direction"].loc[t, "A"], 1)
        self.assertAlmostEqual(features["prior_funding"].loc[t, "A"], 0.006)
        self.assertEqual(features["liquidity"].loc[t, "A"], 600)
        bar.loc[t:, :] = 0.001
        after = ex.features({"A": bar})
        for key in features:
            pd.testing.assert_frame_equal(features[key].loc[:t], after[key].loc[:t])
        self.assertEqual(ex.rotation(after, 1).loc[t], 1)

    def test_universe_size_sign_and_daily_boundary(self):
        idx = pd.date_range(ex.FIRST, periods=13, freq="4h")
        rank = pd.DataFrame({"A": 1, "B": 2}, index=idx)
        direction = pd.DataFrame({"A": 1, "B": -1}, index=idx)
        rank.iloc[1:12, 1] = 0
        rank.iloc[12, :] = 0
        inputs = {"rank": rank, "direction": direction}
        self.assertEqual(list(ex.rotation(inputs, 2)), [-2] * 6 + [1] * 6 + [0])
        self.assertEqual(list(ex.rotation(inputs, 1)), [1] * 12 + [0])
        with self.assertRaises(ValueError):
            ex.rotation(inputs, 3)
