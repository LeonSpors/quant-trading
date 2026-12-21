import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .collector import record, setup
from .execution import ACCOUNTS, balance, reconcile
from .handoff import VERSION, approved, enqueue, finish_validation, path_for, validations
from .history import DAY, archive, digest, ingest
from .lifecycle import GATES
from .paper import cycle, open_ledger
from .research import init, markets, wallets

ACCOUNT = "Bybit/180"
STREAM = "Bybit/BTC"
SPEC = dict(step="0.01", size="0.01", minimum="5", bps=5, interval=DAY)
DEPTH = [[["100", "3"]], [["100.01", "3"]]]


def fixture(rule):
    evidence = {c.key: c.limit for s in ("RESEARCH", "BACKTEST", "VALIDATION") for c in GATES[s]}
    evidence.update(two_profitable_markets=True, min_market_closures=15,
                    largest_symbol_share=.6 if rule in ("A", "C") else .4,
                    sharpe_delayed=1, max_drawdown=-.05, total_net=.05,
                    sharpe_double_costs=.7, pnl_without_top2=1)
    return dict(account=ACCOUNT, rule=rule, version=VERSION, stage_reached="PAPER",
                scope="USDC-observed-books", dataset=digest("fixture"),
                completed=1, expires=DAY * 200, evidence=evidence)


class HandoffTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = archive(":memory:")
        setup(self.source)
        self.rules = init(":memory:")
        self.path = self.root / "paper.sqlite"
        self.paper = open_ledger(self.path)
        for db in (self.source, self.rules, self.paper):
            self.addCleanup(db.close)
        for db, key in [(self.source, STREAM), (self.rules, STREAM + "/spot")]:
            db.execute("insert into rules values(?,?,?)", (key, 1, json.dumps(SPEC)))

    def grant(self, rule):
        finish_validation(self.root, fixture(rule))
        return validations(10, self.root)

    def poll(self, stamp):
        cycle(self.paper, self.source, stamp, self.rules, validations(stamp, self.root))

    def positions(self):
        return balance(self.paper, ACCOUNT)["positions"]

    def test_strict_scope(self):
        report = fixture("A")
        for key, bad in (("causal", 1), ("days", 1094), ("trades", 30.5),
                         ("sharpe", float("inf")), ("overfit_probability", -1),
                         ("walk_forward_sharpe", None), ("total_net", True)):
            self.assertFalse(approved(dict(report["evidence"], **{key: bad})))
        for key, bad in (("version", "old"), ("scope", "USDT"), ("stage_reached", "LIVE"),
                         ("completed", 11), ("expires", 10), ("dataset", "unverified")):
            finish_validation(self.root, dict(report, **{key: bad}))
            self.assertFalse(validations(10, self.root))
        self.assertEqual(list(self.grant("A")), [(ACCOUNT, "A")])
        path_for(self.root, ACCOUNT, "A").write_text("{")
        self.assertFalse(validations(10, self.root))

    def test_delivery_and_restart(self):
        for account in ACCOUNTS:
            enqueue(self.rules, self.grant("A"), account, "A", STREAM, "daily", 10, .1, 100)
        self.assertEqual(self.rules.execute("select count(*) from outbox").fetchone()[0], 1)
        record(self.source, STREAM, 10, 11, DEPTH)
        self.poll(20)
        self.assertFalse(self.positions())
        record(self.source, STREAM, 10002, 10003, DEPTH)
        self.poll(10004)
        self.assertEqual(self.positions()["A/" + STREAM]["qty"], "0.17")
        self.paper.execute("update delivery set seq=0")
        self.paper.commit()
        self.paper.close()
        self.paper = open_ledger(self.path)
        self.addCleanup(self.paper.close)
        self.poll(10005)
        self.assertEqual(self.paper.execute("select count(*) from events").fetchone()[0], 1)
        path_for(self.root, ACCOUNT, "A").unlink()
        self.poll(11000)
        self.assertIn("stop", self.positions()["A/" + STREAM])
        record(self.source, STREAM, 20002, 20003, DEPTH)
        self.poll(20004)
        self.assertFalse(self.positions())
        reconcile(self.paper, ACCOUNT)

    def test_expiry_and_invalid_input(self):
        report = fixture("A")
        del report["stage_reached"]
        report["expires"] = 100
        finish_validation(self.root, report)
        self.assertIn((ACCOUNT, "A"), validations(99, self.root))
        self.assertFalse(validations(100, self.root))
        self.rules.execute("insert into outbox values('invalid',1,'{')")
        enqueue(self.rules, validations(20, self.root), ACCOUNT, "A", STREAM, "late", 20, .1, 100)
        self.poll(21)
        self.poll(100)
        self.assertEqual(self.paper.execute("select seq from delivery").fetchone()[0], 2)
        self.assertEqual(self.paper.execute("select count(*) from invalid_delivery").fetchone()[0], 1)
        self.assertFalse(self.positions())

    def test_timeout(self):
        enqueue(self.rules, self.grant("A"), ACCOUNT, "A", STREAM, "late", 20, .1, 100)
        self.poll(16000)
        self.assertIn("observation gap", self.paper.execute("select decision from events").fetchone()[0])
        self.assertFalse(self.positions())

    def test_revocation_in_flight(self):
        enqueue(self.rules, self.grant("B"), ACCOUNT, "B", STREAM, "wallet", 20, .1, 100, source="s")
        self.poll(21)
        finish_validation(self.root, dict(fixture("B"), evidence={}))
        record(self.source, STREAM, 10002, 10003, DEPTH)
        self.poll(10004)
        self.assertFalse(self.positions())
        self.assertIn("validation unavailable", self.paper.execute("select decision from events").fetchone()[0])

    def test_wallet_from_observations(self):
        grants = self.grant("B")
        screens = {k: {digest("x"): 2, digest("y"): 2} for k in ACCOUNTS}
        wallets(self.rules, self.source, 2, {}, screens, grants)
        record(self.source, STREAM, 10, 11, DEPTH)
        for n, alias in enumerate("xy", 1):
            ingest(self.source, n, 18 + n, dict(signal=dict(alias=alias, coin="BTC", direction=1,
                   kind="Neu", stamp=12, seen=14, checked=15 + n, px="100")))
        wallets(self.rules, self.source, 21, {}, screens, grants)
        record(self.source, STREAM, 10002, 10003, DEPTH)
        self.poll(10004)
        self.assertIn("B/" + STREAM, self.positions())
        for i, alias in enumerate("xy", 2):
            stamp = i * 10000
            enqueue(self.rules, grants, ACCOUNT, "B", STREAM, alias, stamp - 500, 0, 100,
                    source=digest(alias))
            record(self.source, STREAM, stamp, stamp + 1, DEPTH)
            self.poll(stamp + 2)
            self.assertEqual(bool(self.positions()), alias == "x")

    def test_atomic_pair(self):
        enqueue(self.rules, self.grant("C"), ACCOUNT, "C", STREAM, "carry", 10, "-.35", 100, rates=[".01"])
        record(self.source, STREAM, 10002, 10003, DEPTH)
        self.poll(10004)
        self.assertFalse(self.positions())
        record(self.rules, STREAM + "/spot", 11000, 11001, DEPTH)
        self.poll(11002)
        self.assertEqual(len(self.positions()), 2)
        path_for(self.root, ACCOUNT, "C").unlink()
        self.poll(12000)
        for stamp, depth in [(20000, [[["100", ".01"]], DEPTH[1]]), (30000, DEPTH)]:
            record(self.source, STREAM, stamp, stamp + 1, DEPTH)
            record(self.rules, STREAM + "/spot", stamp + 2, stamp + 3, depth)
            self.poll(stamp + 4)
            self.assertEqual(len(self.positions()), 2 if stamp == 20000 else 0)
        reconcile(self.paper, ACCOUNT)

    def test_markets(self):
        stamp = DAY * 92 + 1400
        self.source.execute("insert into rules values(?,?,?)", (STREAM, stamp - 1000, json.dumps(SPEC)))
        self.source.execute("insert into payments values(?,?,?,?)", (STREAM, stamp - 1000, stamp, ".01"))
        record(self.source, STREAM, stamp - 100, stamp - 99, DEPTH)
        for day in range(1, 92):
            self.rules.execute("insert into closes values(?,?,?,?)", (STREAM, day, 100 + day, (day+1)*DAY-1))
        self.grant("A")
        grants = self.grant("C")
        with patch("quantcore.research.spot", return_value=(stamp, stamp + 1, DEPTH)):
            markets(self.rules, self.source, stamp, {STREAM: SPEC}, grants)
        self.assertEqual({json.loads(row[0])["rule"] for row in self.rules.execute("select body from outbox")},
                         {"A", "C"})
