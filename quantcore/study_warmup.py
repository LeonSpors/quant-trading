"""Released closes for indicators only. Never used as executions or study days."""

import json
import math
import time
from p28.feeds import INFO, bybit, read
from .backfill import WALLET
from .development_sources import ASSETS, VENUES, atomic
from .history import DAY


def closes(venue, coin, today):
    first = max(WALLET,today-182)
    if first >= today:
        return {}
    lo, hi = first*DAY, today*DAY-1
    if venue == "Bybit":
        symbol = coin+"PERP"
        data = bybit(f"kline?interval=D&limit=200&category=linear&symbol={symbol}&start={lo}&end={hi}")
        if data["symbol"] != symbol:
            raise ValueError("symbol")
        rows = [(int(r[0]),float(r[4]),float(r[5])) for r in data["list"]]
    else:
        data = read(INFO,dict(type="candleSnapshot",req=dict(coin=coin,interval="1d",
                                                           startTime=lo,endTime=hi)))
        if any(r["s"]!=coin or r["i"]!="1d" for r in data):
            raise ValueError("contract")
        rows = [(r["t"],float(r["c"]),float(r["v"])) for r in data if r["t"]<=hi]
    result = {}
    for t,c,v in rows:
        day = str(t//DAY)
        if t%DAY or not lo<=t<=hi or day in result or not (0<c<math.inf and 0<v<math.inf):
            raise ValueError("invalid warmup")
        result[day] = c
    return result


def run(root):
    path = root/"warmup.json"
    today = time.time_ns()//1000000//DAY
    if path.exists() and json.loads(path.read_bytes())["day"]==today:
        return
    bars = {}
    for venue in VENUES:
        for coin in ASSETS:
            bars[venue+"/"+coin] = closes(venue,coin,today)
            time.sleep(2)
    atomic(path,dict(day=today,stamp=time.time_ns()//1000000,bars=bars))


def seed(state,packet,funding):
    # Preserve the first known value and availability time across hourly refreshes.
    for name,source,field,scale in (("bars",packet,"bars",1),("rates",funding,"rates",DAY)):
        known = source["stamp"]
        if known>state["cursor"]:
            continue
        for stream,rows in source[field].items():
            dest = state.setdefault("seed",{}).setdefault(name,{}).setdefault(stream,{})
            for t,value in (rows.items() if name=="bars" else rows):
                t = int(t)
                end = (t+1)*DAY if name=="bars" else t
                if WALLET<=t//scale and end<=known and math.isfinite(value):
                    dest.setdefault(str(t),[known,value])
            for t in list(dest):
                if int(t)//scale < state["cursor"]//DAY-(185 if name=="bars" else 12):
                    del dest[t]
