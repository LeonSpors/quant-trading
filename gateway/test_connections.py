import os
import secrets
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from cryptography.fernet import Fernet
from gateway.app import create_app, password_hash
from gateway.connections import HOSTS, Connections

ORIGIN = "https://private.example"
IP = "192.0.2.1"


class AccountTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(
            os.environ,
            ACCOUNT_DIR=tmp.name,
            ACCOUNT_MASTER=Fernet.generate_key().decode(),
            ACCOUNT_IP=IP,
        )
        env.start()
        self.addCleanup(env.stop)
        self.path = Path(tmp.name) / "accounts.enc"
        self.password = secrets.token_urlsafe(24)
        salt = secrets.token_bytes(16)
        self.client = create_app(
            (salt + password_hash(self.password, salt)).hex(), "private.example"
        ).test_client()
        self.payload = dict(
            venue="eu",
            action="connect",
            name="Private",
            key=secrets.token_hex(12),
            secret=secrets.token_hex(20),
            password=self.password,
        )
        self.info = {"retCode": 0, "result": {"readOnly": 1, "ips": [IP]}}
        self.wallet = {
            "retCode": 0,
            "result": {"list": [{"coin": [{"coin": "USDC", "walletBalance": "7.23"}]}]},
        }

    def login(self):
        self.client.post(
            "/login",
            base_url=ORIGIN,
            headers={"Origin": ORIGIN},
            data={"password": self.password},
        )

    def post(self, origin=ORIGIN, **data):
        response = self.client.post(
            "/api/connections",
            base_url=ORIGIN,
            headers={"Origin": origin},
            json=self.payload | data,
        )
        for field in ("key", "secret", "password"):
            self.assertNotIn(self.payload[field].encode(), response.data)
        self.assertIn("no-store", response.headers["Cache-Control"])
        return response

    @patch("gateway.connections.read")
    def test_subaccount_and_agent(self, read):
        self.login()
        main, sub, agent, other = ["0x" + secrets.token_hex(20) for _ in range(4)]
        user = {"role": "user"}
        child = {"role": "subAccount", "data": {"master": main}}
        approved = {"role": "agent", "data": {"user": main}}
        balance = {"balances": []}
        read.side_effect = [
            approved,
            user,
            balance,
            [{"name": "Paper", "master": main, "subAccountUser": sub}],
            {"role": "subAccount", "data": {"master": other}},
            child,
            balance,
            child,
            {"role": "agent", "data": {"user": other}},
            balance,
            child,
            approved,
            balance,
            child,
            approved,
            balance,
            child,
            balance,
        ]
        self.assertEqual(self.post(venue="hl", address=agent).json["error"], "identity")
        self.assertEqual(self.post(venue="hl", address=main).status_code, 200)

        def send(action, **data):
            return self.post(venue="hlsub", action=action, **data)

        self.assertEqual(
            send("children", password=None).json["children"][0]["address"], sub
        )
        self.assertEqual(send("test", address=sub).json["error"], "subaccount")
        self.assertEqual(send("connect", address=sub).status_code, 200)
        self.assertEqual(send("agent", agent=agent).json["error"], "agent")
        self.assertTrue(send("agentTest", agent=agent, password=None).json["verified"])
        self.assertNotIn("agent", Connections().load()["hlsub"])
        self.assertEqual(send("agent", agent=agent, password=None).status_code, 403)
        r = send("agent", agent=agent)
        self.assertEqual(r.json["cards"]["hlsub"]["agentStatus"], "verified")
        self.assertNotIn(agent.encode(), r.data)
        self.assertEqual(send("agent", agent="").status_code, 200)
        self.assertNotIn("agent", Connections().load()["hlsub"])
        self.assertTrue(
            all(
                call.args[0] == "https://api.hyperliquid.xyz/info"
                for call in read.call_args_list
            )
        )

    @patch("gateway.connections.read")
    def test_auth(self, read):
        self.assertEqual(self.post().status_code, 303)
        self.login()
        self.assertEqual(self.post(origin="https://other.example").status_code, 403)
        self.assertEqual(self.post(password="wrong").status_code, 403)
        self.assertEqual(self.post(venue="https://other.example").status_code, 422)
        self.assertEqual(self.post(venue="hl", address="invalid").status_code, 422)
        read.assert_not_called()

    @patch("gateway.connections.read")
    def test_password_only_for_changes(self, read):
        self.login()
        self.payload.pop("password")
        self.info["result"].update(
            readOnly=0, permissions={"Spot": ["SpotTrade"], "Wallet": []}
        )
        read.side_effect = [self.info, self.wallet]

        def send(action):
            return self.client.post(
                "/api/connections",
                base_url=ORIGIN,
                headers={"Origin": ORIGIN},
                json=self.payload | {"action": action},
            )

        self.assertEqual(send("test").json["access"], "trade")
        for action in ("connect", "plan", "remove"):
            self.assertEqual(send(action).status_code, 403)
        self.assertFalse(self.path.exists())
        self.assertEqual(read.call_count, 2)

    @patch("gateway.connections.read")
    def test_trade_scope(self, read):
        self.login()
        for group, scope in [
            ("Wallet", "Withdraw"),
            ("Wallet", "AccountTransfer"),
            ("Other", "Order"),
        ]:
            self.info["result"].update(
                readOnly=0, permissions={"Spot": ["SpotTrade"], group: [scope]}
            )
            read.return_value = self.info
            self.assertEqual(self.post().json["error"], "permissions")
        self.info["result"]["permissions"] = {"ContractTrade": ["Order", "Position"]}
        read.side_effect = [self.info, self.wallet]
        self.assertEqual(self.post().json["cards"]["eu"]["access"], "trade")
        self.assertEqual(read.call_count, 5)

    @patch("gateway.connections.read")
    def test_refuse_and_redact(self, read):
        self.login()
        for flags, reason in [
            ({"readOnly": 0}, "permissions"),
            ({"readOnly": True}, "permissions"),
            ({"ips": ["*"]}, "ip"),
            ({"ips": [IP, "*"]}, "ip"),
        ]:
            read.return_value = {"retCode": 0, "result": self.info["result"] | flags}
            self.assertEqual(self.post().json["error"], reason)
        self.assertEqual(read.call_count, 4)
        read.side_effect = ValueError(self.payload["secret"])
        self.assertEqual(self.post().json["error"], "source")
        self.assertFalse(self.path.exists())

    @patch("gateway.connections.read")
    def test_regions_storage_and_disconnect(self, read):
        self.login()
        read.side_effect = [self.info, self.wallet] * 3 + [
            {"role": "user"},
            {"balances": []},
        ]
        self.assertEqual(self.post(action="test").json["usdc"], "7.23")
        self.assertFalse(self.path.exists())
        for venue, host in HOSTS.items():
            r = self.post(venue=venue)
            self.assertEqual(r.json["cards"][venue]["usdc"], "7.23")
            self.assertEqual(
                read.call_args.args[0],
                host + "/v5/account/wallet-balance?accountType=UNIFIED&coin=USDC",
            )
        address = "0x" + secrets.token_hex(20)
        r = self.post(venue="hl", address=address)
        self.assertEqual(len(r.json["cards"]), 3)
        self.assertNotIn(address.encode(), r.data)
        self.assertEqual(
            read.call_args.args[1], dict(type="spotClearinghouseState", user=address)
        )
        for value in (address, self.payload["secret"], self.payload["key"], "Private"):
            self.assertNotIn(value.encode(), self.path.read_bytes())
        self.assertEqual(self.post().status_code, 422)
        self.assertEqual(self.post(action="remove").status_code, 200)
        links = Connections().load()
        self.assertEqual(set(links), {"hl", "global"})
        self.assertEqual(set(links["hl"]), {"name", "address"})
        self.path.write_bytes(b"invalid")
        self.assertEqual(self.post(action="remove").status_code, 503)
        self.assertEqual(self.path.read_bytes(), b"invalid")
