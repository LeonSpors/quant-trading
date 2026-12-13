import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from paper import Store
from paper_core import DAY, HOUR, Broker, account, signal

T = 1000 * DAY


def sample(end=T):
    return [
        {
            "t": end - i * HOUR,
            "o": 100.0,
            "h": 100.25,
            "l": 99.75,
            "c": 100.0,
            "funding": 0.0,
        }
        for i in range(720, 0, -1)
    ]


class PaperTests(unittest.TestCase):
    def setUp(self):
        self.bars = sample()
        self.s = account(T, 1)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "test.db"

    def test_decisions(self):
        self.assertEqual(signal(self.bars)[:3], ("range", "range", 0))
        for bar in self.bars[-120:]:
            bar.update(o=110, h=110.5, l=109.5, c=110)
        self.bars[-1].update(c=112, h=113)
        self.assertEqual(signal(self.bars)[:3], ("up", "trend", 1))
        self.bars[-1]["h"] = 250
        self.assertEqual(signal(self.bars)[:3], ("volatile", "cash", 0))

    def test_restart_and_emergency(self):
        with (
            patch("paper.clock", return_value=T),
            patch("paper_core.signal", return_value=("up", "trend", 1, 1)),
        ):
            for offset in [1, 2]:
                db = Store(self.db, 1)
                db.apply(self.bars, 100, 100.01, 0, False, T + offset)
            s = db.snapshot()
            self.assertEqual(len(s["orders"]), 1)
            self.assertLessEqual(s["leverage"], 3)
            self.assertGreater(s["position"], 0)
            db.apply(self.bars, 100, 100.01, 0, True, T + 3)
            rebuilt = Store(self.db, 1)
            rebuilt.apply(sample(T + HOUR), 100, 100.01, 0, False, T + HOUR)
            s = rebuilt.snapshot()
            self.assertEqual(s["status"], "halted")
            self.assertEqual(s["position"], 0)
            self.assertEqual(len(s["orders"]), 2)
            self.assertLess(s["equity"], 100)
            self.assertLess(s["net"], s["equity"])

    def test_atomic_gap_and_recovery(self):
        with patch("paper.clock", return_value=T):
            store = Store(self.db, 1)
        store.apply(self.bars, 100, 100, 0, False, T)
        before = store.snapshot()
        self.bars.pop(-3)
        with self.assertRaises(ValueError):
            store.apply(self.bars, 100, 100, 0, False, T + 2)
        self.assertEqual(store.snapshot(), before)
        store.offline()
        store.offline()
        self.assertEqual(store.snapshot()["status"], "offline")
        store.apply(sample(), 100, 100, 0, False, T + 4)
        self.assertEqual(store.snapshot()["status"], "running")

    def test_guardrails(self):
        for loss, status in [
            (3.1, "paused"),
            (7.5, "paused"),
            (15, "paused"),
            (26, "halted"),
        ]:
            s = account(T, 0)
            s["cash"] -= loss
            Broker(s, T, 100, 100).step(self.bars)
            self.assertEqual(s["status"], status)
            if loss == 7.5:
                self.assertGreater(s["pause_until"], T + DAY)

    def test_trailing_stop(self):
        with patch("paper_core.signal", return_value=("up", "trend", 1, 2)):
            Broker(self.s, T, 100, 100).step(self.bars)
            stop = self.s["stop"]
            Broker(self.s, T + HOUR, 101, 101).step(sample(T + HOUR))
            self.assertGreater(self.s["stop"], stop)
            Broker(self.s, T + HOUR + 1, 98, 98).step(sample(T + HOUR))
            self.assertEqual(self.s["position"], 0)

    def test_funding_only_once(self):
        b = Broker(self.s, T, 100, 100)
        b.trade(-1, "short")
        b.settle(T, 0.01, 100)
        self.assertEqual(self.s["funding"], 0)
        for _ in range(2):
            b.settle(T + 8 * HOUR, 0.01, 100)
        self.assertEqual(self.s["funding"], -1.0)

    def test_reject_stale_wide_or_late(self):
        with self.assertRaises(ValueError):
            Broker(self.s, T + HOUR, 100, 100).step(self.bars)
        with patch("paper_core.signal", return_value=("down", "trend", -1, 1)):
            for now, ask in [(T, 102), (T + 600000, 100)]:
                s = account(T, 1)
                Broker(s, now, 100, ask).step(self.bars)
                self.assertEqual(s["position"], 0)

    def test_cost_and_day_boundary(self):
        b = Broker(self.s, T, 100, 100)
        b.step(self.bars)
        Broker(self.s, T + DAY, 100, 100).step(sample(T + DAY))
        self.assertAlmostEqual(self.s["net"], 100 - 12 / 365)
        self.assertAlmostEqual(self.s["daily"], -12 / 36500)
