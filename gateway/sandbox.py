"""Private testnet state. No paper or production account lookup."""

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from decimal import Decimal
from threading import Lock

if __package__:
    from . import testnet_probe as probe
    from .connections import Refused
else:
    import testnet_probe as probe
    from connections import Refused


def check(ok, reason="input"):
    if not ok:
        raise Refused(reason)


def inspect(get, ip):
    info = get("user/query-api", {})
    rights = info["permissions"]
    check(
        info["readOnly"] == 0
        and rights.get("Spot") == ["SpotTrade"]
        and all(not values for group, values in rights.items() if group != "Spot"),
        "permissions",
    )
    check(ip and info.get("ips") == [ip], "ip")
    data = get("account/wallet-balance", dict(accountType="UNIFIED", coin="USDT"))
    amount = next(
        (
            Decimal(c["walletBalance"])
            for r in data["list"]
            for c in r["coin"]
            if c["coin"] == "USDT"
        ),
        Decimal(0),
    )
    check(amount.is_finite(), "balance")
    return dict(balance=str(amount), checked=int(time.time() * 1000))


class Sandbox:
    def __init__(self, accounts):
        self.path = accounts.path.with_name("testnet.sqlite")
        self.ip = accounts.ip
        self.lock = Lock()
        if accounts.cipher:
            from cryptography.fernet import Fernet

            key = hmac.new(
                os.environ["ACCOUNT_MASTER"].encode(),
                b"bybit-testnet-v1",
                hashlib.sha256,
            ).digest()
            self.box = Fernet(base64.urlsafe_b64encode(key))

    def public(self, s):
        return dict(
            testnet=True,
            ip=self.ip,
            connected="key" in s,
            **{
                k: s[k]
                for k in ("revision", "balance", "checked", "pending", "history")
                if k in s
            },
        )

    def save(self, db, s):
        s["revision"] = secrets.token_hex(16)
        token = self.box.encrypt(json.dumps(s).encode())
        db.execute("insert or replace into sandbox values(1,?)", (token,))
        db.commit()

    def handle(self, data=None):
        if not self.lock.acquire(False):
            raise Refused("busy")
        try:
            with closing(sqlite3.connect(self.path, timeout=2)) as db:
                db.execute(
                    "create table if not exists sandbox(id integer primary key, body blob)"
                )
                db.execute("begin immediate")
                row = db.execute("select body from sandbox where id=1").fetchone()
                s = (
                    json.loads(self.box.decrypt(row[0]))
                    if row
                    else dict(revision="initial")
                )
                if data is None:
                    return self.public(s)
                action = data.get("action")
                check(
                    action
                    in (
                        "test",
                        "connect",
                        "refresh",
                        "remove",
                        "ioc",
                        "cancel",
                        "resume",
                    )
                )
                linking = action in ("test", "connect")
                check(
                    set(data)
                    == (
                        {"action", "revision", "key", "secret"}
                        if linking
                        else {"action", "revision"}
                    )
                )
                check(data["revision"] == s["revision"], "stale")
                check(bool(s.get("pending")) == (action == "resume"), "pending")
                check(("key" in s) != linking, "state")
                if action == "remove":
                    s = {}
                    self.save(db, s)
                    return self.public(s)
                if linking:
                    for k in ("key", "secret"):
                        check(
                            isinstance(data[k], str)
                            and re.fullmatch("[a-zA-Z0-9_-]{12,128}", data[k])
                        )
                        s[k] = data[k]
                get = probe.client(s["key"], s["secret"])
                if action != "resume":
                    try:
                        s.update(inspect(get, self.ip))
                    except Refused:
                        raise
                    except Exception:
                        raise Refused("credentials") from None
                if action == "test":
                    return dict(tested=True, balance=s["balance"])
                if action in ("connect", "refresh"):
                    self.save(db, s)
                    return self.public(s)
                if action != "resume":
                    check(Decimal(s["balance"]) >= 10, "balance")
                    link = "p44-" + secrets.token_hex(14)
                    try:
                        payload = probe.order(get, link, action == "ioc")
                    except Exception:
                        raise Refused("market") from None
                    s["pending"] = dict(
                        link=link,
                        mode=payload["timeInForce"],
                        time=int(time.time() * 1000),
                        price=payload["price"],
                        size=payload["qty"],
                    )
                    # Commit before the first network write. A timeout never resubmits.
                    self.save(db, s)
                    try:
                        get("order/create", payload, True)
                    except Exception:
                        pass
                try:
                    result = probe.settle(get, s["pending"]["link"])
                except Exception:
                    return self.public(s)
                s["history"] = [s.pop("pending") | result] + s.get("history", [])[:19]
                self.save(db, s)
                return self.public(s)
        finally:
            self.lock.release()
