"""Private historical research worker. No broker credentials or order endpoints."""

import datetime as dt
import gzip
import json
import shutil
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import history_wallet as wallet
import numpy as np
import requests
from history_stats import CUT, DAY, H, simulate
from smart_rules import COINS

ROOT = Path("/data")
GIB = 1024**3
START = CUT - 1096 * DAY
EU = int(dt.datetime(2025, 6, 11, tzinfo=dt.UTC).timestamp() * 1000)
DATA = {
    "EU": ("kline?interval=60", 41, H),
    "Linear": ("kline?interval=60", 41, H),
    "Funding": ("funding/history?", 60, 8 * H),
    "Open Interest": ("open-interest?intervalTime=1d", 180, DAY),
    "Long/Short": ("account-ratio?period=1d", 180, DAY),
    "Minute": ("kline?interval=1", 1, 60000),
}
state = {}
lock = threading.Lock()
pace = threading.Lock()
local = threading.local()


def publish(key, **values):
    with lock:
        state[key] = dict(**values, stamp=int(time.time() * 1000))


def write(path, payload):
    raw = json.dumps(payload, allow_nan=False, separators=(",", ":")).encode()
    tmp = path.with_suffix(".partial")
    tmp.write_bytes(gzip.compress(raw, compresslevel=2))
    tmp.replace(path)


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def space():
    free = shutil.disk_usage(ROOT).free
    used = 0
    for p in ROOT.rglob("*"):
        try:
            used += p.stat().st_size
        except FileNotFoundError:
            pass
    publish("disk", free=free, used=used)
    # Reserve headroom for the largest temporary table spill and next day.
    if free < 10 * GIB or used > 10 * GIB:
        raise OSError("reserve")


def request(kind, c, start, end):
    if not hasattr(local, "session"):
        local.session = requests.Session()
    eu = kind in ("EU", "Minute")
    category, domain, suffix = (
        ("spot", "eu", "USDC") if eu else ("linear", "com", "USDT")
    )
    endpoint, _, step = DATA[kind]
    candles = endpoint.startswith("kline")
    limit = 1000 if candles else 200
    params = {"symbol": c + suffix, "category": category, "limit": limit}
    params.update(
        {"start": start, "end": end - 1}
        if candles
        else {"startTime": start, "endTime": end - 1}
    )
    with pace:
        time.sleep(0.2)
    res = local.session.get(
        f"https://api.bybit.{domain}/v5/market/" + endpoint, params=params, timeout=25
    )
    res.raise_for_status()
    data = res.json()
    if data["retCode"]:
        raise ValueError(str(data["retCode"]))
    rows = {}
    raw = data["result"]["list"]
    for row in raw:
        if candles:
            t = int(row[0])
            values = [float(row[i]) for i in (1, 2, 3, 4, 6)]
            o, h, l, x, v = values
            if min(o, x) < l or max(o, x) > h or l <= 0 or v < 0:
                raise ValueError("OHLC")
        else:
            t = int(row.get("timestamp") or row["fundingRateTimestamp"])
            values = [
                float(
                    row[
                        {
                            "Funding": "fundingRate",
                            "Open Interest": "openInterest",
                            "Long/Short": "buyRatio",
                        }[kind]
                    ]
                )
            ]
        if start <= t < end:
            if t % min(step, H) or t in rows or not all(np.isfinite(values)):
                raise ValueError("grid")
            rows[t] = [t, *values]
    if len(raw) == limit and rows and min(rows) > start:
        return request(kind, c, start, min(rows)) + sorted(rows.values())
    return sorted(rows.values())


def cached(kind, c, a, b):
    folder = ROOT / kind.replace("/", "-")
    folder.mkdir(exist_ok=True)
    file = folder / f"{c}-{a}-{b}.gz"
    if file.exists():
        return read(file)
    for i in range(4):
        try:
            if kind == "Minute":
                result = request(kind, c, a, a + 720 * 60000) + request(
                    kind, c, a + 720 * 60000, b
                )
            else:
                result = request(kind, c, a, b)
            write(file, result)
            return result
        except (ValueError, requests.RequestException, KeyError):
            if i == 3:
                raise
            time.sleep(2**i)


def market(kind, start, end):
    _, chunk, step = DATA[kind]
    out = np.full(
        ((end - start) // H, len(COINS), 5 if kind in ("EU", "Linear") else 1), np.nan
    )
    quality = []
    for i, c in enumerate(COINS):
        space()
        for a in range(start, end, chunk * DAY):
            publish(
                "importing",
                kind=kind,
                coin=c,
                at=a,
                done=len(quality),
                quality=quality.copy(),
            )
            rows = cached(kind, c, a, min(a + chunk * DAY, end))
            if rows:
                arr = np.array(rows)
                out[((arr[:, 0] - start) // H).astype(int), i] = arr[:, 1:]
        valid = np.flatnonzero(np.isfinite(out[:, i, 0]))
        if not len(valid):
            raise ValueError("no bars " + kind + c)
        first = start + int(valid[0]) * H
        expected = np.arange(valid[0], len(out), step // H)
        quality.append(
            {
                "kind": kind,
                "coin": c,
                "first": first,
                "last": start + int(valid[-1]) * H,
                "count": len(valid),
                "gaps": int(np.isnan(out[expected, i, 0]).sum()),
            }
        )
    publish(kind, quality=quality)
    return out


def markets():
    path = ROOT / "base-v2.gz"
    if path.exists():
        with lock:
            state.update(read(path))
    else:
        eu = market("EU", EU, CUT)
        rows = simulate(EU, eu)
        publish("results", rows=rows)
        linear = market("Linear", START, CUT)
        funding = market("Funding", START, CUT)
        rows = rows + simulate(START, linear, funding[:, :, 0])
        publish("results", rows=rows)
        for k in ("Open Interest", "Long/Short"):
            market(k, START, CUT)
        write(path, {k: state[k] for k in [*list(DATA)[:-1], "results"]})
    end = int(time.time() * 1000) // DAY * DAY
    # Keep the forward set independent from the historical splits.
    for a in range(CUT, end, DAY):
        for kind in list(DATA)[:-1]:
            for c in COINS:
                cached(kind, c, a, a + DAY)
    publish("importing", kind="Archiv", at=end, done=8)


def wallets():
    path = ROOT / "day.parquet"
    with wallet.connect(ROOT) as db:
        days = [
            json.loads(r[0])
            for r in db.execute("select payload from replay order by day").fetchall()
        ]

        def update(status):
            publish(
                "wallet",
                days=len(days),
                stage=next((x for x in (7, 30, 90, 365) if x > len(days)), 365),
                rows=wallet.summarize(days) if days else [],
                latest=days[-1] if days else {},
                fills=sum(x["fills"] for x in days),
                gaps=sum(x["gaps"] for x in days),
                status=status,
            )

        update("Manifest")
        if len(days) == 365:
            update("Fertig")
            return
        for row in wallet.manifest()[len(days) :]:
            start = time.monotonic()
            day = wallet.FIRST + len(days) * DAY
            if not row["path"].endswith(
                str(dt.datetime.fromtimestamp(day / 1000, dt.UTC).date()) + ".parquet"
            ):
                raise ValueError("sequence")
            path.unlink(missing_ok=True)
            space()
            update("Bybit EU · GMX")
            bars = {
                c: {
                    t // 60000: (o, v)
                    for t, o, h, l, x, v in cached("Minute", c, day, day + DAY)
                }
                for c in COINS
            }
            if not any(bars.values()):
                raise ValueError("no minutes")
            gmx = wallet.confirmation(day)
            update("Download")
            wallet.download(row, path, space)
            space()
            update("Replay")
            ids, profiles = wallet.rank(db, day)
            ctx, n = wallet.prepare(db, path, day, ids, profiles)
            result = wallet.replay(db, day, ctx, ids, profiles, bars, gmx)
            result.update(
                day=day,
                fills=n,
                gaps=sum(1440 - len(b) for b in bars.values()),
                seconds=round(time.monotonic() - start),
                gmx=sum(map(len, gmx.values())),
            )
            db.execute("begin")
            wallet.save_scores(db, day)
            db.execute("insert into replay values (?,?)", [day, json.dumps(result)])
            db.execute("commit")
            days.append(result)
            path.unlink()
            update("Fertig" if len(days) == 365 else "Gespeichert")
            time.sleep(2)


def worker(key, job):
    while True:
        try:
            publish(key, error=None)
            space()
            job()
            time.sleep(3600 if job == markets else 86400)
        except Exception as e:  # noqa: BLE001 - isolate long-running import jobs
            traceback.print_exc()
            publish(key, error=type(e).__name__)
            time.sleep(180)


class Handler(BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True

    def do_GET(self):
        if self.path == "/health":
            raw = b'{"ok":true}'
        elif self.path == "/backtest":
            with lock:
                raw = json.dumps(state, allow_nan=False, separators=(",", ":")).encode()
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    for key, job in [("marketJob", markets), ("walletJob", wallets)]:
        threading.Thread(target=worker, args=(key, job), daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", 8774), Handler).serve_forever()
