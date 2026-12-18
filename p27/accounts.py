"""Public quotes and optional, strictly read-only account observations."""

import hashlib
import hmac
import json
import os
import re
import time
from decimal import Decimal
from pathlib import Path
from urllib.request import build_opener, HTTPRedirectHandler, Request

VENUES = {
    "Bybit": dict(pair="BTC/USDC", step="0.000001", minimum=5, bps=25),
    "Hyperliquid": dict(pair="UBTC/USDC", step="0.00001", minimum=10, bps=10),
}
INFO = "https://api.hyperliquid.xyz/info"


class Direct(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def read(url, body=None, headers=None):
    request = Request(url, json.dumps(body).encode() if body else None, headers or {})
    request.add_header("Content-Type", "application/json")
    with build_opener(Direct()).open(request, timeout=5) as response:
        return json.loads(response.read(2_000_000))


def valid(ok):
    if not ok:
        raise ValueError("Invalid source or account")


def quote(venue):
    if venue == "Bybit":
        raw = read(
            "https://api.bybit.com/v5/market/orderbook?category=spot&symbol=BTCUSDC&limit=1"
        )
        d = raw["result"]
        valid(raw["retCode"] == 0 and d["s"] == "BTCUSDC")
        return [d["ts"], *d["b"][0], *d["a"][0]]
    valid(venue == "Hyperliquid")
    d = read(INFO, {"type": "l2Book", "coin": "@142"})
    valid(d["coin"] == "@142")
    b, a = [side[0] for side in d["levels"]]
    return [d["time"], b["px"], b["sz"], a["px"], a["sz"]]


def instruments(venue):
    if venue == "Bybit":
        d = read(
            "https://api.bybit.com/v5/market/instruments-info?category=spot&symbol=BTCUSDC"
        )["result"]["list"][0]
        lot = d["lotSizeFilter"]
        valid(
            d["symbol"] == "BTCUSDC"
            and d["status"] == "Trading"
            and Decimal(lot["basePrecision"]) == Decimal(VENUES[venue]["step"])
            and Decimal(lot["minOrderAmt"]) <= 5
            and Decimal(lot["minOrderQty"]) <= Decimal("0.000001")
        )
    else:
        d = read(INFO, {"type": "spotMeta"})
        tokens = {t["index"]: t for t in d["tokens"]}
        valid(
            tokens[197]["name"] == "UBTC"
            and tokens[197]["szDecimals"] == 5
            and tokens[0]["name"] == "USDC"
            and any(
                t["name"] == "@142" and t["tokens"] == [197, 0] for t in d["universe"]
            )
        )


def balance(venue, root=Path("/run/accounts")):
    """No private key for Hyperliquid. Never forward credentials to redirects."""
    if venue == "Hyperliquid":
        address = (root / "address").read_text().strip()
        valid(re.fullmatch(r"0x[0-9a-fA-F]{40}", address))
        rows = read(INFO, dict(type="spotClearinghouseState", user=address))["balances"]
        amount = next((x["total"] for x in rows if x["coin"] == "USDC"), "0")
    else:
        valid(venue == "Bybit")
        key = (root / "key").read_text().strip()
        secret = (root / "secret").read_bytes().strip()
        region = os.environ.get("BYBIT_REGION", "EU")
        host = {"EU": "https://api.bybit.eu", "GLOBAL": "https://api.bybit.com"}[region]
        valid(key and secret)

        def get(path, query=""):
            stamp = str(time.time_ns() // 1000000)
            sig = hmac.new(
                secret, (stamp + key + "5000" + query).encode(), hashlib.sha256
            ).hexdigest()
            d = read(
                host + path + ("?" + query if query else ""),
                headers={
                    "X-BAPI-API-KEY": key,
                    "X-BAPI-TIMESTAMP": stamp,
                    "X-BAPI-RECV-WINDOW": "5000",
                    "X-BAPI-SIGN": sig,
                },
            )
            valid(d["retCode"] == 0)
            return d["result"]

        valid(get("/v5/user/query-api")["readOnly"] == 1)
        rows = get("/v5/account/wallet-balance", "accountType=UNIFIED&coin=USDC")[
            "list"
        ][0]["coin"]
        amount = next((x["walletBalance"] for x in rows if x["coin"] == "USDC"), "0")
    amount = Decimal(amount)
    valid(amount.is_finite())
    return str(amount)
