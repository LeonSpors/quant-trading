import secrets
from unittest.mock import patch
import unittest
from . import test_connections as base
from . import sandbox


class WebTestnet(unittest.TestCase):
    def setUp(self):
        base.AccountTests.setUp(self)
        self.link = dict(key=secrets.token_hex(16), secret=secrets.token_hex(24))
        self.info = dict(
            readOnly=0, ips=[base.IP], permissions=dict(Spot=["SpotTrade"])
        )
        self.calls = []
        self.factory = patch.object(sandbox.probe, "client", return_value=self.api)
        self.factory.start()
        self.addCleanup(self.factory.stop)
        self.revision = "initial"

    def api(self, path, params, post=False):
        self.calls.append(path)
        if path == "user/query-api":
            return self.info
        if path == "account/wallet-balance":
            return dict(list=[dict(coin=[dict(coin="USDT", walletBalance="25")])])
        if path == "order/create":
            raise TimeoutError()
        raise AssertionError(path)

    def send(self, op, **kwargs):
        response = self.client.post(
            "/api/testnet",
            base_url=base.ORIGIN,
            headers={"Origin": base.ORIGIN},
            json={"action": op, "revision": self.revision, **kwargs},
        )
        for v in self.link.values():
            self.assertNotIn(v.encode(), response.data)
        if response.status_code == 200:
            self.revision = response.json.get("revision", self.revision)
        return response

    def test_isolation(self):
        self.assertEqual(self.send("test", **self.link).status_code, 303)
        base.AccountTests.login(self)
        self.assertTrue(self.send("test", **self.link).json["tested"])
        self.assertEqual(self.send("connect", **self.link).status_code, 403)
        self.assertTrue(
            self.send("connect", password=self.password, **self.link).json["connected"]
        )
        self.assertFalse(self.path.exists())
        encrypted = self.path.with_name("testnet.sqlite").read_bytes()
        for v in self.link.values():
            self.assertNotIn(v.encode(), encrypted)
        self.assertEqual(self.send("ioc").status_code, 403)
        self.assertEqual(
            self.send("ioc", password=self.password, url="other").status_code, 422
        )
        self.assertFalse(self.send("remove", password=self.password).json["connected"])

    def test_rights(self):
        base.AccountTests.login(self)
        self.info["permissions"]["Wallet"] = ["Withdraw"]
        self.assertEqual(self.send("test", **self.link).json["error"], "permissions")
        self.info.update(permissions=dict(Spot=["SpotTrade"]), ips=["*"])
        self.assertEqual(self.send("test", **self.link).json["error"], "ip")

    def test_retry(self):
        base.AccountTests.login(self)
        self.send("connect", password=self.password, **self.link)
        revision = self.revision
        with (
            patch.object(
                sandbox.probe,
                "order",
                return_value=dict(timeInForce="PostOnly", price="0", qty="0"),
            ),
            patch.object(sandbox.probe, "settle", side_effect=TimeoutError()),
        ):
            pending = self.send("cancel", password=self.password).json["pending"]
        self.assertTrue(pending["link"].startswith("p44-"))
        self.assertEqual(
            self.send("cancel", password=self.password, revision=revision).json[
                "error"
            ],
            "stale",
        )
        self.assertEqual(
            self.send("ioc", password=self.password).json["error"], "pending"
        )
        self.assertEqual(
            self.send("remove", password=self.password).json["error"], "pending"
        )
        with patch.object(
            sandbox.probe,
            "settle",
            return_value=dict(status="Cancelled", executions=0, qty="0"),
        ) as settle:
            result = self.send("resume", password=self.password).json
            self.assertEqual(result["history"][0]["link"], pending["link"])
            self.assertEqual(settle.call_args.args[1], pending["link"])
        self.assertEqual(self.calls.count("order/create"), 1)
