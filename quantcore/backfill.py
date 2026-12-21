"""Bounded public archive readers. No private accounts or paid endpoints."""

import hashlib
import json
import math
import re
import sqlite3
import struct
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from urllib.request import Request, build_opener

from p27.accounts import Direct
from p28.feeds import INFO, bybit, read, COINS
from .history import DAY
from .lifecycle import HISTORY_PLAN
from .research import instruments

EPOCH = date(1970, 1, 1)
FIRST, END, WALLET = [(date.fromisoformat(HISTORY_PLAN[k])-EPOCH).days
                      for k in ("first_day", "end_exclusive", "released_wallet_start")]
HOUR = 3600000
BASE = "https://quote-saver.bycsi.com/orderbook/"


def database(path):
    db = sqlite3.connect(path)
    db.execute("pragma journal_mode=WAL")
    db.executescript("""
        create table if not exists bars(stream text,day integer,opening real,closing real,
            primary key(stream,day));
        create table if not exists funding(stream text,due integer,rate real,primary key(stream,due));
        create table if not exists files(stream text,day integer,name text,primary key(stream,day));
        create table if not exists depth(stream text,day integer,quoted integer,body blob,sha text,
            primary key(stream,day));
        create table if not exists completed(stream text,kind text,stamp integer,
            primary key(stream,kind));
    """)
    return db


def unpack(stream):
    venue, coin, *extra = stream.split("/")
    if venue not in ("Bybit", "Hyperliquid") or coin not in COINS or extra not in ([], ["spot"]):
        raise ValueError("instrument")
    return venue, coin, bool(extra)


def insert(db, table, stream, rows):
    if table not in ("bars", "funding"):
        raise ValueError("table")
    clock = "day" if table == "bars" else "due"
    with db:
        for t, *values in rows:
            day = t if clock == "day" else t // DAY
            if type(t) is not int or not FIRST <= day < END:
                raise ValueError("outside development")
            nums = tuple(float(v) for v in values)
            if not all(math.isfinite(x) for x in nums):
                raise ValueError("nonfinite")
            if clock == "day" and (len(nums) != 2 or min(nums) <= 0):
                raise ValueError("price")
            if clock == "due" and (len(nums) != 1 or abs(nums[0]) >= 1):
                raise ValueError("rate")
            params = (stream, t, *nums)
            n = db.execute(f"insert or ignore into {table} values({','.join('?'*len(params))})", params)
            if not n.rowcount:
                previous = db.execute(f"select * from {table} where stream=? and {clock}=?",
                                      (stream, t)).fetchone()
                if previous != params:
                    raise ValueError("conflicting observation")


def download(db, stream, kind, spots):
    venue, coin, spot = unpack(stream)
    if kind not in ("bars", "funding") or (spot and kind == "funding"):
        raise ValueError("product")
    start, stop = FIRST*DAY, END*DAY
    if venue == "Hyperliquid" and kind == "funding":
        # Pages arrive oldest first and commit atomically. Resume after an interruption.
        last = db.execute("select max(due) from funding where stream=?", (stream,)).fetchone()[0]
        if last is not None:
            start = last + 1
    while start < stop:
        if venue == "Bybit":
            symbol = coin + ("USDC" if spot else "PERP")
            query = f"category={'spot' if spot else 'linear'}&symbol={symbol}"
            if kind == "bars":
                query += f"&start={start}&end={stop-1}"
                data = bybit("kline?interval=D&limit=1000&" + query)
                if data["symbol"] != symbol:
                    raise ValueError("wrong market")
                batch = [(int(r[0]), r[1], r[4]) for r in data["list"]]
            else:
                query += f"&startTime={start}&endTime={stop-1}"
                data = bybit("funding/history?limit=200&" + query)["list"]
                if any(r["symbol"] != symbol for r in data):
                    raise ValueError("wrong funding")
                batch = [(int(r["fundingRateTimestamp"]), r["fundingRate"]) for r in data]
        else:
            # Share the IP with ongoing studies. Pace even empty or failed requests.
            time.sleep(15)
            symbol = spots[stream[:-5]]["symbol"] if spot else coin
            if kind == "bars":
                rows = read(INFO, dict(type="candleSnapshot", req=dict(coin=symbol, interval="1d",
                                startTime=start, endTime=stop-1)))
                if any(r["s"] != symbol or r["i"] != "1d" for r in rows):
                    raise ValueError("wrong candle")
                batch = [(r["t"], r["o"], r["c"]) for r in rows]
            else:
                rows = read(INFO, dict(type="fundingHistory", coin=coin, startTime=start, endTime=stop-1))
                if any(r["coin"] != coin for r in rows):
                    raise ValueError("wrong funding")
                batch = [(r["time"], r["fundingRate"]) for r in rows]
        if not batch:
            break
        if not all(start <= r[0] < stop for r in batch):
            raise ValueError("pagination")
        if kind == "bars":
            if any(r[0] % DAY for r in batch):
                raise ValueError("unaligned bar")
            insert(db, kind, stream, [(t//DAY, o, c) for t, o, c in batch])
        else:
            insert(db, kind, stream, batch)
        if venue == "Bybit":
            stop = min(r[0] for r in batch)
            time.sleep(.25)
        else:
            start = max(r[0] for r in batch) + (DAY if kind == "bars" else 1)


def fetch(url, limit, ranged=False):
    headers = {"Range": f"bytes=0-{limit-1}"} if ranged else {}
    with build_opener(Direct()).open(Request(url, headers=headers), timeout=12) as res:
        return res.read(limit)


def directory(stream):
    venue, coin, spot = unpack(stream)
    if venue != "Bybit":
        raise ValueError("no free archive")
    symbol = coin + ("USDC" if spot else "PERP")
    return BASE + ("spot/" if spot else "linear/") + symbol + "/", symbol


def index(db, stream):
    prefix, symbol = directory(stream)
    page = fetch(prefix, 2000000).decode()
    names = re.findall(r"\d{4}-\d\d-\d\d_" + symbol + r"_ob\d+\.data\.zip", page)
    if not names:
        raise ValueError("archive unavailable")
    with db:
        for name in sorted(set(names)):
            day = (date.fromisoformat(name[:10])-EPOCH).days
            if FIRST <= day < END:
                db.execute("insert or ignore into files values(?,?,?)", (stream, day, name))


def snapshot(stream, day, name):
    """Sample the first full exchange snapshot for UTC-open diagnostics only."""
    prefix, symbol = directory(stream)
    expected = (EPOCH + timedelta(days=day)).isoformat() + "_" + symbol
    if not FIRST <= day < END or not re.fullmatch(expected + r"_ob\d+\.data\.zip", name):
        raise ValueError("archive scope")
    raw = fetch(prefix + name, 65536, True)
    if raw[:4] != b"PK\x03\x04" or struct.unpack_from("<H", raw, 8)[0] != 8:
        raise ValueError("archive format")
    offset = 30 + sum(struct.unpack_from("<HH", raw, 26))
    data = zlib.decompressobj(-15).decompress(raw[offset:], 500000)
    row = json.loads(data.split(b"\n", 1)[0])
    x = row["data"]
    if row["type"] != "snapshot" or x["s"] != symbol or row["ts"] // DAY != day:
        raise ValueError("snapshot identity")
    sides = [x[k][:10] for k in ("b", "a")]
    for levels, direction in zip(sides, (-1, 1)):
        prices = [float(p)*direction for p, q in levels]
        if (not levels or any(not 0 < float(v) < math.inf for pair in levels for v in pair)
                or prices != sorted(set(prices))):
            raise ValueError("invalid depth")
    if float(sides[0][0][0]) >= float(sides[1][0][0]):
        raise ValueError("crossed")
    return stream, day, row["ts"], zlib.compress(json.dumps(sides).encode()), hashlib.sha256(raw).hexdigest()


def collect(db, pulse):
    spots = {}
    jobs = []
    for coin in ("BTC", "ETH", *[c for c in COINS if c not in ("BTC", "ETH")]):
        for venue in ("Bybit", "Hyperliquid"):
            stream = venue + "/" + coin
            jobs.append((stream, "bars"))
            if coin in ("BTC", "ETH"):
                jobs.extend([(stream + "/spot", "bars"), (stream, "funding")])
                if venue == "Bybit":
                    jobs.extend([(stream, "files"), (stream+"/spot", "files")])
            else:
                jobs.append((stream, "funding"))
    # Finish the paired BTC and ETH audit before the longer secondary imports.
    sampled = False
    for stream, kind in jobs:
        if not sampled and unpack(stream)[1] not in ("BTC", "ETH"):
            sample_depth(db, pulse)
            sampled = True
        if db.execute("select 1 from completed where stream=? and kind=?", (stream, kind)).fetchone():
            continue
        try:
            if kind == "files":
                index(db, stream)
            else:
                if stream.startswith("Hyperliquid/") and stream.endswith("/spot") and not spots:
                    spots = instruments()
                download(db, stream, kind, spots)
                if not db.execute(f"select 1 from {kind} where stream=? limit 1", (stream,)).fetchone():
                    raise ValueError("empty response")
            with db:
                db.execute("insert into completed values(?,?,?)", (stream, kind, int(time.time())))
        except Exception as exc:
            print("source unavailable", stream, kind, type(exc).__name__, flush=True)
        pulse()
    if not sampled:
        sample_depth(db, pulse)


def sample_depth(db, pulse):
    pending = db.execute("""select f.stream,f.day,f.name from files f left join depth d
        on d.stream=f.stream and d.day=f.day where d.day is null order by f.day desc,f.stream""").fetchall()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i in range(0,len(pending),4):
            start = time.monotonic()
            jobs = [pool.submit(snapshot,*args) for args in pending[i:i+4]]
            for job in jobs:
                try:
                    data = job.result()
                except Exception as exc:
                    print("snapshot unavailable", type(exc).__name__, flush=True)
                    continue
                with db:
                    db.execute("insert or ignore into depth values(?,?,?,?,?)", data)
            if i % 80 == 0:
                pulse()
            time.sleep(max(0, .4-(time.monotonic()-start)))
    pulse()
