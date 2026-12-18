"""Bybit testnet client and standalone command line probe."""

import argparse
from decimal import Decimal as D, ROUND_DOWN, ROUND_UP
from getpass import getpass
import hashlib
import hmac
import json
import re
import time
import sys
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPRedirectHandler, Request, ProxyHandler

BASE = "https://api-testnet.bybit.com/v5/"
PAIR = dict(category="spot", symbol="BTCUSDT")
TERMINAL = {"Rejected", "Cancelled", "Filled", "PartiallyFilledCanceled", "Deactivated"}


class Direct(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def require(ok):
    if not ok:
        raise ValueError("Check failed")


def client(key, secret):
    def request(path, fields, post=False):
        require(
            path in ("order/create", "order/cancel")
            if post
            else path
            in (
                "order/realtime",
                "order/history",
                "execution/list",
                "market/orderbook",
                "market/instruments-info",
                "user/query-api",
                "account/wallet-balance",
            )
        )
        payload = (
            json.dumps(fields, separators=(",", ":")) if post else urlencode(fields)
        )
        headers = {"Content-Type": "application/json"}
        if not path.startswith("market/"):
            ts = str(time.time_ns() // 1000000)
            sig = hmac.new(
                secret.encode(), (ts + key + "5000" + payload).encode(), hashlib.sha256
            ).hexdigest()
            headers.update(
                {
                    "X-BAPI-API-KEY": key,
                    "X-BAPI-SIGN": sig,
                    "X-BAPI-TIMESTAMP": ts,
                    "X-BAPI-RECV-WINDOW": "5000",
                }
            )
        req = Request(
            BASE + path + ("" if post else "?" + payload),
            payload.encode() if post else None,
            headers,
        )
        with build_opener(ProxyHandler({}), Direct()).open(req, timeout=6) as response:
            result = json.loads(response.read(1000000))
        require(result["retCode"] == 0)
        return result["result"]

    return request


def order(get, link, ioc):
    row = get("market/instruments-info", PAIR)["list"][0]
    require(row["symbol"] == PAIR["symbol"] and row["status"] == "Trading")
    book = get("market/orderbook", dict(PAIR, limit=1))
    bid, ask = D(book["b"][0][0]), D(book["a"][0][0])
    require(
        book["s"] == PAIR["symbol"]
        and 0 < bid < ask
        and abs(time.time() * 1000 - int(book["ts"])) < 10000
    )
    step = D(row["lotSizeFilter"]["basePrecision"])
    tick = D(row["priceFilter"]["tickSize"])
    price = (
        ask
        if ioc
        else (bid * D(".99") / tick).to_integral_value(rounding=ROUND_DOWN) * tick
    )
    qty = (D(6) / price / step).to_integral_value(rounding=ROUND_UP) * step
    require(0 < D(row["lotSizeFilter"]["minOrderAmt"]) <= qty * price <= 10)
    return dict(
        PAIR,
        orderLinkId=link,
        side="Buy",
        orderType="Limit",
        price=format(price, "f"),
        qty=format(qty, "f"),
        timeInForce="IOC" if ioc else "PostOnly",
        isLeverage=0,
    )


def reconcile(row, fills):
    require(
        row["orderStatus"] in TERMINAL
        and row["side"] == "Buy"
        and row["symbol"] == "BTCUSDT"
    )
    found = {}
    for fill in fills:
        require(
            fill["orderId"] == row["orderId"]
            and fill["symbol"] == "BTCUSDT"
            and fill["side"] == "Buy"
        )
        key = fill["execId"]
        require(key and (key not in found or found[key] == fill))
        found[key] = fill
    qty = sum(D(f["execQty"]) for f in found.values())
    require(qty == D(row["cumExecQty"]) and 0 <= qty <= D(row["qty"]))
    return dict(
        status=row["orderStatus"],
        executions=len(found),
        duplicates=len(fills) - len(found),
        qty=str(qty),
        partial=0 < qty < D(row["qty"]),
    )


def settle(get, link):
    query = dict(PAIR, orderLinkId=link)
    for _ in range(10):
        time.sleep(1)
        rows = (
            get("order/realtime", query)["list"] or get("order/history", query)["list"]
        )
        if not rows:
            continue
        require(len(rows) == 1 and rows[0]["orderLinkId"] == link)
        row = rows[0]
        if row["orderStatus"] not in TERMINAL:
            if row["orderStatus"] in ("New", "PartiallyFilled"):
                get("order/cancel", query, True)
            continue
        report = get("execution/list", dict(PAIR, orderId=row["orderId"], limit=100))
        require(len(report["list"]) < 100 or not report.get("nextPageCursor"))
        return reconcile(row, report["list"])
    raise TimeoutError()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("check", "cancel", "ioc", "resume"))
    parser.add_argument("--link")
    args = parser.parse_args()
    require((args.mode == "resume") == bool(args.link))
    link = args.link or "p43-" + str(time.time_ns())
    require(re.fullmatch("p43-[0-9]{19}", link))
    require(sys.stdin.isatty() and sys.stderr.isatty())
    get = client(getpass("Bybit TESTNET key > "), getpass("Bybit TESTNET secret > "))
    data = get("account/wallet-balance", dict(accountType="UNIFIED", coin="USDT"))
    if args.mode == "check":
        require(
            any(
                c["coin"] == "USDT" and D(c["walletBalance"]) >= 10
                for r in data["list"]
                for c in r["coin"]
            )
        )
        order(get, link, False)
        print("Testnet balance and instrument checked")
        return
    print("Recovery ID", link, flush=True)
    if args.mode != "resume":
        require(
            input("Type TESTNET to submit one spot test order up to 10 test USDT > ")
            == "TESTNET"
        )
        payload = order(get, link, args.mode == "ioc")
        try:
            get("order/create", payload, True)
        finally:
            print(settle(get, link))
    else:
        print(settle(get, link))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise SystemExit(
            "Unverified. Check Bybit Testnet open orders and resume with the same recovery ID before another run."
        ) from None
