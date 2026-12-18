import unittest
from unittest.mock import patch
from gateway.connections import Refused
from gateway.plans import configure, advance, signals
from p28.books import mark, RULES

BASE = dict(
    venue="eu",
    action="plan",
    capital=200,
    budget=25,
    limit=10,
    revision="",
    mode="Wallet",
    paused=False,
)


class Plans(unittest.TestCase):
    def test_bounds_and_isolation(self):
        for k, v in [
            ("limit", 20),
            ("limit", True),
            ("budget", 101),
            ("budget", 1),
            ("mode", "bad"),
            ("live", True),
            ("capital", 1),
            ("revision", "old"),
        ]:
            with self.assertRaises(Refused):
                configure("eu", None, BASE | {k: v})
        for mode in RULES:
            a = configure("eu", None, BASE | dict(mode=mode))
            b = configure("hl", None, BASE | dict(mode=mode, capital=120))
            self.assertEqual(a["venue"], "Bybit")
            self.assertEqual(b["venue"], "Hyperliquid")
            self.assertNotEqual(a["revision"], b["revision"])
            a["cash"] = "180"
            mark(a, 1)
            self.assertTrue(a["locked"])
            self.assertFalse(b["locked"])

    def test_open_position_and_lock(self):
        a = configure("eu", None, BASE)
        cmd = BASE | dict(revision=a["revision"])
        a["position"] = {"coin": "BTC"}
        with self.assertRaises(Refused):
            configure("eu", a, cmd | dict(budget=50))
        self.assertTrue(configure("eu", a, cmd | dict(paused=True))["paused"])
        with self.assertRaises(Refused):
            configure("eu", a, cmd)
        a.update(position=None, locked=True)
        self.assertTrue(
            configure("eu", a, cmd | dict(revision=a["revision"]))["locked"]
        )

    @patch("gateway.plans.HTTPConnection")
    def test_no_stale_signals(self, client):
        res = client.return_value.getresponse.return_value
        res.status = 200
        res.read.return_value = b'{"paper":true,"partial":true}'
        self.assertIsNone(signals())
        client.return_value.request.assert_called_once_with("GET", "/paper")

    @patch("gateway.plans.feeds.quote", return_value=[0])
    def test_stale_price(self, quote):
        a = configure("eu", None, BASE)
        advance(a, {}, [])
        self.assertEqual(a["events"], [])
        self.assertEqual(a["stamp"], 0)
