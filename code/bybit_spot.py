"""Bybit public spot data and a local USDC paper account."""
import argparse
import csv
import json
import sqlite3
import sys
from datetime import datetime, timezone
from decimal import Decimal as D, DecimalException
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

SYMBOLS = ("BTCUSDC", "ETHUSDC")
DAY = 86_400_000


def market(endpoint, symbol, **params):
    query = urlencode(dict(category="spot", symbol=symbol, **params))
    with urlopen(f"https://api.bybit.com/v5/market/{endpoint}?{query}", timeout=15) as response:
        payload = json.load(response)
    if payload["retCode"] != 0:
        raise ValueError(payload["retMsg"])
    result = payload["result"]
    rows = result["list"]
    if not rows:
        raise ValueError(f"No data for {symbol}")
    returned = result["symbol"] if endpoint == "kline" else rows[0]["symbol"]
    if returned != symbol:
        raise ValueError(f"No matching data for {symbol}")
    return int(payload["time"]), rows


def daily_closes(symbol, days):
    if not 1 <= days <= 999:
        raise ValueError("Request 1 to 999 days")
    now, rows = market("kline", symbol, interval="D", limit=days + 1)
    closes = {int(row[0]): D(row[4]) for row in rows}
    midnight = now // DAY * DAY
    history = {}
    for stamp in range(midnight - days * DAY, midnight, DAY):
        price = closes.get(stamp)
        if price is None or not price.is_finite() or price <= 0:
            raise ValueError(f"Missing or invalid close for {symbol} at {stamp}")
        history[datetime.fromtimestamp(stamp / 1000, timezone.utc).date()] = price
    return history


def export(days):
    btc, eth = (daily_closes(symbol, days) for symbol in SYMBOLS)
    if btc.keys() != eth.keys():
        raise ValueError("Market dates differ, retry after the UTC rollover")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["date", *SYMBOLS])
    writer.writerows((day, btc[day], eth[day]) for day in btc)


def balances(db):
    wallet = {"USDC": D(100), "BTC": D(0), "ETH": D(0)}
    for asset, quantity, cash in db.execute("SELECT asset, quantity, cash FROM fills ORDER BY rowid"):
        wallet[asset] += D(quantity)
        wallet["USDC"] += D(cash)
    return wallet


def fill(db, symbol, side, budget, fee_bps):
    if symbol not in SYMBOLS or side not in ("buy", "sell"):
        raise ValueError("Unsupported paper order")
    if not 0 <= fee_bps < 10000:
        raise ValueError("Invalid fee")
    _, instruments = market("instruments-info", symbol)
    instrument = instruments[0]
    if instrument["status"] != "Trading":
        raise ValueError("Trading suspended")
    limits = instrument["lotSizeFilter"]
    asset = symbol[:-4]
    now, quotes = market("tickers", symbol)
    buying = side == "buy"
    book = "ask1" if buying else "bid1"
    price = D(quotes[0][book + "Price"])
    depth = D(quotes[0][book + "Size"])
    step = D(limits["basePrecision"])
    if any(not x.is_finite() or x <= 0 for x in (price, depth, step)):
        raise ValueError("Invalid market quote or precision")
    rate = D(fee_bps) / 10000
    with db:
        db.execute("BEGIN IMMEDIATE")
        wallet = balances(db)
        if buying:
            if not budget.is_finite() or not 0 < budget <= wallet["USDC"]:
                raise ValueError("Invalid budget or insufficient USDC")
            size = budget / (price * (1 + rate))
        else:
            size = wallet[asset]
        qty = (size // step) * step
        value = qty * price
        if qty < D(limits["minOrderQty"]) or value < D(limits["minOrderAmt"]):
            raise ValueError("Below the spot minimum")
        if qty > min(depth, D(limits["maxMarketOrderQty"])) or value > D(limits["maxOrderAmt"]):
            raise ValueError("Exceeds displayed liquidity or spot maximum")
        fee = value * rate
        cash = (-value if buying else value) - fee
        db.execute("INSERT INTO fills VALUES (?, ?, ?, ?, ?, ?)",
                   (now, asset, str(qty if buying else -qty), str(price), str(fee), str(cash)))
    return f"Paper {side} {qty} {asset} at {price}, fee {fee} USDC"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("data/paper.sqlite3"))
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("closes").add_argument("--days", type=int, default=365)
    commands.add_parser("balance")
    for action in ("buy", "sell"):
        cmd = commands.add_parser(action)
        cmd.add_argument("symbol", choices=SYMBOLS)
        if action == "buy":
            cmd.add_argument("budget", help="USDC including fees")
        cmd.add_argument("--fee-bps", type=int, default=25)
    args = parser.parse_args()
    try:
        if args.action == "closes":
            return export(args.days)
        args.db.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(args.db)
        try:
            db.execute("""CREATE TABLE IF NOT EXISTS fills
                          (time_ms INTEGER, asset TEXT, quantity TEXT, price TEXT, fee TEXT, cash TEXT)""")
            if args.action != "balance":
                print(fill(db, args.symbol, args.action, D(getattr(args, "budget", "0")), args.fee_bps))
            print("Paper account", *(f"{v:f} {k}" for k, v in balances(db).items()))
        finally:
            db.close()
    except (OSError, sqlite3.Error, ValueError, DecimalException, KeyError, IndexError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
