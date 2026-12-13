import unittest

import numpy as np
from execution_study import BARS, limit_price, passive_fraction, simulate, summary


def sample(days=1):
    return {
        "prices": np.tile(
            np.array([100.0, 100.0, 100.0, 100.0, 1e5]), (BARS * days, 1, 1)
        ),
        "funding": np.zeros((days * 6, 1)),
        "risk": np.full((days * BARS, 1), 0.03),
        "trend": np.ones((days * 6, 1)),
        "spec": np.array([[0.01, 0.01, 5.0, 0.01]]),
    }


class ExecutionTests(unittest.TestCase):
    def test_limit_rounds_away(self):
        self.assertAlmostEqual(limit_price(100, 1, 0.1), 99.9)
        self.assertAlmostEqual(limit_price(100, -1, 0.1), 100.1)

    def test_touch_partial_full_and_queue(self):
        self.assertEqual(passive_fraction(100, 1, 0.01, 101, 100, 0), 0)
        self.assertEqual(passive_fraction(100, 1, 0.01, 101, 99.99, 0), 0.5)
        self.assertEqual(passive_fraction(100, -1, 0.01, 100.02, 97, 5), 0)
        self.assertEqual(passive_fraction(100, -1, 0.01, 100.5, 97, 5), 1)

    def test_no_late_fill(self):
        m = sample()
        m["prices"][1, 0, 2] = 90
        r = summary(simulate(m, [1], 0), 0)
        self.assertEqual(r["missed"], 1)
        self.assertEqual(r["trading_end"], 100)

    def test_passive_fees_and_funding(self):
        m = sample()
        m["prices"][0, 0, 2] = 99
        m["funding"][:, 0] = [0.02, 0, 0.001, 0, -0.0005, 0]
        r = summary(simulate(m, [1], 0), 1)
        self.assertEqual(r["trades"], 1)
        self.assertAlmostEqual(r["funding"], 0.05)
        self.assertAlmostEqual(r["execution"], 99.98 * 0.0002 + 100 * 0.00075)
        self.assertAlmostEqual(r["gross_end"], 100.02)

    def test_volume_cap(self):
        m = sample()
        m["prices"][0, 0, 2] = 99.0
        m["prices"][0, 0, 4] = 300.0
        r = summary(simulate(m, [1], 0), 0)
        self.assertEqual(r["partial"], 1)
        self.assertAlmostEqual(r["gross_end"], 100.006)

    def test_stop_on_entry_and_short_gap(self):
        m = sample()
        m["prices"][0, 0, 2] = 90.0
        self.assertAlmostEqual(
            summary(simulate(m, [1], 0), 0)["gross_end"], 100 - 99.98 * 0.045
        )
        m = sample()
        m["trend"] *= -1
        m["prices"][1, 0, :4] = 110.0
        r = summary(simulate(m, [-1], 0, "taker"), 0)
        self.assertAlmostEqual(r["gross_end"], 90.1)

    def test_sleeves_share_one_overhead(self):
        m = sample(2)
        paths = [simulate(m, [0, 0], 0, capital=100 / 3) for _ in range(3)]
        self.assertAlmostEqual(summary(sum(paths), 1)["net_end"], 100 - 24 / 365)
