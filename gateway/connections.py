"""Private USDC observations. Single gateway process, no execution interface."""

import base64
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


INFO = "https://api.hyperliquid.xyz/info"


def public_address(value):
    if (
        not isinstance(value, str)
        or not re.fullmatch("0x[0-9a-fA-F]{40}", value)
        or not int(value, 16)
    ):
        raise Refused("address")
    return value.lower()


def role(address):
    return read(INFO, {"type": "userRole", "user": address})


def children(master):
    rows = read(INFO, {"type": "subAccounts", "user": master})
    if rows is None:
        return []
    return [
        {"name": row["name"][:64], "address": public_address(row["subAccountUser"])}
        for row in rows
        if public_address(row["master"]) == master.lower()
    ]


def check_agent(agent, master):
    result = role(agent)
    if (
        result.get("role") != "agent"
        or result.get("data", {}).get("user", "").lower() != master.lower()
    ):
        raise Refused("agent")


def agent_box(data):
    if "box" not in data:
        return None
    try:
        box = data["box"]
        if (
            not os.getenv("AGENT_PUBLIC")
            or not isinstance(box, str)
            or len(base64.b64decode(box, validate=True)) != 384
        ):
            raise ValueError()
        return box
    except (TypeError, ValueError):
        raise Refused("agent") from None


def taker(value):
    bps = Decimal(value) * 10000
    if not bps.is_finite() or not 0 <= bps <= 100:
        raise Refused("fees")
    return float(bps)


def observe(venue, link, ip):
    permission = "read"
    extra = {}
    if venue in ("hl", "hlsub"):
        owner = link.get("master", link["address"])
        identity = role(link["address"])
        if venue == "hlsub":
            if (
                identity.get("role") != "subAccount"
                or identity.get("data", {}).get("master", "").lower() != owner.lower()
            ):
                raise Refused("subaccount")
        elif identity.get("role") not in ("user", "missing", "subAccount"):
            raise Refused("identity")
        elif identity["role"] == "subAccount":
            owner = public_address(identity["data"]["master"])
        extra["role"] = identity["role"]
        if link.get("agent"):
            try:
                check_agent(link["agent"], owner)
                extra["agentStatus"] = "verified"
            except Refused:
                extra["agentStatus"] = "invalid"
            except Exception:
                extra["agentStatus"] = "unknown"
        rows = read(
            INFO,
            {"type": "spotClearinghouseState", "user": link["address"]},
        )["balances"]
        field = "total"
        if os.getenv("PORTFOLIO_DIR"):
            try:
                state = read(
                    INFO, {"type": "clearinghouseState", "user": link["address"]}
                )
                margin = state["marginSummary"]
                extra["detail"] = dict(
                    perp=margin["accountValue"],
                    used=margin["totalMarginUsed"],
                    free=state["withdrawable"],
                    positions=[
                        dict(
                            symbol=p["coin"],
                            qty=p["szi"],
                            pnl=p["unrealizedPnl"],
                            entry=p["entryPx"],
                        )
                        for row in state["assetPositions"]
                        for p in [row["position"]]
                        if Decimal(p["szi"])
                    ],
                )
                mode = read(INFO, {"type": "userAbstraction", "user": link["address"]})
                extra["detail"]["mode"] = mode
                fees = read(INFO, {"type": "userFees", "user": owner})
                extra["taker"] = dict(
                    perp=taker(fees["userCrossRate"]),
                    spot=taker(fees["userSpotCrossRate"]),
                )
            except Exception:
                extra.setdefault("detail", None)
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
        enabled = os.getenv("PORTFOLIO_DIR")
        account = get(
            "/v5/account/wallet-balance",
            "accountType=UNIFIED" if enabled else "accountType=UNIFIED&coin=USDC",
        )["list"][0]
        rows = account["coin"]
        if enabled:
            detail = dict(
                equity=account.get("totalEquity"),
                used=account.get("totalInitialMargin"),
                free=account.get("totalAvailableBalance"),
                usdt=next(
                    (x["walletBalance"] for x in rows if x["coin"] == "USDT"), "0"
                ),
            )
            extra["detail"] = detail
            positions = []
            try:
                for coin in ("USDC", "USDT"):
                    result = get(
                        "/v5/position/list",
                        "category=linear&limit=200&settleCoin=" + coin,
                    )
                    if result.get("nextPageCursor") and len(result["list"]) >= 200:
                        detail["partial"] = True
                    positions.extend(
                        dict(
                            symbol=p["symbol"],
                            qty=str(
                                Decimal(p["size"]) * (1 if p["side"] == "Buy" else -1)
                            ),
                            pnl=p["unrealisedPnl"],
                            entry=p["avgPrice"],
                        )
                        for p in result["list"]
                        if Decimal(p["size"])
                    )
            except Exception:
                detail["partial"] = True
            detail["positions"] = positions
            try:
                rates = {}
                extra["taker"] = rates
                for kind, category, symbol in (
                    ("perp", "linear", "BTCPERP"),
                    ("spot", "spot", "BTCUSDC"),
                    ("ETH", "linear", "ETHPERP"),
                    ("SOL", "linear", "SOLPERP"),
                ):
                    rate = get(
                        "/v5/account/fee-rate",
                        "category=" + category + "&symbol=" + symbol,
                    )["list"][0]
                    if rate["symbol"] == symbol:
                        rates[kind] = taker(rate["takerFeeRate"])
                extra["taker"] = rates
            except Exception:
                pass
        field = "walletBalance"
    if not isinstance(rows, list):
        raise Refused("source")
    amount = Decimal(next((r[field] for r in rows if r["coin"] == "USDC"), "0"))
    if not amount.is_finite() or abs(amount) > 10**18:
        raise Refused("source")
    return {
        "usdc": str(amount),
        "stamp": int(time.time() * 1000),
        "access": permission,
        **extra,
    }


def validate(venue, data):
    name = data.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[\w .-]{1,32}", name.strip()):
        raise Refused("name")
    link = {"name": name.strip()}
    if venue in ("hl", "hlsub"):
        link["address"] = public_address(data.get("address"))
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
                    "sealedAgent": bool(link.get("box")),
                    **{
                        k: entry[k]
                        for k in (
                            "usdc",
                            "stamp",
                            "error",
                            "access",
                            "role",
                            "agentStatus",
                            "detail",
                            "taker",
                        )
                        if k in entry
                    },
                }
            return {
                "cards": cards,
                "ip": self.ip,
                "agentPublic": os.getenv("AGENT_PUBLIC"),
                "plans": os.getenv("PAPER_PLANS") == "1",
            }

    def change(self, data):
        venue, action = data.get("venue"), data.get("action")
        if venue not in (*HOSTS, "hl", "hlsub") or action not in (
            "children",
            "agent",
            "agentTest",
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
            if action == "children":
                if venue != "hlsub" or "hl" not in links:
                    raise Refused("subaccount")
                return {"children": children(links["hl"]["address"])}
            if action in ("agent", "agentTest"):
                if venue not in ("hl", "hlsub") or venue not in links:
                    raise Refused("agent")
                candidate = links[venue].copy()
                if data.get("agent") == "" and action == "agent":
                    candidate.pop("agent", None)
                else:
                    candidate["agent"] = public_address(data.get("agent"))
                result = observe(venue, candidate, self.ip)
                if "agent" in candidate and result.get("agentStatus") != "verified":
                    raise Refused("agent")
                if action == "agentTest":
                    return {"verified": True}
                with self.lock:
                    links = self.load()
                    if "agent" in candidate:
                        links[venue]["agent"] = candidate["agent"]
                        if box := agent_box(data):
                            links[venue]["box"] = box
                        else:
                            links[venue].pop("box", None)
                    else:
                        links[venue].pop("agent", None)
                        links[venue].pop("box", None)
                    self.save(links)
                    self.cache[venue] = {**result, "next": time.monotonic() + 120}
                return self.snapshot()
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
                if venue == "hlsub":
                    if "hl" not in links:
                        raise Refused("subaccount")
                    link["master"] = links["hl"]["address"]
                if (
                    venue == "hl"
                    and "hlsub" in links
                    and links["hlsub"]["master"].lower() != link["address"]
                ):
                    raise Refused("subaccount")
                if venue in ("hl", "hlsub") and data.get("agent"):
                    link["agent"] = public_address(data["agent"])
                    if box := agent_box(data):
                        link["box"] = box
                try:
                    result = observe(venue, link, self.ip)
                    if "agent" in link and result.get("agentStatus") != "verified":
                        raise Refused("agent")
                    if venue == "hl" and result.get("role") == "subAccount":
                        raise Refused("identity")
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
