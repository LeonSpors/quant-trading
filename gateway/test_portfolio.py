import base64
import os
import secrets
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from cryptography.fernet import Fernet
from gateway.app import create_app, password_hash
from gateway.connections import Connections, Refused
from gateway.portfolio import Engine, risk, update, portfolio, DEFAULT, DAY


class PaperPortfolios(unittest.TestCase):
    def test_watch_spacing_and_backoff(self):
        from . import research
        from urllib.error import HTTPError

        with (
            patch.dict(os.environ, PUBLIC_WATCH="unused"),
            patch.object(
                Path,
                "read_text",
                return_value='{"people":[{"alias":"a"},{"alias":"b"}]}',
            ),
            patch.object(research.time, "sleep") as pause,
            patch.object(research, "wallet") as wallet,
        ):
            wallet.return_value = ({"alias": "a", "score": None}, {})
            research.board()
            pause.assert_called_once_with(75)
            wallet.reset_mock()
            wallet.side_effect = HTTPError("https://example.invalid", 429, "", {}, None)
            with self.assertRaises(HTTPError):
                research.board()
            self.assertEqual(wallet.call_count, 1)

    def test_shared_books_do_not_request_duplicate_quotes(self):
        from .portfolio import fresh_state, fetch_frames
        from unittest.mock import Mock

        pool = Mock()
        shared = {"Bybit/BTC": None, "Hyperliquid/BTC": None}
        with patch("gateway.portfolio.fetch_spot", return_value={}):
            fetch_frames(fresh_state(), shared, pool, 0, shared)
        pool.submit.assert_not_called()

    def test_isolation(self):
        engine = Engine(":memory:")
        data = engine.view()
        self.assertEqual(len(data["items"]), 4)
        self.assertEqual({a["capital"] for a in data["items"]}, {180, 500})
        for item in data["items"]:
            self.assertEqual(len(item["bench"]), 11)
            self.assertEqual(sum(a["capital"] for a in item["legs"]), item["capital"])
            self.assertIsNone(item["monthly"])
        engine.change(dict(id="global-180", halt=True, revision=1))
        self.assertEqual(sum(a["halt"] for a in engine.view()["items"]), 1)
        with self.assertRaises(ValueError):
            engine.change(dict(id="global-180", halt=False, revision=1))

    def test_budget(self):
        p = portfolio("hl", 180)
        cmd = dict(
            modes=["Spot Trend", "Ausbruch", "Wallet"],
            alloc=[5, 95, 0],
            controls=DEFAULT.copy(),
            revision=1,
        )
        for key, bad in [
            ("alloc", [80, 50, 5]),
            ("alloc", [20, -5, 85]),
            ("controls", DEFAULT | dict(count=4)),
            ("controls", DEFAULT | dict(risk=True)),
            ("modes", ["Wallet"] * 3),
        ]:
            with self.assertRaises(ValueError):
                update(p, cmd | {key: bad})
        update(p, cmd)
        self.assertEqual([x["capital"] for x in p["legs"]], [9, 171, 0])
        p["legs"][0]["qty"] = "1"
        with self.assertRaises(ValueError):
            update(p, cmd | dict(revision=2))

    def test_limits(self):
        p = portfolio("hl", 500)
        risk(p, 7 * DAY)
        p["legs"][0]["equity"] = "185"
        risk(p, 7 * DAY + 10)
        self.assertEqual(p["reason"], "Tageslimit")
        self.assertTrue(p["halt"])
        p.update(halt=False, reason="")
        risk(p, 8 * DAY)
        self.assertFalse(p["halt"])
        p["legs"][0]["equity"] = "170"
        risk(p, 8 * DAY + 1)
        self.assertEqual(p["reason"], "Wochenlimit")
        p["legs"][0]["equity"] = "139"
        risk(p, 8 * DAY + 2)
        self.assertEqual(p["reason"], "Drawdown")

    def test_restart(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "sandbox.sqlite"
            e = Engine(path)
            e.change(dict(id="all", halt=True, revision=1))
            e.db.close()
            second = Engine(path)
            self.assertTrue(second.view()["halt"])
            self.assertEqual(second.view()["revision"], 2)
            second.db.close()

    @patch("gateway.connections.observe", return_value=dict(agentStatus="verified"))
    def test_sealed(self, _):
        with (
            TemporaryDirectory() as folder,
            patch.dict(
                os.environ,
                ACCOUNT_DIR=folder,
                ACCOUNT_MASTER=Fernet.generate_key().decode(),
                AGENT_PUBLIC="enabled",
            ),
        ):
            store = Connections()
            body = dict(
                venue="hl",
                action="connect",
                name="A",
                agent="0x" + secrets.token_hex(20),
                address="0x" + secrets.token_hex(20),
                box=base64.b64encode(secrets.token_bytes(384)).decode(),
            )
            with self.assertRaises(Refused):
                store.change(body | dict(box="invalid"))
            result = store.change(body)
            self.assertTrue(result["cards"]["hl"]["sealedAgent"])
            self.assertNotIn(body["box"], str(result))
            self.assertEqual(store.load()["hl"]["box"], body["box"])
            store.change(dict(venue="hl", action="agent", agent=""))
            self.assertNotIn("box", store.load()["hl"])

    @patch("gateway.app.Thread.start")
    def test_auth(self, _):
        with (
            TemporaryDirectory() as folder,
            patch.dict(
                os.environ,
                PORTFOLIO_DIR=folder,
                ACCOUNT_MASTER=Fernet.generate_key().decode(),
            ),
        ):
            salt = secrets.token_bytes(16)
            password = secrets.token_hex(20)
            c = create_app(
                (salt + password_hash(password, salt)).hex(), "private.example"
            ).test_client()
            origin = "https://private.example"
            kw = dict(base_url=origin, headers={"Origin": origin})
            self.assertEqual(c.get("/api/tracking", **kw).status_code, 303)
            c.post("/login", data=dict(password=password), **kw)
            data = dict(id="all", revision=1, halt=True, action="test")
            self.assertEqual(c.post("/api/tracking", json=data, **kw).status_code, 403)
            self.assertTrue(
                c.post("/api/tracking", json=data | dict(password=password), **kw).json[
                    "halt"
                ]
            )
            for view in c.application.view_functions.values():
                for cell in view.__closure__ or ():
                    if isinstance(cell.cell_contents, Engine):
                        cell.cell_contents.db.close()
