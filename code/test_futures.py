import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from futures_data import signals
from futures_engine import Settings, exit_trigger, replay
from futures_research import CONTROL, bootstrap, describe, walk


def sample(n=2):
    return pd.DataFrame(
        {
            "o": 100.0,
            "h": 101.0,
            "l": 99.0,
            "c": 100.0,
            "funding": 0.0,
            "side": 1,
            "distance": 5.0,
        },
        index=pd.date_range("2023-01-01", periods=n, freq="h"),
    )


class TestFutures(unittest.TestCase):
    def test_conflict_stop_first(self):
        for direction in (1, -1):
            self.assertEqual(
                exit_trigger(
                    direction, 100, 115, 85, 100 - 5 * direction, 100 + 10 * direction
                ),
                (100 - 5 * direction, "stop"),
            )

    def test_gap(self):
        x = sample()
        x.iloc[1, :4] = [90, 91, 89, 90]
        path, fills = replay(x)
        self.assertEqual(list(fills.reason), ["open", "gap_stop"])
        self.assertEqual(fills.reference.iloc[-1], 90)
        self.assertLess(path.equity.iloc[-1], 99)

    def test_target_short(self):
        x = sample()
        x.side = -1
        x.iloc[-1, 2] = 89
        path, fills = replay(x)
        self.assertEqual(fills.reason.iloc[-1], "target")
        self.assertGreater(path.equity.iloc[-1], 101)

    def test_costs_and_funding(self):
        x = sample()
        x.funding = 0.001
        for sign in (-1, 1):
            x.side = sign
            path, fills = replay(x)
            size = abs(fills.quantity.iloc[0])
            self.assertAlmostEqual(path.funding.sum(), sign * 0.1 * size)
            self.assertAlmostEqual(path.execution.sum(), 0.15 * size)
            self.assertAlmostEqual(
                path.equity.iloc[-1], 100 - (0.15 + sign * 0.1) * size
            )
            self.assertAlmostEqual(
                describe(path, fills, 100, 0)["net_end"], path.equity.iloc[-1]
            )

    def test_flatten_and_reverse(self):
        x = sample()
        x.iloc[1, 5] = -1
        _, fills = replay(x)
        self.assertEqual(list(fills.reason), ["open", "signal", "open", "end"])

    def test_minimum_and_interval(self):
        x = sample()
        x.iloc[0, 5] = 0
        for cfg in [Settings(interval=4), Settings(minimum=200)]:
            path, fills = replay(x, cfg)
            self.assertTrue(fills.empty)
            self.assertEqual(path.equity.iloc[-1], 100)

    def test_liquidation(self):
        x = sample()
        x.iloc[0, 2] = 80
        path, fills = replay(x, Settings(leverage=7, protected=False))
        self.assertEqual(fills.reason.iloc[-1], "liquidation")
        self.assertTrue((path.equity == 0).all())

    def test_invalid_input(self):
        x = sample()
        x.iloc[0, 0] = np.nan
        with self.assertRaises(ValueError):
            replay(x)

    def test_future_changes_do_not_affect_signals(self):
        x = sample(1000).drop(columns=["side", "distance"])
        x.c += np.sin(np.arange(len(x)) / 10)
        before = signals(x)
        x.iloc[900:, 1:4] = [200, 70, 200]
        after = signals(x)
        for key in before:
            cols = ["side", "distance"]
            pd.testing.assert_frame_equal(
                before[key].loc[: x.index[900], cols],
                after[key].loc[: x.index[900], cols],
            )

    def test_fixed_cost_bootstrap(self):
        result = bootstrap(np.zeros(50), 1, paths=20)
        self.assertEqual(result["median"], 88)
        self.assertEqual(result["loss_pct"], 100)
        self.assertEqual(result["goal_pct"], 0)

    def test_walk_uses_only_prior_windows(self):
        calls = []

        def fixed(data, name, start, end, initial=100, stress=1):
            calls.append((start, end))
            return replay(sample(), Settings(initial=initial))

        with patch("futures_research.simulate", side_effect=fixed):
            _, _, folds = walk(
                {}, pd.Timestamp("2023-02-01"), pd.Timestamp("2026-12-12"), 1
            )
        self.assertEqual(len(folds), 8)
        self.assertEqual(folds.iloc[-1].start, CONTROL.date())
        self.assertEqual(len(calls), 72)
        for i in range(0, len(calls), 9):
            start, end = calls[i + 8]
            self.assertLess(start, end)
            for a, b in calls[i : i + 8]:
                self.assertEqual(b, start)
                self.assertEqual(b - a, pd.Timedelta(days=365))
            if i:
                self.assertEqual(calls[i - 1][1], start)
