import json
from decimal import Decimal as D
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from p27.core import market
from .books import books, offer, step, scale
from .service import Observer, ingest, ready
from .feeds import DAY, MIN, HOUR

# Public BTCPERP order book observations, 2026-12-18.
Q = [1797579069866, "44732.50", "0.008", "44732.60", "0.041"]
NEXT = [1797579072265, "44729.00", "0.008", "44729.10", "0.024"]
SPEC = dict(bps=5.5, interval=8 * HOUR, minimum="5", step="0.001", size="0.001")


class TestWallet(unittest.TestCase):
    def test_short_funding_is_credited_once(self):
        a = books()[0]
        a["position"] = dict(
            coin="BTC",
            qty="-0.001",
            price=Q[1],
            due=1797552000000,
            start=Q[0],
            stop="50000",
            alias="rank",
        )
        h = []
        rates = {1797552000000: "0.0001"}
        step(a, "BTC", market(h, Q, Q[0]), Q[0], SPEC, rates)
        first = a["funding"]
        self.assertLess(D(first), 0)
        step(a, "BTC", market(h, NEXT, NEXT[0]), NEXT[0], SPEC, rates)
        self.assertEqual(first, a["funding"])

    def test_wallet_limit_can_fall_below_venue_minimum(self):
        a = next(
            x
            for x in books()
            if x["mode"] == "Wallet-Limit"
            and x["venue"] == "Bybit"
            and x["capital"] == 120
        )
        a["last"]["rank"] = Q[0] - DAY
        offer(a, dict(direction=1, alias="rank", coin="BTC", eligible=True), Q[0])
        self.assertIsNone(step(a, "BTC", market([], NEXT, NEXT[0]), NEXT[0], SPEC, {}))
        self.assertEqual(a["missed"], 1)
        self.assertIsNone(a["position"])

    def test_matrix(self):
        runs = books()
        self.assertEqual(len(set(a["id"] for a in runs)), 36)
        for a in runs:
            offer(a, dict(direction=-1, alias="rank", coin="BTC", eligible=False), Q[0])
            self.assertEqual(bool(a["pending"]), a["mode"] == "Pool 24")

    def test_later_book(self):
        for direction in (-1, 1):
            a = books()[0]
            offer(
                a,
                dict(direction=direction, alias="rank", coin="BTC", eligible=True),
                Q[0],
            )
            h = []
            self.assertIsNone(step(a, "BTC", market(h, Q, Q[0]), Q[0], SPEC, {}))
            event = step(a, "BTC", market(h, NEXT, NEXT[0]), NEXT[0], SPEC, {})
            self.assertEqual(event["price"], NEXT[3 if direction == 1 else 1])
            self.assertEqual(D(event["qty"]), direction * D(".001"))
            self.assertGreater(D(a["fees"]), 0)
            self.assertLess(D(a["equity"]), D(a["capital"]))

    def test_combination(self):
        a = next(x for x in books() if x["mode"] == "Kombiniert")
        a.update(last={"x": Q[0]}, dd="0.15")
        self.assertEqual(scale(a, "x", Q[0] + DAY), D(".125"))
        self.assertEqual(scale(a, "x", Q[0] + 30 * DAY), D(".25"))
        self.assertEqual(scale(a, "y", Q[0] + DAY), D(".25"))

    def test_cancel_before_confirmation(self):
        s = dict(
            waiting={},
            signals=0,
            books=books(),
            recent=[],
            confirmed=0,
            cursor=8 * MIN,
            expired=0,
            partial=False,
            until=DAY,
        )
        ingest(
            s,
            [
                (MIN, 1, "u", "BTC", 1, True, True),
                (2 * MIN, 2, "u", "BTC", -1, True, False),
            ],
        )
        self.assertFalse(s["waiting"])
        ingest(s, [(2 * MIN, 3, "u", "BTC", -1, True, True)])
        with patch("p28.service.clock", return_value=8 * MIN):
            ready(s, 8 * MIN - 1, lambda _: self.fail())
            ready(s, 8 * MIN, lambda _: True)
        self.assertEqual(s["confirmed"], 1)
        self.assertEqual(sum(bool(x["pending"]) for x in s["books"]), 24)

    def test_restart_no_addresses(self):
        people = [
            dict(alias=str(i), eligible=i < 2, address="private") for i in range(24)
        ]
        watch = dict(cutoff=1797292800000, people=people)
        with TemporaryDirectory() as t:
            path = Path(t) / "ledger"
            engine = Observer(path, watch)
            engine.s["signals"] = 3
            engine.save([])
            engine.db.close()
            restored = Observer(path, watch)
            self.assertEqual(restored.view()["signals"], 3)
            self.assertNotIn("private", json.dumps(restored.view()))
            self.assertRaises(ValueError, restored.change, {})
            restored.db.close()

    def test_no_truncated_source(self):
        from .feeds import changes

        with patch("p28.feeds.read", return_value=[{}] * 2000):
            self.assertRaises(ValueError, changes, {"address": "test"}, 0, MIN)
