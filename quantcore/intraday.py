"""Bounded public USDC tape. Trades are triggers only, never fills."""

import csv
import gzip
import hashlib
import io
import json
import math
import os
import re
import shutil
import tempfile
import zipfile
from datetime import timedelta
from pathlib import Path
from urllib.request import build_opener, Request

from p27.accounts import Direct
from .backfill import FIRST, END, EPOCH, directory
from .collector import PERIOD
from .history import DAY
from .development_sources import atomic

SLOTS = DAY//PERIOD
CRASH = 19586
LIMIT = 384*1024**2


def download(url, f):
    h = hashlib.sha256()
    with build_opener(Direct()).open(Request(url), timeout=30) as data:
        if data.status != 200:
            raise ValueError("partial file")
        while chunk := data.read(512*1024):
            if f.tell()+len(chunk) > LIMIT:
                raise ValueError("size limit")
            h.update(chunk)
            f.write(chunk)
    f.seek(0)
    return h.hexdigest()


def books(lines, symbol, day):
    start = day*DAY
    previous = seq = None
    sides = [{}, {}]
    for line in lines:
        x = json.loads(line)
        stamp, data = x["ts"], x["data"]
        if data["s"] != symbol or (previous is not None and stamp < previous):
            raise ValueError("book identity")
        if x["type"] == "snapshot":
            sides = [{}, {}]
        elif x["type"] != "delta" or seq is None or data["u"] != seq+1:
            raise ValueError("book discontinuity")
        seq = data["u"]
        for side, field in zip(sides, ("b","a")):
            for px, size in data[field]:
                p, q = float(px), float(size)
                if not (0 < p < math.inf and 0 <= q < math.inf):
                    raise ValueError("level")
                if q:
                    side[p] = (px, size)
                else:
                    side.pop(p, None)
        first = previous is None or previous//PERIOD != stamp//PERIOD
        previous = stamp
        if not first or not start <= stamp < start+DAY:
            continue
        levels = [[side[p] for p in sorted(side, reverse=i == 0)[:10]]
                  for i, side in enumerate(sides)]
        if not all(levels) or float(levels[0][0][0]) >= float(levels[1][0][0]):
            raise ValueError("crossed")
        yield stamp, levels


def extrema(lines, symbol, day):
    periods = {}
    spot = symbol.endswith("USDC")
    for row in csv.DictReader(lines):
        t = int(float(row["timestamp"])*(1 if spot else 1000))
        if t//DAY != day:
            continue
        px = float(row["price"])
        if row.get("symbol", symbol) != symbol or not 0 < px < math.inf:
            raise ValueError("trade")
        item = (t, px)
        lo, hi = periods.get(t//PERIOD, (item, item))
        periods[t//PERIOD] = (min(lo, item, key=lambda a:a[1]), max(hi, item, key=lambda a:a[1]))
    return sorted(set(v for pair in periods.values() for v in pair))


def pack(root, stream, day, name):
    if not FIRST <= day < END or stream.split("/")[1] not in ("BTC","ETH"):
        raise ValueError("range")
    base, symbol = directory(stream)
    date = (EPOCH+timedelta(days=day)).isoformat()
    if not re.fullmatch(date+"_"+symbol+r"_ob\d+\.data\.zip", name):
        raise ValueError("file scope")
    dest = root/f"{day}-{symbol}.gz"
    path = dest.with_suffix(".json")
    if path.exists() or shutil.disk_usage(root).free < 15*1024**3:
        return
    spot = symbol.endswith("USDC")
    url = "https://public.bybit.com/" + ("spot/" if spot else "trading/") + symbol + "/" + symbol
    with tempfile.TemporaryFile(dir=root) as f:
        trades = download(url+("_" if spot else "")+date+".csv.gz", f)
        with gzip.open(f,"rt") as lines:
            marks = extrema(lines, symbol, day)
    if not marks:
        raise ValueError("no trades")
    tmp = dest.with_suffix(".tmp")
    with tempfile.TemporaryFile(dir=root) as f:
        depth = download(base+name, f)
        with zipfile.ZipFile(f) as z, gzip.open(tmp, "wt", compresslevel=2) as out:
            item, = z.infolist()
            if item.file_size > 4*1024**3:
                raise ValueError("expanded size")
            n = 0
            with z.open(item) as lines:
                for t, levels in books(lines, symbol, day):
                    out.write(json.dumps([t,levels], separators=(",",":"))+"\n")
                    n += 1
            if not n:
                raise ValueError("no books")
            out.write(json.dumps(marks)+"\n")
    os.replace(tmp,dest)
    atomic(path,dict(day=day, stream=stream, trades=trades, depth=depth, slots=n,
                     triggers=len(marks), sha=hashlib.sha256(dest.read_bytes()).hexdigest()))


def read_pack(path):
    item = json.loads(path.read_bytes())
    raw = path.with_suffix(".gz").read_bytes()
    if hashlib.sha256(raw).hexdigest() != item["sha"]:
        raise ValueError("tape checksum")
    rows = gzip.decompress(raw).splitlines()
    marks = json.loads(rows.pop())
    if len(rows) != item["slots"] or len(marks) != item["triggers"]:
        raise ValueError("incomplete")
    return [json.loads(row) for row in rows], marks
