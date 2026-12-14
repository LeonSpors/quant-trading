import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from evolution import Flow, adapt, annotate, breed, decide, regime, select
from lab import Database
from lab_book import Book
from lab_daily import MINUTE, cycle, report
from lab_engine import initial
from lab_research import BASE, WARM, features, history, replay, signal, variants
from lab_signals import BLOCK, DAY, SYMBOLS

DAY_ID = 21000
NOW = DAY_ID * DAY


def study():
    result = {"daily": 0.003, "entries": 20, "net": 0.14, "dd": 0.05}
    return {
        "end": NOW,
        "incumbents": {"1": {"rule": BASE, "test": {"net": 0.1}}},
        "plans": {},
        "candidates": [
            {
                "id": 1,
                "rule": dict(
                    next(variants(DAY_ID)),
                    kind="Ausbruch",
                    filter="Alle",
                    exit="Folgestopp",
                ),
                **{k: result.copy() for k in ("train", "full", "test", "stress")},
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
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) FROM tournaments").fetchone()[0], 1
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

        def allowed(s, after=0):
            return (
                "next"
                in select(
                    s,
                    {
                        "1": {"rule": BASE, "since": after},
                        "4": {"rule": BASE, "since": NOW},
                    },
                    days,
                    "Trend",
                )["1"]
            )

        self.assertTrue(allowed(study()))
        self.assertFalse(allowed(study(), NOW - DAY))
        for window, key, value in [
            ("test", "daily", 0.001),
            ("test", "net", 0.09),
            ("stress", "net", -0.01),
            ("full", "dd", 0.2),
            ("train", "entries", 4),
        ]:
            s = study()
            s["candidates"][0][window][key] = value
            self.assertFalse(allowed(s))
        days[1]["complete"] = False
        self.assertFalse(allowed(study()))
        days[1]["complete"] = True
        for d in days:
            for a in d["ranking"]:
                a["daily"] = 0.004
        self.assertFalse(allowed(study()))

    def test_generation_is_bounded_and_reproducible(self):
        def evaluate(rule):
            return {"train": {"entries": 20, "net": rule["length"] / 100, "dd": 0.1}}

        rows = breed(42, evaluate)
        self.assertEqual(rows, breed(42, evaluate))
        self.assertEqual(len({json.dumps(x["rule"], sort_keys=True) for x in rows}), 48)
        self.assertEqual(sum(bool(x["parents"]) for x in rows), 24)
        self.assertTrue(all(p < x["id"] for x in rows for p in x["parents"]))

    def test_prior_training_leaders_are_retested(self):
        def evaluate(rule):
            return {"train": {"entries": 20, "net": 0.01, "dd": 0.02}}

        first = breed(42, evaluate)
        next_day = breed(43, evaluate, first[:2])
        carried = [x for x in next_day if x["generation"] == 0 and x["parents"]]
        self.assertEqual(len(carried), 2)
        self.assertEqual(len(next_day), 50)
        self.assertEqual(carried[0]["rule"], first[0]["rule"])

    def test_initial_probe_never_bypasses_risk_limits(self):
        for window, key, value, expected in [
            ("test", "net", -0.02, True),
            ("full", "net", -0.02, False),
            ("train", "dd", 0.2, False),
            ("test", "entries", 3, False),
        ]:
            s = study()
            s["candidates"][0][window][key] = value
            plan = select(s, {}, [], "Trend")["1"]
            self.assertEqual("next" in plan, expected)
            if expected:
                self.assertIn("warning", plan)

    def test_paper_weight_and_regime(self):
        days = [
            {
                "complete": True,
                "day": DAY_ID - i - 1,
                "ranking": [{"id": key, "daily": 0.01} for key in ("1M", "1T")],
            }
            for i in range(3)
        ]
        for d in days:
            annotate(
                d,
                [
                    {
                        "id": "1M",
                        "reason": "Marktphase",
                        "regime": "Trend",
                        "kind": "Ausbruch",
                    }
                ],
            )
        s = study()
        select(s, {}, days, "Trend")
        self.assertEqual(s["candidates"][0]["samples"], 3)
        self.assertGreater(s["candidates"][0]["score"], 0.0075)
        select(s, {}, days, "Seitwärts")
        self.assertEqual(s["candidates"][0]["samples"], 0)
        stats = dict.fromkeys(SYMBOLS, features(list(range(100, 220))))
        self.assertEqual(regime(stats), "Trend")
        rule = dict(s["candidates"][0]["rule"], kind="Funding")
        self.assertIsNone(decide(rule, stats, {})["symbol"])
        self.assertEqual(decide(rule, stats, {SYMBOLS[0]: 0.001})["side"], -1)
        rule["filter"] = "Seitwärts"
        self.assertIsNone(decide(rule, stats, {SYMBOLS[0]: 0.001})["symbol"])

    def test_pressure_and_absorption(self):
        b = Book()
        b.bids = {99: 4}
        b.asks = {100: 1}
        b.stamp = NOW
        for side, expected in [("Buy", "Buchdruck"), ("Sell", "Absorption")]:
            flow = Flow()
            for i in range(1, 41):
                flow.add(SYMBOLS[0], {"T": NOW - i * 1000, "S": side, "v": 1, "p": 100})
            books = {SYMBOLS[0]: b}
            self.assertIn(expected, flow.choose(NOW, books, 0.25)["detail"])
            self.assertIsNone(flow.choose(NOW + 5000, books, 0.25)["symbol"])

    def test_only_flat_pair_changes_and_persists(self):
        s = study()
        s["plans"] = {"1": {"next": s["candidates"][0]["rule"]}}
        self.db.execute("INSERT INTO tournaments VALUES(?,?)", (DAY_ID, json.dumps(s)))
        m = {
            "at": NOW,
            "prices": dict.fromkeys(SYMBOLS, [100] * 120),
            "specs": {},
            "choices": [{} for _ in range(5)],
        }
        a = self.store.lab.accounts[1]
        for field, value, reset in [
            ("qty", 1, 0),
            ("pending", {"left": 1}, None),
            ("halt", True, False),
            ("until", NOW + 1, 0),
        ]:
            a[field] = value
            adapt(self.store, m, NOW, False, Flow(), {})
            self.assertNotIn("1", self.store.state["slots"])
            a[field] = reset
        adapt(self.store, m, NOW, True, Flow(), {})
        self.assertNotIn("1", self.store.state["slots"])
        adapt(self.store, m, NOW, False, Flow(), {})
        self.assertEqual([e["id"] for e in self.store.lab.events], ["1M", "1T"])
        self.assertEqual(m["choices"][1:], [{}] * 4)
        self.store.save()
        reopened = Database(self.store.path)
        self.addCleanup(reopened.db.close)
        self.assertEqual(
            reopened.state["slots"]["1"]["rule"], s["candidates"][0]["rule"]
        )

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
