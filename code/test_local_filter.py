import unittest

import numpy as np
import pandas as pd
from local_filter import BARS, MIN_PICKS, _accept, _examples, filter_targets


def fixture(days=130):
    idx = pd.date_range("2023-01-01", periods=days * BARS, freq="4h")
    frames = {
        key: pd.DataFrame({"o": 100.0, "c": end, "fund": 0.0}, index=idx)
        for key, end in [("A", 98.0), ("B", 102.0)]
    }
    return frames, pd.Series(1, index=idx, dtype="int16", name="chosen")


class FilterTests(unittest.TestCase):
    def test_signed_asset_positions(self):
        frames, t = fixture()
        self.assertEqual(filter_targets(frames, t).iloc[-1], 0)
        self.assertEqual(filter_targets(frames, -t).iloc[-1], -1)
        pd.testing.assert_series_equal(filter_targets(frames, 2 * t), 2 * t)
        self.assertEqual(filter_targets(frames, -2 * t).iloc[-1], 0)

    def test_labels_use_next_funding_not_opening(self):
        frames, targets = fixture()
        frame = frames["A"]
        frame.iloc[0, 2] = 0.04
        frame.iloc[BARS, 2] = 0.002
        _, y = _examples(frames, targets)
        self.assertAlmostEqual(y[0], -0.022)
        self.assertAlmostEqual(y[1], -0.02)
        self.assertTrue(np.isnan(y[-1]))

    def test_embargo_and_warmup(self):
        x = np.ones((MIN_PICKS + 3, 2))
        y = np.full(len(x), 0.0014)
        y[MIN_PICKS] = 0.1
        keep = _accept(x, y)
        self.assertTrue(keep[: MIN_PICKS + 1].all())
        self.assertFalse(keep[MIN_PICKS + 1])
        self.assertTrue(keep[MIN_PICKS + 2])

    def test_future_changes_do_not_change_today(self):
        frames, t = fixture()
        cutoff = 110 * BARS
        before = filter_targets(frames, t)
        features, _ = _examples(frames, t)
        frames["A"].iloc[cutoff:, :] = [1.0, 2.0, 0.09]
        t.iloc[cutoff + 1 :] = 2
        after = filter_targets(frames, t)
        new_features, _ = _examples(frames, t)
        np.testing.assert_allclose(features[:111], new_features[:111])
        pd.testing.assert_series_equal(
            before.iloc[: cutoff + BARS], after.iloc[: cutoff + BARS]
        )
        self.assertFalse(np.allclose(features[111:], new_features[111:]))

    def test_cash_excluded_from_training(self):
        frames, t = fixture()
        t.iloc[: 60 * BARS] = 0
        pd.testing.assert_series_equal(filter_targets(frames, t), t)

    def test_reject_gap_and_out_of_range(self):
        frames, t = fixture()
        with self.assertRaises(ValueError):
            filter_targets(frames, t.drop(t.index[66]))
        with self.assertRaises(ValueError):
            filter_targets(frames, 3 * t)

    def test_rolling_window_forgets_old_history(self):
        x = np.ones((400, 1))
        y = np.full(len(x), 0.001)
        y[:20] = 0.08
        self.assertTrue(_accept(x, y)[180])
        self.assertFalse(_accept(x, y)[-1])
