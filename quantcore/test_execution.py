import json
import unittest
from decimal import Decimal as D

from .collector import record, setup
from .execution import apply, backtest, balance, plan, quote, reconcile
from .history import archive
from .paper import approved, open_ledger, protect, settle

ACCOUNT = "Bybit/180"
STREAM = "Bybit/BTC"
SPEC = dict(step="0.01", size="0.02", minimum="5", bps=5)
LEVELS = [[["99", "2"]], [["101", "0.1"], ["102", "2"]]]


def order(stamp=10, target=".201", levels=LEVELS):
    return dict(account=ACCOUNT, rule="A", stream=STREAM, id=str(stamp), confirmed=stamp,
                ledger=stamp + 3, target=target, reference="100",
                book=dict(stream=STREAM, time=stamp + 1, received=stamp + 2, rules=SPEC, levels=levels))


class ExecutionTests(unittest.TestCase):
    def setUp(self):
        self.db = open_ledger(":memory:")
        self.h = archive(":memory:")
        setup(self.h)
        self.h.execute("insert into rules values(?,?,?)", (STREAM, 1, json.dumps(SPEC)))
        self.addCleanup(self.db.close)
        self.addCleanup(self.h.close)

    def test_book(self):
        for t in (10, 10010, 20010):
            record(self.h, STREAM, t, t + 1, LEVELS)
        self.assertIsNone(quote(self.h, STREAM, 10, 10010))
        self.assertEqual(quote(self.h, STREAM, 10, 20020)["time"], 10010)
        self.assertFalse(approved({}))
        for reason, qty in (("depth", 3), ("minimum quantity", ".01"), ("minimum notional", ".03")):
            with self.assertRaisesRegex(ValueError, reason):
                plan(order()["book"], D(qty))

    def test_restart(self):
        entry = order()
        fill = apply(self.db, entry)
        self.assertEqual(D(fill["price"]), D("101.5"))
        copy = open_ledger(":memory:")
        self.addCleanup(copy.close)
        self.db.backup(copy)
        self.assertEqual(apply(copy, entry), fill)
        exit_event = dict(order(20, "0"), paused=True)
        apply(copy, exit_event)
        state = balance(copy, ACCOUNT)
        self.assertEqual(backtest([entry, entry, exit_event], ACCOUNT), state)
        self.assertEqual(D(state["gross"]), D("-.50"))
        self.assertEqual(D(state["cash"]), D("179.47995"))
        reconcile(copy, ACCOUNT, 0)
        self.assertTrue(json.loads(copy.execute("select result from reports").fetchone()[0])["reconciled"])
        copy.execute("update balances set state='{}'")
        with self.assertRaises(ValueError):
            reconcile(copy, ACCOUNT)

    def test_stale_and_wrong(self):
        for t, change in [(10, dict(confirmed=11)), (20, dict(stream="Hyperliquid/BTC")),
                          (30, dict(ledger=6000)), (6001, dict(paused=True))]:
            self.assertNotEqual(apply(self.db, dict(order(t), **change))["reason"], "filled")

    def test_protection(self):
        apply(self.db, order())
        depth = [[["70", "2"]], [["71", "2"]]]
        record(self.h, STREAM, 10001, 10002, depth)
        protect(self.db, self.h, ACCOUNT, 10003)
        self.assertTrue(balance(self.db, ACCOUNT)["halted"])
        protect(self.db, self.h, ACCOUNT, 17000)
        self.assertTrue(balance(self.db, ACCOUNT)["positions"])
        record(self.h, STREAM, 20001, 20002, depth)
        protect(self.db, self.h, ACCOUNT, 20003)
        self.assertFalse(balance(self.db, ACCOUNT)["positions"])

    def test_late_funding(self):
        apply(self.db, order())
        record(self.h, STREAM, 10001, 10002, LEVELS)
        apply(self.db, order(12000, "0"))
        self.h.execute("insert into payments values(?,?,?,?)", (STREAM, 11000, 14000, ".001"))
        for _ in range(2):
            settle(self.db, self.h, ACCOUNT, 14000)
        self.assertEqual(D(balance(self.db, ACCOUNT)["funding"]), D("-.02"))

    def test_limits(self):
        self.assertEqual(apply(self.db, order(10, "1"))["reason"], "exposure")
        for t, rule in enumerate("ABC", 20):
            self.assertEqual(apply(self.db, dict(order(t), rule=rule))["reason"], "filled")
        self.assertEqual(apply(self.db, dict(order(40), rule="D"))["reason"], "capacity")
