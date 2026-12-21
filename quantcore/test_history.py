import json
import sqlite3
import unittest

from .collector import coverage, record, setup
from .history import DAY, archive, close_day, screen, snapshot, sync


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.db = archive(":memory:")
        self.src = sqlite3.connect(":memory:")
        self.src.execute("create table journal(seq integer primary key,stamp,body)")
        self.addCleanup(self.src.close)
        self.addCleanup(self.db.close)

    def send(self, known, **body):
        self.src.execute("insert into journal(stamp,body) values(?,?)",
                         (known, json.dumps(dict(p48=body))))

    def test_selection(self):
        for i in range(250):
            stamp = i * DAY // 80
            self.send(stamp if i < 249 else 5 * DAY, label="Einzelwallet", portfolio="a",
                      analysis=dict(alias="x", coin="BTC", time=stamp, net=1, gross=2,
                                    fees=0.1, spread=0.9, funding=0))
        sync(self.db, self.src)
        row, = screen(self.db, "a", DAY * 5)
        self.assertEqual((row["count"], row["robust"], row["reasons"]), (249, 247, []))
        self.assertEqual(next(screen(self.db, "a", DAY * 6))["count"], 250)

    def test_recovery(self):
        for coin in ("BTC", "ETH", "ETH"):
            self.send(4, signal=dict(coin=coin, alias="x", kind="Neu", direction=1,
                                     stamp=1, seen=2, checked=3))
        self.send(8, fill=dict(portfolio="a", label="b", alias="x", checked=3,
                               quote=6, ledger=7, size="1"))
        self.send(8, portfolio="a", at=6, trial=dict(label="b", position=dict(
            alias="x", coin="ETH", qty="1", price="10")))
        sync(self.db, self.src, 4)
        copy = archive(":memory:")
        self.addCleanup(copy.close)
        self.db.backup(copy)
        self.assertEqual(sync(copy, self.src), 1)
        self.assertEqual(sync(copy, self.src), 0)
        self.assertEqual(copy.execute("select coin from entries join signals on signal=id").fetchall(),
                         [("ETH",)])
        self.src.execute("insert into journal values(7,8,'{}')")
        with self.assertRaises(ValueError):
            sync(copy, self.src)

    def test_daily(self):
        self.assertTrue(close_day(self.db, "a", 1, 180, 3, 1, -1, 2, 0, 183))
        self.assertFalse(close_day(self.db, "a", 2, 183, 0, 0, 0, 0, 0, 183.01))

    def test_open_mark(self):
        a = dict(portfolio="a", label="b", profits=0, losses=0, position=None,
                 cash="180", equity="180", fees="0", funding="0")
        snapshot(self.db, [a], DAY - 1)
        a.update(position=True, base="180", cash="179", equity="184", fees="1",
                 stamp=2 * DAY - 100, reason="Long")
        snapshot(self.db, [a], 2 * DAY - 1)
        snapshot(self.db, [a], 2 * DAY + 1)
        self.assertEqual(self.db.execute("select change_marks,residual from equity").fetchone(),
                         ("5", "0"))

    def test_depth(self):
        setup(self.db)
        key = "Bybit/BTC"
        depth = [[["10", "1"]], [["11", "2"]]]
        self.assertTrue(record(self.db, key, 100, 101, depth))
        self.assertFalse(record(self.db, key, 100, 102, depth))
        self.assertFalse(record(self.db, key, 100, 10100, depth))
        self.assertFalse(record(self.db, key, 10100, 10101, depth[::-1]))
        self.assertEqual(coverage(self.db, 0)[key], 1 / 8640)
