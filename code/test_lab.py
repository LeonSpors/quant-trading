import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lab import Database, snapshot
from lab_book import Book, match
from lab_engine import MAKER, TAKER, Lab, initial
from lab_signals import BLOCK, DAY, candles, choose, request

T = DAY * 1000
SYM = "ETHUSDT"


def depth(t=T, bid=100.0, ask=100.01):
    b = Book()
    b.apply(
        {
            "type": "snapshot",
            "ts": t,
            "data": {
                "u": 10,
                "b": [[bid, 1.0], [bid - 1, 2.0]],
                "a": [[ask, 1.0], [ask + 1, 2.0]],
            },
        }
    )
    return b


def trade(px=100, volume=1.1, t=T + 500, side="Sell"):
    return {"T": t, "s": SYM, "i": "001", "S": side, "p": px, "v": volume}


def model(now=T):
    return {
        "at": now,
        "choices": [
            {"symbol": SYM, "side": 1, "stop": 0.02, "detail": "test"} for _ in range(5)
        ],
        "specs": {
            SYM: {
                "min_qty": 0.01,
                "minimum": 5.0,
                "step": 0.01,
                "interval": 2 * BLOCK,
                "fund": {},
            }
        },
    }


class DepthTests(unittest.TestCase):
    def test_reset_delta_sweep(self):
        b = depth()
        self.assertAlmostEqual(b.sweep(2), 100.51)
        self.assertIsNone(b.sweep(-4))
        b.apply(
            {
                "ts": T,
                "type": "delta",
                "data": {"u": 11, "b": [[100, 0], [99.5, 1.5]], "a": []},
            }
        )
        self.assertEqual(b.bid, 99.5)
        b.apply(
            {
                "ts": T,
                "type": "snapshot",
                "data": {"u": 1, "b": [[99, 1]], "a": [[101, 1]]},
            }
        )
        self.assertEqual(b.bid, 99)
        self.assertEqual(b.ask, 101)

    def test_duplicate_and_special(self):
        b = depth()
        self.assertTrue(b.unique(trade()))
        self.assertFalse(b.unique(trade()))
        self.assertFalse(b.unique(dict(trade(), BT=True, i="2")))
        self.assertFalse(b.unique(dict(trade(), RPI=True, i="3")))

    def test_queue(self):
        order = depth().post(SYM, 0.5, T, 1000, 0.01)
        for t in (trade(t=T + 10), trade(t=T + 1000), trade(side="Buy"), trade(px=101)):
            self.assertEqual(match(order, t), 0)
        self.assertEqual(order["ahead"], 1.0)
        self.assertEqual(match(order, trade(volume=0.8)), 0)
        self.assertAlmostEqual(match(order, trade(volume=0.3)), 0.1)
        self.assertAlmostEqual(match(order, trade(px=99, volume=0.6)), 0.4)
        self.assertEqual(order["left"], 0)

    def test_short_trade_through(self):
        order = depth().post(SYM, -0.1, T, 1000, 0.01)
        self.assertEqual(match(order, trade(px=101, side="Buy", volume=0.06)), -0.06)
        self.assertEqual(order["ahead"], 0)


class Accounts(unittest.TestCase):
    def setUp(self):
        self.lab = Lab(initial(T))
        self.books = {SYM: depth()}
        self.model = model()
        self.lab.tick(T, self.books, self.model)
        self.m, self.t = self.lab.accounts[:2]

    def test_pairs(self):
        self.assertEqual(len({a["id"] for a in self.lab.accounts}), 10)
        self.assertEqual(self.m["cash"], 100)
        self.assertGreater(self.t["qty"], 0)
        self.assertAlmostEqual(self.t["fees"], self.t["qty"] * 100.01 * TAKER)
        self.lab.prints(trade())
        self.assertAlmostEqual(self.m["fees"], 0.1 * 100 * MAKER)
        self.assertAlmostEqual(self.m["qty"], 0.1)
        self.lab.tick(T + 1000, self.books, self.model)
        self.assertEqual(self.t["entries"], 1)
        self.assertEqual(self.m["attempts"], 1)

    def test_expiry(self):
        t = T + 900000
        self.lab.tick(t, {SYM: depth(t)}, model(t))
        self.assertEqual(self.m["misses"], 1)
        self.assertIsNone(self.m["pending"])

    def test_stop_and_partial(self):
        self.lab.prints(trade())
        self.lab.tick(T + 1000, {SYM: depth(T + 1000, 97, 97.01)}, self.model)
        self.assertEqual(self.m["partial"], 1)
        self.assertEqual(self.m["qty"], 0)
        self.assertLess(self.m["cash"], 100)
        self.assertEqual(self.t["qty"], 0)

    def test_pause_and_halt(self):
        self.m["cash"] = 96
        self.lab.tick(T + 500, self.books, self.model)
        self.assertEqual(self.m["status"], "paused")
        self.assertEqual(self.t["status"], "running")
        self.lab.tick(T + 1000, self.books, self.model, True)
        self.assertTrue(
            all(
                a["halt"] and a["qty"] == 0 and not a["pending"]
                for a in self.lab.accounts
            )
        )

    def test_funding_once(self):
        t = T + BLOCK * 2
        data = model(t)
        data["specs"][SYM]["fund"] = {t: 0.001}
        self.lab.tick(t, {SYM: depth(t)}, None)
        self.assertEqual(self.t["status"], "waiting")
        for _ in range(2):
            self.lab.tick(t, {SYM: depth(t)}, data)
        self.assertAlmostEqual(self.t["funding"], self.t["qty"] * 0.001 * 100.005)

    def test_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.sqlite"
            db = Database(path)
            db.state["accounts"] = self.lab.accounts
            db.save()
            db.db.close()
            db = Database(path)
            db.db.close()
            s = snapshot(path)
            self.assertEqual(s["accounts"][1]["qty"], self.t["qty"])
            self.assertEqual(s["accounts"][0]["misses"], 1)
            self.assertIsNone(s["accounts"][0]["pending"])

    def test_walk_and_cash(self):
        stats = {
            sym: {
                "direction": 0,
                "score": 0,
                "vol": 0.01,
                "liquidity": 100,
                "z": 0,
                "prices": [1.0] * 660,
            }
            for sym in ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT")
        }
        choices = choose(stats)
        self.assertTrue(all(not item["symbol"] for item in choices))
        stats[SYM]["z"] = 3.0
        self.assertEqual(choose(stats)[4]["side"], -1)


class PublicData(unittest.TestCase):
    @patch("lab_signals.time.sleep")
    @patch("lab_signals.urlopen")
    def test_retry(self, opening, sleep):
        from io import BytesIO

        opening.side_effect = [
            BytesIO(b'{"retCode":10006}'),
            BytesIO(b'{"retCode":0,"result":{"list":[7]}}'),
        ]
        self.assertEqual(request("kline", SYM), [7])
        sleep.assert_called_once_with(1)

    @patch("lab_signals.request")
    def test_reject_bad_close(self, call):
        call.return_value = [[0, 0, 0, 0, "nan", 0, 10]]
        with self.assertRaises(ValueError):
            candles(SYM, 15, 1, 900000)
