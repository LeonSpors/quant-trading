import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from lab import Database
from lab_daily import MINUTE, adapt, cycle, reasons, report
from lab_engine import initial
from lab_research import BASE, WARM, features, history, replay, signal, variants
from lab_signals import BLOCK, DAY, SYMBOLS

DAY_ID = 21000
NOW = DAY_ID * DAY


def study():
    result = {"daily": 0.003, "entries": 20, "net": 0.14, "dd": 0.05}
    return {
        "end": NOW,
        "incumbent": {"rule": BASE, "test": {"net": 0.1}},
        "candidates": [
            {
                "rule": next(variants(DAY_ID)),
                **dict.fromkeys(("train", "full", "test", "stress"), result),
            }
        ],
    }


class DailyTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = Database(Path(folder.name) / "test.db")
        self.db = self.store.db
        self.addCleanup(self.db.close)
        for a in self.store.lab.accounts:
            a.update(started=NOW - DAY, status="running", decision=DAY_ID)
        self.store.save()

    def test_calendar_and_ranking(self):
        first = (DAY_ID - 1) * 1440
        self.db.executemany(
            "INSERT INTO points VALUES(?,?,?)",
            [
                (
                    i,
                    i * MINUTE,
                    json.dumps([100] * 10 if i < first else [101, 99] + [100] * 8),
                )
                for i in range(first - 1, first + 1440)
            ],
        )
        self.db.execute(
            "INSERT INTO events VALUES(?)",
            (
                json.dumps(
                    {"id": "1T", "reason": "Taker-Fill", "fee": 0.05, "t": NOW - 1}
                ),
            ),
        )

        def read():
            return report(self.db, initial(NOW - DAY), DAY_ID - 1, NOW)

        r = read()
        self.assertTrue(r["complete"])
        self.assertEqual(len(r["ranking"]), 10)
        self.assertEqual(r["hits"], 1)
        self.assertEqual(r["ranking"][-1]["id"], "1T")
        self.assertAlmostEqual(r["pairs"][0]["edge"], 0.02)
        self.assertEqual(r["pairs"][0]["saving"], 0.05)
        self.db.execute("INSERT INTO gaps VALUES(?)", (first,))
        self.assertFalse(read()["complete"])
        self.db.execute("DELETE FROM gaps")
        self.db.execute("DELETE FROM points WHERE slot=?", (first,))
        self.assertFalse(read()["complete"])

    @patch("lab_daily.notify")
    def test_restart_once_and_retry(self, notify):
        run = Mock(side_effect=[ValueError(), study()])
        cycle(self.db, NOW, run)
        run.assert_not_called()
        with self.assertRaises(ValueError):
            cycle(self.db, NOW + 5 * MINUTE, run)
        cycle(self.db, NOW + 6 * MINUTE, run)
        cycle(self.db, NOW + 7 * MINUTE, run)
        self.assertEqual(run.call_count, 2)
        notify.assert_called_once()
        self.assertTrue(
            json.loads(self.db.execute("SELECT payload FROM studies").fetchone()[0])[
                "blocked"
            ]
        )

    def test_requirements(self):
        days = [
            {
                "day": DAY_ID - i - 1,
                "ranking": [{"id": key, "daily": 0} for key in ("1M", "1T")],
                "complete": True,
            }
            for i in range(7)
        ]
        self.assertFalse(reasons(study(), days, 0))
        self.assertTrue(reasons(study(), days, NOW - DAY))
        self.assertTrue(reasons(study(), days[:-1], 0))
        for window, key, value in [
            ("test", "daily", 0.001),
            ("test", "net", 0.09),
            ("stress", "net", -0.01),
            ("full", "dd", 0.2),
            ("train", "entries", 4),
        ]:
            s = study()
            s["candidates"][0][window][key] = value
            self.assertTrue(reasons(s, days, 0))

    def test_only_flat_pair_changes_and_persists(self):
        s = study()
        s["blocked"] = []
        self.db.execute("INSERT INTO studies VALUES(?,?)", (DAY_ID, json.dumps(s)))
        m = {
            "at": NOW,
            "prices": dict.fromkeys(SYMBOLS, [100] * 120),
            "choices": [None] * 5,
        }
        a = self.store.lab.accounts[1]
        for field, value, reset in [
            ("qty", 1, 0),
            ("pending", {"left": 1}, None),
            ("halt", True, False),
            ("until", NOW + 1, 0),
        ]:
            a[field] = value
            adapt(self.store, m, NOW, False)
            self.assertNotIn("active", self.store.state)
            a[field] = reset
        adapt(self.store, m, NOW, True)
        self.assertNotIn("active", self.store.state)
        adapt(self.store, m, NOW, False)
        self.assertEqual([e["id"] for e in self.store.lab.events], ["1M", "1T"])
        self.assertEqual(m["choices"][1:], [None] * 4)
        self.store.save()
        reopened = Database(self.store.path)
        self.addCleanup(reopened.db.close)
        self.assertEqual(reopened.state["active"], s["candidates"][0]["rule"])

    def test_replay_costs_and_future_isolation(self):
        sym = SYMBOLS[0]
        bars = [(100, 100, 100, 100)] * (WARM + 12)
        spec = {
            "step": 0.001,
            "min_qty": 0.001,
            "minimum": 1,
            "interval": 2 * BLOCK,
            "fund": {NOW + DAY: 0.001},
        }
        data = {"start": NOW, "bars": {sym: bars}, "specs": {sym: spec}}
        choices = [{"symbol": sym, "side": 1, "stop": 0.02, "detail": ""}]
        base = replay(data, choices, 0, 1)
        self.assertAlmostEqual(base["gross"], 0)
        self.assertGreater(base["funding"], 0)
        self.assertLess(replay(data, choices, 0, 1, True)["net"], base["net"])
        bars[-1] = (120, 120, 120, 120)
        self.assertEqual(base, replay(data, choices, 0, 1))

    def test_rules_and_missing_prices(self):
        stats = dict.fromkeys(SYMBOLS, features(list(range(100, 220))))
        self.assertEqual(signal(BASE, stats)["symbol"], SYMBOLS[0])
        self.assertEqual(len(list(variants(1))), 24)
        with (
            patch(
                "lab_research.request",
                side_effect=[
                    [
                        {
                            "symbol": "BTCUSDT",
                            "lotSizeFilter": {},
                            "fundingInterval": 480,
                            "status": "Trading",
                        }
                    ],
                    [],
                ],
            ),
            self.assertRaises(ValueError),
        ):
            history("BTCUSDT", NOW)
