"""Free daily development inputs, isolated from paper and its evidence store."""

import csv
import hashlib
import json
import math
import sys
import time
import zlib
from contextlib import closing
from datetime import timedelta
from pathlib import Path

from p28.feeds import INFO, bybit, read
from .backfill import FIRST, END, EPOCH, HOUR, fetch, unpack
from .history import DAY, digest, reader
from .research import instruments
from .workload import deployment

ROOT = Path("/data")
CACHE = Path("/archive/public.sqlite")
VENUES = ("Bybit", "Hyperliquid")
ASSETS = ("BTC", "ETH")


def streams(venue):
    return [venue + "/" + c + suffix for c in ASSETS for suffix in ("", "/spot")]


def atomic(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")))
    tmp.replace(path)


def candle(values):
    t, *numbers = values
    if type(t) is not int or t % DAY or not FIRST <= t // DAY < END:
        raise ValueError("outside development")
    o, h, low, c, volume = map(float, numbers)
    if not (0 < low <= min(o, c) <= max(o, c) <= h < math.inf and 0 <= volume < math.inf):
        raise ValueError("invalid bar")
    return t // DAY, (o, h, low, c, volume)


def candles(stream, spots):
    venue, coin, spot = unpack(stream)
    start, stop = FIRST*DAY, END*DAY
    rows = {}
    while start < stop:
        if venue == "Bybit":
            symbol = coin + ("USDC" if spot else "PERP")
            category = "spot" if spot else "linear"
            time.sleep(.5)
            page = bybit(f"kline?interval=D&limit=750&category={category}&symbol={symbol}"
                         f"&start={start}&end={stop-1}")
            if page["symbol"] != symbol:
                raise ValueError("contract")
            batch = [(int(x[0]), *x[1:6]) for x in page["list"]]
        else:
            time.sleep(20)
            symbol = spots[stream[:-5]]["symbol"] if spot else coin
            page = read(INFO, dict(type="candleSnapshot", req=dict(coin=symbol, interval="1d",
                             startTime=start, endTime=stop-1)))
            if any(x["s"] != symbol or x["i"] != "1d" for x in page):
                raise ValueError("contract")
            batch = [(x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]) for x in page]
        if not batch:
            break
        for row in batch:
            d, bar = candle(row)
            if not start <= row[0] < stop or d in rows:
                raise ValueError("pagination")
            rows[d] = bar
        if venue == "Bybit":
            stop = min(rows)*DAY
        else:
            start = (max(rows)+1)*DAY
    if not rows:
        raise ValueError("empty")
    return [[d*DAY, *rows[d]] for d in sorted(rows)]


def trade_sample(stream, day):
    venue, coin, spot = unpack(stream)
    if venue != "Bybit" or not FIRST <= day < END:
        raise ValueError("trade scope")
    symbol = coin + ("USDC" if spot else "PERP")
    date = (EPOCH + timedelta(days=day)).isoformat()
    folder = "spot" if spot else "trading"
    prefix = f"https://public.bybit.com/{folder}/{symbol}/{symbol}"
    raw = fetch(prefix + ("_" if spot else "") + date + ".csv.gz", 65536, True)
    text = zlib.decompressobj(31).decompress(raw, 262144).decode("ascii")
    trade = next(csv.DictReader(text.rsplit("\n", 1)[0].splitlines()))
    t = int(float(trade["timestamp"]) * (1 if spot else 1000))
    price = float(trade["price"])
    if (t // DAY != day or trade.get("symbol", symbol) != symbol or not 0 < price < math.inf
            or not 0 < float(trade["volume" if spot else "size"]) < math.inf):
        raise ValueError("trade identity")
    return [t, price, hashlib.sha256(raw).hexdigest()]


def sample_days(stream, bars):
    if not stream.startswith("Bybit/"):
        return set()
    first = "2022-11-10" if stream.endswith("/spot") else "2023-05-29"
    return {str(d) for d in bars if (date := EPOCH+timedelta(days=d)).day == 1
            and date.isoformat() >= first}


def audit_samples(stream, bars, root):
    key = stream.replace("/", "-")
    path = root / (key + "-trades.json")
    samples = json.loads(path.read_bytes()) if path.exists() else {}
    expected = sample_days(stream, (t//DAY for t, *_ in bars))
    for day in sorted(map(int, expected-set(samples))):
        time.sleep(.45)
        try:
            samples[str(day)] = trade_sample(stream, day)
            atomic(path, samples)
        except Exception as exc:
            print("trade sample unavailable", stream, type(exc).__name__, flush=True)
    if set(samples) != expected:
        raise ValueError("monthly sample incomplete")
    return samples


def acquire(root=ROOT):
    spots = {}
    for venue in VENUES:
        for stream in streams(venue):
            path = root / (stream.replace("/", "-") + ".json")
            try:
                if path.exists():
                    item = json.loads(path.read_bytes())
                    if item["sha"] != digest(item["body"]):
                        raise ValueError("checksum")
                    bars = item["body"]["bars"]
                else:
                    if venue == "Hyperliquid" and stream.endswith("/spot") and not spots:
                        time.sleep(20)
                        spots = instruments()
                    bars = candles(stream, spots)
                samples = audit_samples(stream, bars, root) if venue == "Bybit" else {}
                body = dict(stream=stream, bars=bars, samples=samples)
                atomic(path, dict(sha=digest(body), body=body))
            except Exception as exc:
                print("development input unavailable", stream, type(exc).__name__, flush=True)
            Path("/tmp/heartbeat").touch()


def load_market(db, path, stream):
    packet = json.loads(path.read_bytes())
    body = packet["body"]
    if body["stream"] != stream or digest(body) != packet["sha"]:
        raise ValueError("input identity")
    bars = {}
    for values in body["bars"]:
        d, bar = candle(values)
        if d in bars:
            raise ValueError("duplicate")
        bars[d] = bar
    source = {d: (o, c) for d, o, c in db.execute(
        "select day,opening,closing from bars where stream=?", (stream,))}
    if not bars or source != {d: (x[0], x[3]) for d, x in bars.items()}:
        raise ValueError("candle disagreement")
    if set(body["samples"]) != sample_days(stream, bars):
        raise ValueError("sample coverage")
    for day, (stamp, price, sha) in body["samples"].items():
        if stamp // DAY != int(day) or len(sha) != 64 or not bars[int(day)][2] <= price <= bars[int(day)][1]:
            raise ValueError("trade disagreement")
    rates = {}
    if not stream.endswith("/spot"):
        interval = 8 if stream.startswith("Bybit/") else 1
        for t, rate in db.execute("select due,rate from funding where stream=? order by due", (stream,)):
            if not FIRST <= t // DAY < END or not abs(rate) < 1:
                raise ValueError("funding")
            rates.setdefault(t//DAY, []).append((t//HOUR % 24, rate))
        rates = {day: [r for _, r in values] for day, values in rates.items()
                 if [h for h, _ in values] == list(range(0, 24, interval))}
        if not rates:
            raise ValueError("missing funding")
    depth = {}
    for d, quoted, raw in db.execute("select day,quoted,body from depth where stream=? order by day",
                                    (stream,)):
        if d not in bars or quoted//DAY != d:
            continue
        bids, asks = json.loads(zlib.decompress(raw))
        bid, ask = float(bids[0][0]), float(asks[0][0])
        available = min(sum(float(q) for _, q in side) for side in (bids, asks))
        if not (0 < bid < ask < math.inf and 0 < available < math.inf):
            raise ValueError("invalid opening depth")
        depth[d] = ((ask-bid)/(ask+bid), available)
    return bars, rates, packet["sha"], len(body["samples"]), depth


def inputs(root, cache):
    markets = {}
    with closing(reader(cache)) as db:
        db.execute("begin")
        for venue in VENUES:
            for stream in streams(venue):
                path = root / (stream.replace("/", "-") + ".json")
                if path.exists():
                    markets[stream] = load_market(db, path, stream)
    return markets


if __name__ == "__main__":
    if len(sys.argv) == 3:
        obj = deployment("development", "quantcore.development_sources", *sys.argv[1:], [
            ("inputs", "/srv/quant/live/development", "/data", False)])
        worker = obj["spec"]["template"]["spec"]["containers"][0]
        worker["readinessProbe"]["exec"]["command"][-1] = (
            "import os,time; assert time.time()-os.stat('/tmp/heartbeat').st_mtime<4500")
        print(json.dumps(obj))
    else:
        while True:
            Path("/tmp/heartbeat").touch()
            acquire()
            time.sleep(3600)
