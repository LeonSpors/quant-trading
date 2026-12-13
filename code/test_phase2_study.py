import unittest

import numpy as np
import pandas as pd
from phase2_study import BPD, choose, metrics, replay, signals


def fixture(side=2):
    bars = np.full((BPD, 4, 5), 100.0)
    bars[:, :, 4] = 0
    inputs = (
        np.full((6, BPD), side),
        np.ones((BPD, 4)),
        np.full((BPD, 4), 0.05),
        np.ones((BPD, 4)),
    )
    return bars, inputs


class StudyTests(unittest.TestCase):
    def test_completed_bars_only(self):
        frame = pd.DataFrame(
            np.random.default_rng(42).lognormal(size=(2500, 4)),
            index=pd.date_range("2023-01-01", periods=2500, freq="15min"),
        )
        first = signals(frame)
        frame.iloc[2240:] = 100
        second = signals(frame)
        for k in range(4):
            a = first[k].T if k == 0 else first[k]
            b = second[k].T if k == 0 else second[k]
            np.testing.assert_allclose(a[:2241], b[:2241])

    def test_directional_funding_and_cost(self):
        for direction in (2, -2):
            bars, inputs = fixture(direction)
            bars[0:2, :, 4] = 0.001
            result = replay(bars, inputs, 0, 0, BPD)
            self.assertAlmostEqual(result[-1, 3], 0.099 * np.sign(direction))
            self.assertAlmostEqual(result[-1, 2], 0.1485)
            metrics(result, 1)

    def test_trailing_update_delayed_until_following_bar(self):
        bars, inputs = fixture()
        bars[0, 1, :4] = [100, 110, 99, 110]
        bars[1, 1, :4] = [110, 110, 103, 103]
        inputs[0][:, 1:] = 0
        inputs[0][1, 1] = 2
        path = replay(bars, inputs, 1, 0, BPD)
        self.assertAlmostEqual(path[-1, 1], 0.99 * 4.5)
        self.assertEqual(path[-1, -1], 1)

    def test_stop_gap_at_open(self):
        bars, inputs = fixture(-2)
        bars[1, 1, :4] = 110
        inputs[0][:, 2:] = 0
        self.assertAlmostEqual(replay(bars, inputs, 1, 0, BPD)[-1, 1], -0.99 * 10)

    def test_cash_gate(self):
        scores = [
            {"net_end": 99, "drawdown_pct": -10},
            {"net_end": 200, "drawdown_pct": -40},
        ]
        self.assertEqual(choose(scores), -1)
        self.assertEqual(choose(scores + [{"net_end": 101, "drawdown_pct": -10}]), 2)
        bars, inputs = fixture()
        account = metrics(replay(bars, inputs, -1, 0, BPD), 1)
        self.assertEqual(account["trades"], 0)
        self.assertAlmostEqual(account["net_end"], 100 - 12 / 365)

    def test_paper_replay_without_market_moves(self):
        from paper_replay import replay_paper

        idx = pd.date_range("2023-01-01", periods=24 * 96, freq="15min")
        flat = pd.DataFrame(
            {"o": 100.0, "h": 100.0, "l": 100.0, "c": 100.0, "fund": 0.0}, index=idx
        )
        row, logs = replay_paper(flat, idx[-96], 1)
        self.assertEqual(row["trades"], 0)
        self.assertEqual(len(logs), 1)
        self.assertAlmostEqual(logs.net.iloc[-1], 100 - 12 / 365)
        self.assertAlmostEqual(row["net_end"], logs.net.iloc[-1])

    def test_four_hour_exit_prevents_instant_reentry(self):
        bars, inputs = fixture()
        path = replay(bars, inputs, 6, 0, BPD)
        self.assertEqual(path[-1, -1], 6)
