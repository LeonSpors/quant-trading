import json
import random
import tempfile
import unittest
from pathlib import Path

from .collector import record, setup
from .handoff import validations, path_for
from .history import DAY, archive, digest, ingest
from .research import init, log
from .validation_replay import replay
from .validation_stats import SCENARIOS, START, evaluate
from .validator import GRACE, SCOPES, STUDY, refresh, store, withdraw

ACCOUNT = "Bybit/180"
STREAM = "Bybit/BTC"
T = START * DAY
SPEC = dict(step="0.01", size="0.01", minimum="5", bps=5, interval=DAY)
DEPTH = [[["100", "3"]], [["100.01", "3"]]]


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.history = archive(":memory:")
        setup(self.history)
        self.research = init(":memory:")
        self.db = store(self.root / "state.sqlite")
        for db in self.history, self.research, self.db:
            self.addCleanup(db.close)
        for db, stream in [(self.history, STREAM), (self.research, STREAM + "/spot")]:
            db.execute("insert into rules values(?,?,?)", (stream, T, json.dumps(SPEC)))

    def book(self, t, depth=DEPTH):
        record(self.history, STREAM, T+t, T+t+1, depth)

    def test_partial_day_and_recovery(self):
        now = T + DAY + GRACE - 1
        reports = refresh(self.db, self.history, self.research, now, self.root)
        self.assertEqual(len(reports), 12)
        self.assertTrue(all(r["full"]["days"] == 0 for r in reports.values()))
        self.assertFalse(validations(now, self.root))
        later = refresh(self.db, self.history, self.research, now+1, self.root)
        self.assertTrue(all(not r["evidence"]["data_verified"] for r in later.values()))
        self.assertEqual(later[ACCOUNT, "A"]["warmup_days"], 1)
        path_for(self.root, ACCOUNT, "B").unlink()
        copy = store(":memory:")
        self.addCleanup(copy.close)
        self.db.backup(copy)
        self.assertEqual(refresh(copy, self.history, self.research, now+2, self.root), later)
        self.assertEqual(copy.execute("select count(*) from daily").fetchone()[0], 12)
        self.assertEqual(len(list(self.root.glob("*.json"))), 12)
        withdraw(self.root, now+3)
        self.assertFalse(validations(now+3, self.root))

    def test_trend_and_causality(self):
        log(self.research, ACCOUNT, "A", digest(STREAM, START), T+100, "candidate", .1)
        self.book(100)
        self.book(10100)
        self.book(20100, [[["102","1"]],[["103","1"]]])
        states = {}
        rows, _ = replay(self.history, self.research, START, states, 0)
        row = rows[ACCOUNT, "A"]
        self.assertEqual(row["base"]["fills"], 1)
        self.assertEqual(states[ACCOUNT, "A", "base"]["ledger"]["positions"]["A/"+STREAM]["opened"], T+10101)
        self.assertEqual(states[ACCOUNT, "A", "late"]["ledger"]["positions"]["A/"+STREAM]["opened"], T+20101)
        self.assertAlmostEqual(row["double"]["fees"], 2 * row["base"]["fees"])
        self.assertGreater(row["base"]["net"], row["late"]["net"])
        self.assertFalse(row["verified"])
        self.assertTrue(row["causal"])

    def test_wallet_and_invalid_link(self):
        for index, (kind, target) in enumerate([("Neu", .1), ("Zu", 0)]):
            t = T + index*10000
            ingest(self.history, index+1, t+10, dict(signal=dict(alias="a", coin="BTC", direction=1,
                   kind=kind, stamp=t+1, seen=t+3, checked=t+5, px="100")))
            ident = self.history.execute("select id from signals where kind=?", (kind,)).fetchone()[0]
            log(self.research, ACCOUNT, "B", ident, t+12, "candidate", target)
            self.book(index*10000+20)
        log(self.research, ACCOUNT, "B", "unknown", T+40000, "candidate", .1)
        rows, _ = replay(self.history, self.research, START, {}, 0)
        row = rows[ACCOUNT, "B"]
        self.assertFalse(row["causal"])
        self.assertEqual(len(row["base"]["closed"]), 1)
        self.assertLess(row["base"]["net"], row["base"]["gross"])

    def test_carry_pair(self):
        self.history.execute("insert into payments values(?,?,?,?)", (STREAM, T, T+2, ".01"))
        record(self.research, STREAM+"/spot", T+10, T+11, DEPTH)
        log(self.research, ACCOUNT, "C", digest(STREAM, T+10), T+11, "candidate", ".35")
        self.book(10010)
        rows, _ = replay(self.history, self.research, START, {}, 0)
        self.assertEqual(rows[ACCOUNT, "C"]["base"]["fills"], 0)
        record(self.research, STREAM+"/spot", T+11000, T+11001, DEPTH)
        states = {}
        rows, _ = replay(self.history, self.research, START, states, 0)
        self.assertEqual(rows[ACCOUNT, "C"]["base"]["fills"], 1)
        self.assertEqual(len(states[ACCOUNT,"C","base"]["ledger"]["positions"]), 2)

    def test_statistics_and_short_history(self):
        rng = random.Random(42)
        rows = []
        for i in range(120):
            row = dict(day=START+i, verified=True, causal=True)
            for k in SCENARIOS:
                r = rng.uniform(-.002, .003)
                row[k] = dict(net=r, gross=r+.0001, fees=.01, funding=0, worst=-.001,
                              closed=[(str(i%4), r*180)])
            rows.append(row)
        stats = evaluate("B", rows, [.1, .2, .3])
        self.assertEqual(stats["validation"]["days"], 36)
        self.assertEqual(stats["stage_reached"], "BACKTEST")
        self.assertNotIn("prob_drawdown_within_limit", stats["evidence"])
        self.assertIn("overfit_probability", stats["evidence"])
        self.assertEqual(len(SCOPES), 12)

    def test_completed_validation_is_scoped(self):
        days = 1095
        # Deterministic fixtures exercise the actual gates without patching thresholds.
        for i in range(days):
            row = dict(day=START+i, verified=True, causal=True, decisions=1, coverage=1)
            for j, k in enumerate(SCENARIOS):
                net = (.001 if i % 2 else -.0002) - j * .00004
                row[k] = dict(net=net, gross=net+.0001, fees=.018, funding=0, worst=-.001,
                              closed=[(str((i//2)%4), net*180)])
            for account, rule in SCOPES:
                body = dict(row, verified=(account,rule) == (ACCOUNT,"B"))
                if not body["verified"]:
                    for k in SCENARIOS:
                        body[k] = dict(row[k], net=0, gross=0, fees=0, closed=[])
                self.db.execute("insert into daily values(?,?,?,?,?)",
                                (STUDY, START+i, account, rule, json.dumps(body)))
        self.db.execute("insert into checkpoint values(?,?,?,?)", (STUDY, START+days, 0, "[]"))
        self.db.commit()
        stamp = (START+days)*DAY+GRACE
        result = refresh(self.db, self.history, self.research, stamp, self.root)
        self.assertEqual(result[ACCOUNT, "B"]["stage_reached"], "PAPER")
        self.assertEqual(list(validations(stamp, self.root)), [(ACCOUNT,"B")])
        self.assertFalse(validations(stamp+2*DAY, self.root))
