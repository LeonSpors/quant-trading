"""Fetch public 15-minute contract bars used for the first execution window."""

import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from expanded import END, FIRST, SYMBOLS

_lock = threading.Lock()
_last = 0.0


def fetch(task):
    global _last
    folder, symbol, end = task
    path = folder / f"{symbol}-candles-{end}.json"
    if path.exists():
        return
    url = f"https://api.bybit.com/v5/market/kline?category=linear&symbol={symbol}&interval=15&limit=1000&end={end - 1}"
    for attempt in range(5):
        with _lock:
            time.sleep(max(0, _last + 0.065 - time.monotonic()))
            _last = time.monotonic()
        try:
            with urlopen(url, timeout=25) as response:
                payload = json.load(response)
            if payload["retCode"] or payload["result"]["symbol"] != symbol:
                raise ValueError(payload["retMsg"])
            rows = payload["result"]["list"]
            if len(rows) != 1000 or int(rows[0][0]) != end - 900000:
                raise ValueError("Unexpected candle page")
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(rows))
            tmp.replace(path)
            return
        except (ValueError, OSError):
            if attempt == 4:
                raise
            time.sleep(2**attempt)


def prepare(folder=Path("data/phase2study")):
    folder.mkdir(exist_ok=True, parents=True)
    endpoints = range(END.value // 10**6, FIRST.value // 10**6, -900000000)
    jobs = [(folder, s, e) for s in SYMBOLS for e in endpoints]
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(fetch, jobs))
    return folder


def intraday(folder, s):
    data = []
    for end in range(END.value // 10**6, FIRST.value // 10**6, -900000000):
        rows = json.loads((folder / f"{s}-candles-{end}.json").read_text())
        data.extend(r[:6] for r in rows)
    f = pd.DataFrame(data, columns=["t", "o", "h", "l", "c", "volume"])
    f.index = pd.to_datetime(f.pop("t").astype("int64"), unit="ms")
    idx = pd.date_range(FIRST, END, freq="15min", inclusive="left")
    f = f.astype(float).reindex(idx)
    if (
        not np.isfinite(f).all().all()
        or (f.l <= 0).any()
        or (f.h < f[["o", "c"]].max(axis=1)).any()
        or (f.l > f[["o", "c"]].min(axis=1)).any()
    ):
        raise ValueError("Missing or invalid candles for " + s)
    return f


if __name__ == "__main__":
    prepare()
