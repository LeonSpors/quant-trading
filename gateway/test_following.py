import unittest
from unittest.mock import patch
from decimal import Decimal as D
from . import following as f
from . import testnet_probe as probe
from .portfolio import ledger, prepare, stop, Engine


class Following(unittest.TestCase):
    def test_chain(self):
        rows = [
            dict(coin="BTC", tid=i, time=i, startPosition=i - 1, side="B", sz=1)
            for i in [1, 2]
        ]
        self.assertEqual(f.verify(D(0), D(2), rows, "BTC", 0, 3)["kind"], "Neu")
        self.assertEqual(f.verify(D(1), D(2), rows, "BTC", 1, 3)["kind"], "Mehr")
        self.assertIsNone(f.verify(D(0), D(2), rows[:1], "BTC", 0, 3))
        self.assertIsNone(f.verify(D(0), D(2), rows + rows, "BTC", 0, 3))

    def test_snapshot_is_not_signal(self):
        a = dict(lab=[], region="hl", capital=180)
        f.setup(a, ledger, 0)
        new, add, _ = a["lab"]
        source = dict(stamp=100, amounts={"BTC": "2"}, leverage=2)
        flow = dict(sources={"L01": source}, events=[])
        self.assertFalse(f.follow(add, flow, 100, stop))
        flow["events"] = [
            dict(
                kind="Mehr",
                alias="L01",
                coin="BTC",
                direction=1,
                first=80,
                stamp=90,
                observed=100,
            )
        ]
        self.assertFalse(f.follow(new, flow, 110, stop))
        prepare(add, f.follow(add, flow, 110, stop), 110)
        self.assertEqual(add["budget"], 8)
        self.assertTrue(add["pending"])
        source["amounts"]["BTC"] = "1"
        f.follow(add, flow, 120, stop)
        self.assertIsNone(add["pending"])
        self.assertFalse(f.follow(add, flow, 120, stop))

    def test_redaction_and_upgrade(self):
        engine = Engine(":memory:")
        engine.publish(
            dict(
                flow=dict(
                    sources={"A": dict(stamp=1, amounts={"ETH": "10"}, leverage=1)},
                    events=[],
                )
            )
        )
        specs = {
            v + "/" + c: dict(bps=4)
            for v in ("Bybit", "Hyperliquid")
            for c in f.MARKETS
        }
        with (
            patch("gateway.portfolio.signals", return_value=[]),
            patch("gateway.portfolio.fetch_frames", return_value=({}, {})),
        ):
            engine.tick(None, specs)
            engine.tick(None, specs)
        view = engine.view()
        self.assertNotIn("sources", view["flow"])
        self.assertEqual(len(view["items"][0]["lab"]), 9)
        engine.db.close()

    def test_reconciliation(self):
        row = dict(
            orderId="x",
            symbol="BTCUSDT",
            side="Buy",
            orderStatus="PartiallyFilledCanceled",
            qty="2",
            cumExecQty="1",
        )
        item = dict(orderId="x", symbol="BTCUSDT", side="Buy", execId="a", execQty="1")
        result = probe.reconcile(row, [item, item])
        self.assertTrue(result["partial"])
        self.assertEqual(result["duplicates"], 1)
        with self.assertRaises(ValueError):
            probe.reconcile(row, [])
        with self.assertRaises(ValueError):
            probe.reconcile(row, [item, dict(item, execQty="2")])

    def test_url_lock(self):
        with self.assertRaises(ValueError):
            probe.client("", "")("https://api.bybit.com", {})
        self.assertEqual(probe.BASE, "https://api-testnet.bybit.com/v5/")
