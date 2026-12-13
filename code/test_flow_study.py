import unittest

import numpy as np
import pandas as pd
from flow_study import conditions, replay


def bars():
    idx = pd.date_range("2023-02-01", periods=144, freq="4h")
    return pd.DataFrame(
        {
            "o": 100.0,
            "c": 100.0,
            "l": 99.0,
            "h": 101.0,
            "turnover": 500.0,
            "fund": 0.0,
            "min_qty": 0.01,
            "step": 0.01,
            "minimum": 5.0,
            "oi": np.arange(1.0, 145.0),
            "flow_volume": 100.0,
            "taker_buy_volume": 60.0,
        },
        index=idx,
    )


class TestFlow(unittest.TestCase):
    def test_publication_delay_and_direction(self):
        for direction in (1, -1):
            frame = bars()
            frame.c = 100 + direction * np.arange(len(frame)) * 0.35
            frame.taker_buy_volume = 50 + direction * 15
            self.assertTrue(conditions(frame).both.iloc[-1])
            frame.loc[frame.index[-2:], ["oi", "taker_buy_volume"]] = [
                1,
                50 - direction * 50,
            ]
            self.assertTrue(conditions(frame).both.iloc[-1])
            frame.loc[frame.index[-3], "oi"] = 1
            self.assertFalse(conditions(frame).rising.iloc[-1])
            self.assertTrue(conditions(frame).flow.iloc[-1])

    def test_hold_after_confirmation(self):
        frame = bars().iloc[:6].copy()
        frame["side"] = 1
        frame["both"] = False
        frame.loc[frame.index[1], "both"] = True
        frame.loc[frame.index[2], "fund"] = 0.001
        row = replay(frame, "both", monthly=0)
        self.assertEqual(row["trades"], 1)
        self.assertAlmostEqual(row["funding"], 0.099)
        self.assertAlmostEqual(row["net_end"], 100 - 99 * (0.001 + 0.0015))

    def test_cash_before_confirmation(self):
        frame = bars()
        frame["side"] = -1
        frame["both"] = False
        row = replay(frame, "both")
        self.assertEqual(row["trades"], 0)
        self.assertAlmostEqual(row["net_end"], 100 - 24 * 12 / 365)
