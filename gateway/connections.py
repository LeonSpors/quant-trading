"""Private USDC observations. Single gateway process, no execution interface."""

import hashlib
import hmac
import json
import os
import re
import tempfile
import time
from decimal import Decimal
from pathlib import Path
from threading import Lock, Thread
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

HOSTS = {"eu": "https://api.bybit.eu", "global": "https://api.bybit.com"}


class Refused(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def read(url, body=None, headers=None):
    req = Request(url, json.dumps(body).encode() if body else None, headers or {})
    req.add_header("Content-Type", "application/json")
    with build_opener(ProxyHandler({}), NoRedirect()).open(req, timeout=4) as res:
        return json.loads(res.read(512000))


def access(info):
    flag = info.get("readOnly")
    if type(flag) is int and flag == 1:
        return "read"
    rights = info.get("permissions")
    allowed = {
        "Spot": {"SpotTrade"},
        "ContractTrade": {"Order", "Position"},
        "Derivatives": {"DerivativesTrade"},
    }
    if type(flag) is not int or flag != 0 or not isinstance(rights, dict):
        raise Refused("permissions")
    if not any(rights.values()):
        raise Refused("permissions")
    for group, values in rights.items():
        if not isinstance(values, list) or any(
            not isinstance(v, str) or v not in allowed.get(group, ()) for v in values
        ):
            raise Refused("permissions")
    return "trade"


def observe(venue, link, ip):
    permission = "read"
    if venue == "hl":
        rows = read(
            "https://api.hyperliquid.xyz/info",
            {"type": "spotClearinghouseState", "user": link["address"]},
        )["balances"]
        field = "total"
    else:

        def get(path, query=""):
            stamp = str(time.time_ns() // 1000000)
            key = link["key"]
            sig = hmac.new(
                link["secret"].encode(),
                (stamp + key + "5000" + query).encode(),
                hashlib.sha256,
            )
            res = read(
                HOSTS[venue] + path + ("?" + query if query else ""),
                headers={
                    "X-BAPI-API-KEY": key,
                    "X-BAPI-TIMESTAMP": stamp,
                    "X-BAPI-RECV-WINDOW": "5000",
                    "X-BAPI-SIGN": sig.hexdigest(),
                },
            )
            if res["retCode"] != 0:
                raise Refused("bybit")
            return res["result"]

        info = get("/v5/user/query-api")
        permission = access(info)
        if not ip or info.get("ips") != [ip]:
            raise Refused("ip")
        rows = get("/v5/account/wallet-balance", "accountType=UNIFIED&coin=USDC")[
            "list"
        ][0]["coin"]
        field = "walletBalance"
    if not isinstance(rows, list):
        raise Refused("source")
    amount = Decimal(next((r[field] for r in rows if r["coin"] == "USDC"), "0"))
    if not amount.is_finite() or abs(amount) > 10**18:
        raise Refused("source")
    return {"usdc": str(amount), "stamp": int(time.time() * 1000), "access": permission}


def validate(venue, data):
    name = data.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[\w .-]{1,32}", name.strip()):
        raise Refused("name")
    link = {"name": name.strip()}
    if venue == "hl":
        address = data.get("address")
        if (
            not isinstance(address, str)
            or not re.fullmatch("0x[0-9a-fA-F]{40}", address)
            or not int(address, 16)
        ):
            raise Refused("address")
        link["address"] = address
    else:
        for field in ("key", "secret"):
            value = data.get(field)
            if not isinstance(value, str) or not re.fullmatch(
                "[a-zA-Z0-9_-]{12,128}", value
            ):
                raise Refused("credentials")
            link[field] = value
    return link


class Connections:
    def __init__(self):
        self.lock = Lock()
        self.edit = Lock()
        self.cache = {}
        self.ip = os.getenv("ACCOUNT_IP", "")
        self.path = Path(os.getenv("ACCOUNT_DIR", "/run/connections")) / "accounts.enc"
        self.cipher = None
        if os.getenv("ACCOUNT_MASTER"):
            from cryptography.fernet import Fernet

            self.cipher = Fernet(os.environ["ACCOUNT_MASTER"].encode())

    def load(self):
        try:
            token = self.path.read_bytes()
        except FileNotFoundError:
            return {}
        return json.loads(self.cipher.decrypt(token))

    def save(self, links):
        token = self.cipher.encrypt(json.dumps(links).encode())
        with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as out:
            try:
                out.write(token)
                out.flush()
                os.fsync(out.fileno())
                out.close()
                os.replace(out.name, self.path)
            finally:
                Path(out.name).unlink(missing_ok=True)

    def refresh(self, venue, link, entry):
        try:
            result = observe(venue, link, self.ip)
        except Exception:
            result = {"error": True}
        with self.lock:
            if self.cache.get(venue) is entry:
                entry.update(result)
                entry["next"] = time.monotonic() + 120

    def snapshot(self):
        with self.lock:
            links = self.load()
            cards = {}
            for venue, link in links.items():
                entry = self.cache.get(venue, {})
                if time.monotonic() >= entry.get("next", 0):
                    entry = self.cache[venue] = {"next": float("inf")}
                    Thread(
                        target=self.refresh, args=(venue, link, entry), daemon=True
                    ).start()
                cards[venue] = {
                    "name": link["name"],
                    "plan": link.get("plan"),
                    **{
                        k: entry[k]
                        for k in ("usdc", "stamp", "error", "access")
                        if k in entry
                    },
                }
            return {
                "cards": cards,
                "ip": self.ip,
                "plans": os.getenv("PAPER_PLANS") == "1",
            }

    def change(self, data):
        venue, action = data.get("venue"), data.get("action")
        if venue not in (*HOSTS, "hl") or action not in (
            "test",
            "connect",
            "remove",
            "plan",
        ):
            raise Refused("input")
        if not self.edit.acquire(False):
            raise Refused("busy")
        try:
            links = self.load()
            if action == "plan":
                if not os.getenv("PAPER_PLANS") == "1" or venue not in links:
                    raise Refused("plan")
                if __package__:
                    from .plans import configure
                else:
                    from plans import configure
                with self.lock:
                    links = self.load()
                    links[venue]["plan"] = configure(
                        venue, links[venue].get("plan"), data
                    )
                    self.save(links)
                return self.snapshot()
            if action == "remove":
                link = None
            else:
                if venue in links:
                    raise Refused("exists")
                link = validate(venue, data)
                try:
                    result = observe(venue, link, self.ip)
                except Refused:
                    raise
                except Exception:
                    raise Refused("source") from None
                if action == "test":
                    return result
            with self.lock:
                links = self.load()
                if action == "remove":
                    links.pop(venue, None)
                else:
                    links[venue] = link
                self.save(links)
                self.cache.pop(venue, None)
                if action == "connect":
                    self.cache[venue] = {**result, "next": time.monotonic() + 120}
            return self.snapshot()
        finally:
            self.edit.release()
