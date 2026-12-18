import secrets
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch, MagicMock

from p27.accounts import balance
from p27.service import Engine
from p27.core import initial, mark, market, step
from gateway.app import create_app, password_hash
from decimal import Decimal as D

# Observed public Bybit BTCUSDC book snapshots. Never send test observations to a live ledger.
BOOK = [1797577752703, "44846.9", "0.018408", "44847", "0.017981"]
NEXT = [1797578070903, "44785.8", "0.012487", "44785.9", "0.0017"]
COMMAND = dict(
    id="Bybit-200", revision=1, budget=25, mode="Ausbruch", limit=10, paused=False
)


class PaperTests(unittest.TestCase):
    def test_next_observation_cost_and_depth(self):
        first = [1797578343303, "44826.6", "0.049161", "44826.7", "0.009997"]
        second = [1797578344303, "44826.6", "0.059641", "44826.7", "0.009997"]
        # Only the ask and its depth matter for a pending paper entry.
        history = []
        market(history, first, first[0])
        a = initial("Bybit", 200)
        a.update(pending="buy", signal=first[0])
        event = step(a, market(history, second, second[0]), second[0])
        self.assertGreater(event["stamp"], event["signal"])
        self.assertEqual(event["price"], second[3])
        self.assertLessEqual(D(event["size"]), D(second[4]))
        self.assertEqual(
            D(a["cash"]) + D(a["qty"]) * D(event["price"]) + D(event["fee"]), 200
        )
        self.assertEqual(D(event["fee"]), D(a["qty"]) * D(second[3]) * D("0.0025"))

    def test_durable(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "state"
            e = Engine(path)
            e.apply("Bybit", BOOK, BOOK[0])
            e.change(COMMAND)
            e.db.close()
            e = Engine(path)
            self.assertEqual(len(e.view()["revisions"]), 5)
            self.assertEqual(e.get("Bybit")["accounts"][1]["mode"], "Ausbruch")
            self.assertEqual(e.get("Hyperliquid")["accounts"][1]["mode"], "Trend")
            for cmd in (
                COMMAND,
                dict(COMMAND, revision=2, live=True),
                dict(COMMAND, revision=2, limit=90),
            ):
                with self.assertRaises(ValueError):
                    e.change(cmd)
            with self.assertRaises(ValueError):
                e.apply("Bybit", BOOK, BOOK[0])
            e.apply("Bybit", NEXT, NEXT[0])
            self.assertEqual(e.get("Bybit")["gaps"], 1)
            e.db.close()

    def test_bad_data(self):
        for q, now in [
            (BOOK, BOOK[0] + 20001),
            (BOOK, BOOK[0] - 1),
            ([BOOK[0], *BOOK[3:], *BOOK[1:3]], BOOK[0]),
        ]:
            with self.assertRaises(ValueError):
                market([], q, now)

    def test_no_entry_on_gap(self):
        a = initial("Bybit", 200)
        a.update(pending="buy", signal=BOOK[0])
        frame = market([[BOOK[0], BOOK[1]]], NEXT, NEXT[0])
        self.assertIsNone(step(a, frame, NEXT[0]))
        self.assertEqual(a["qty"], "0")

    def test_stop(self):
        a = initial("Bybit", 200)
        a.update(cash="180")
        mark(a, D(BOOK[1]))
        self.assertTrue(a["locked"])
        a.update(cash="200")
        mark(a, D(BOOK[1]))
        self.assertTrue(a["locked"])

    def test_permissions(self):
        with (
            patch(
                "p27.accounts.read",
                return_value={"retCode": 0, "result": {"readOnly": 0}},
            ) as get,
            patch.object(Path, "read_text", return_value="test"),
            patch.object(Path, "read_bytes", return_value=b"test"),
        ):
            with self.assertRaises(ValueError):
                balance("Bybit")
            self.assertEqual(get.call_count, 1)

    def test_private(self):
        salt = secrets.token_bytes(16)
        client = create_app(
            (salt + password_hash("test", salt)).hex(), "private.example"
        ).test_client()
        origin = "https://private.example"
        opts = dict(base_url=origin, headers={"Origin": origin})
        with patch("gateway.app.HTTPConnection") as backend:
            self.assertEqual(client.get("/api/paper", **opts).status_code, 303)
            client.post("/login", data={"password": "test"}, **opts)
            self.assertEqual(
                client.post("/api/paper", base_url=origin, json=COMMAND).status_code,
                403,
            )
            self.assertEqual(
                client.post("/api/paper", data="x", **opts).status_code, 415
            )
            backend.assert_not_called()
            backend.return_value.getresponse.return_value = MagicMock(
                status=200, read=lambda _: b'{"paper":true}'
            )
            self.assertEqual(client.get("/api/paper", **opts).status_code, 200)
