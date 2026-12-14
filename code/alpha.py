"""Isolated observer. All upstream HTTP requests are reads."""

import argparse
import asyncio
import json
import logging
import sqlite3
import time
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import mean
from threading import Thread
from urllib.request import urlopen

from alpha_feeds import FEEDS, Tape, agreement, listen, now_ms
from alpha_observer import after_exit, audit, blank, monthly, update
from alpha_study import (
    COOLDOWN,
    FOLLOW,
    HORIZONS,
    LOCK,
    MONTH,
    NAMES,
    PRIMARY,
    TRAIN,
    VERSION,
    advance,
    create,
    daily_uncertainty,
    empty,
    phase,
    predict,
    signals,
    summarize,
    train,
)
from lab_signals import DAY, SYMBOLS

LOG = logging.getLogger(__name__)
URLS = {"lab": "http://lab:8766/state", "market": "http://market:8767/market"}
EMBARGO = 30 * 60000


def dump(o):
    return json.dumps(o, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def fetch(source):
    with urlopen(URLS[source], timeout=4) as response:
        return json.load(response)


def fit(path, end):
    with closing(sqlite3.connect(path)) as db:
        rows = [
            (json.loads(x), int(y > 0))
            for x, y in db.execute(
                "SELECT x,net FROM observations WHERE t<? AND net IS NOT NULL AND version=? ORDER BY t,name,symbol LIMIT 50000",
                (end - EMBARGO, VERSION),
            )
        ]
    if len(rows) < 300 or min(sum(y == k for _, y in rows) for k in (0, 1)) < 30:
        return None, len(rows)
    return train(rows), len(rows)


class Research:
    def __init__(self, path, t):
        self.path = path
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS checkpoint(id INTEGER PRIMARY KEY,payload TEXT);
        CREATE TABLE IF NOT EXISTS observations(version TEXT,t INTEGER,name TEXT,symbol TEXT,x TEXT,net REAL,payload TEXT,PRIMARY KEY(version,t,name,symbol));
        CREATE TABLE IF NOT EXISTS marks(account TEXT,minute INTEGER,net REAL,PRIMARY KEY(account,minute));
        CREATE INDEX IF NOT EXISTS by_time ON marks(minute);
        CREATE TABLE IF NOT EXISTS venues(t INTEGER PRIMARY KEY,payload TEXT);
        """)
        found = self.db.execute("SELECT payload FROM checkpoint WHERE id=1").fetchone()
        self.state = (
            json.loads(found[0])
            if found
            else {
                "version": VERSION,
                "start": t,
                "pending": [],
                "seen": {},
                "count": 0,
                "missing": 0,
                "obs": blank(),
                "summaries": {p: empty() for p in ("training", "blind", "forward")},
                "blocks": {},
                "last": 0,
                "gaps": 0,
                "accounts": [],
                "recent": [],
            }
        )
        if self.state["version"] != VERSION:
            raise ValueError("Study version mismatch")
        self.picks = []
        self.picked = 0
        self.pool = ThreadPoolExecutor(1)
        self.task = None
        self.models = None
        self.ml = "Sammelphase"
        self.pathways = defaultdict(lambda: deque(maxlen=150))
        self.view = dump({"updated": 0, "markets": 0}).encode()
        self.lastsave = 0
        self.lastminute = -1
        self.completed = []
        self.training = 0
        self.nextfit = 0

    def model_step(self, t):
        end = self.state["start"] + TRAIN
        if t < end:
            return
        if self.task and self.task.done():
            try:
                self.models, self.training = self.task.result()
                self.ml = "Eingefroren" if self.models else "Zu wenig Trainingsdaten"
            except Exception:
                LOG.exception("Training failed")
                self.ml = "Training fehlgeschlagen"
                self.nextfit = t + 60000
            self.task = None
        if (
            self.task is None
            and self.models is None
            and self.ml != "Zu wenig Trainingsdaten"
            and t >= self.nextfit
        ):
            self.task = self.pool.submit(fit, self.path, end)
            self.ml = "Training"

    def resolve(self, event):
        st = self.state
        period = phase(event["t"], st["start"])
        summary = st["summaries"][period]
        summarize(summary, event)
        h = str(PRIMARY)
        result = event["signal"].get("labels", {}).get(h)
        control = event["random"].get("labels", {}).get(h)
        if not result or not control:
            st["missing"] += 1
        else:
            day = event["t"] // DAY
            block = st["blocks"].setdefault(f"{period}|{event['name']}|{day}", [0, 0.0])
            block[0] += 1
            block[1] += result["net"] - control["net"]
        self.completed.append(
            (
                VERSION,
                event["t"],
                event["name"],
                event["symbol"],
                dump(event["x"]),
                result["net"] if result else None,
                dump(event),
            )
        )

    def step(self, t, frames, venues):
        st = self.state
        self.model_step(t)
        if st["last"] and t - st["last"] > 2500:
            st["gaps"] += 1
            self.pathways.clear()
        st["last"] = t
        for s, q in frames.items():
            history = self.pathways[s]
            if history and t - history[-1][0] > 2500:
                history.clear()
            history.append((t, q["mid"], q["oi"]))
        after_exit(st["obs"], t, self.pathways)
        pending = []
        for e in st["pending"]:
            for key in ("signal", "random"):
                advance(e[key], t, frames.get(e["symbol"]), e["side"])
            if e["signal"].get("done") and e["random"].get("done"):
                self.resolve(e)
            else:
                pending.append(e)
        st["pending"] = pending
        external = agreement(venues)
        # Do not let training outcomes overlap the untouched interval.
        training_boundary = st["start"] + TRAIN
        embargo = training_boundary - EMBARGO <= t < training_boundary
        if "BTCUSDT" in frames and not embargo:
            ref = list(self.pathways["BTCUSDT"])[-61:]
            for s, q in frames.items():
                hist = list(self.pathways[s])[-61:]
                for name, side, features, groups in signals(
                    t,
                    s,
                    q,
                    hist,
                    ref,
                    external,
                    self.picks if 0 <= t - self.picked <= 10000 else [],
                ):
                    key = s + "|" + name
                    if t - st["seen"].get(key, -COOLDOWN) < COOLDOWN:
                        continue
                    st["seen"][key] = t
                    pred = predict(self.models, features)
                    e = create(t, s, name, side, features, groups, pred)
                    e["venues"] = venues if external else {}
                    e["stamp"] = q["stamp"]
                    pending.append(e)
                    st["count"] += 1
                    st["recent"].append(
                        {"t": t, "symbol": s, "name": name, "side": side, "pred": pred}
                    )
                    del st["recent"][:-12]
        if t - self.lastsave >= 5000:
            self.save(t, frames, venues)

    def save(self, t, frames, venues):
        st = self.state
        minute = t // 60000
        with self.db:
            if self.lastminute != minute:
                st["accounts"] = monthly(self.db, st["obs"], t)
                self.db.execute("DELETE FROM venues WHERE t<?", (t - 30 * DAY,))
                # Keep the locked training sample. Expire later raw events after 60 days.
                self.db.execute(
                    "DELETE FROM observations WHERE version=? AND t>=? AND t<?",
                    (VERSION, st["start"] + TRAIN, t - 60 * DAY),
                )
            self.db.execute(
                "INSERT OR REPLACE INTO venues VALUES(?,?)", (t, dump(venues))
            )
            self.db.executemany(
                "INSERT INTO observations VALUES(?,?,?,?,?,?,?)", self.completed
            )
            self.db.execute(
                "INSERT OR REPLACE INTO checkpoint VALUES(1,?)", (dump(st),)
            )
        self.completed.clear()
        self.lastsave = t
        self.lastminute = minute
        self.view = dump(self.public(t, frames, venues)).encode()

    def public(self, t, frames, venues):
        st = self.state
        # The final random control can start five minutes after the signal.
        unlocked = t >= st["start"] + LOCK + EMBARGO
        visible = ["training"] + (["blind", "forward"] if unlocked else [])
        summaries = {p: json.loads(dump(st["summaries"][p])) for p in visible}
        for e in st["pending"]:
            if phase(e["t"], st["start"]) == "training":
                summarize(summaries["training"], e)
        for period, summary in summaries.items():
            for name in NAMES:
                values = [
                    v[1] / v[0]
                    for k, v in st["blocks"].items()
                    if k.startswith(period + "|" + name + "|")
                    and int(k.split("|")[-1]) < t // DAY
                ]
                stats = summary["signals"].get(name + "|" + str(PRIMARY))
                if stats:
                    stats.update(
                        days=len(values),
                        edge=mean(values) if values else None,
                        margin=daily_uncertainty(values),
                    )
        obs = st["obs"]
        return {
            "version": VERSION,
            "updated": t,
            "start": st["start"],
            "trainEnd": st["start"] + TRAIN,
            "unlock": st["start"] + LOCK + EMBARGO,
            "phase": phase(t, st["start"]),
            "target": MONTH,
            "markets": len(frames),
            "venues": venues,
            "cross": agreement(venues),
            "names": NAMES,
            "follow": FOLLOW,
            "horizons": HORIZONS,
            "primary": PRIMARY,
            "events": st["count"],
            "missing": st["missing"],
            "pending": len(st["pending"]),
            "gaps": st["gaps"],
            "recent": st["recent"],
            "results": summaries,
            "ml": self.ml,
            "training": self.training,
            "accounts": st["accounts"],
            "sources": obs["updated"],
            "positions": len(obs["open"]),
            "incomplete": obs["incomplete"],
            "audit": audit(obs),
            "lastExits": (obs["closed"] + obs["after"])[-15:],
        }


async def poll(study, source, universe):
    while True:
        try:
            payload = await asyncio.to_thread(fetch, source)
            data = payload["state"] if source == "market" else payload
            if (
                payload.get("online", data.get("connected", False))
                and abs(now_ms() - data["updated"]) < 20000
            ):
                if source == "market":
                    study.picks = data.get("picks", [])
                    study.picked = data["updated"]
                update(study.state["obs"], source, payload, study.pathways)
                if source == "market" and len(payload.get("symbols", [])) >= 20:
                    universe[:] = payload["symbols"]
        except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
            LOG.warning("Source %s unavailable (%s)", source, type(exc).__name__)
        await asyncio.sleep(4)


async def bybit(tape, universe, study):
    while True:
        if not universe:
            await asyncio.sleep(2)
            continue
        selected = set(universe) | set(SYMBOLS)
        selected.update(x["symbol"] for x in study.state["pending"])
        selected.update(x["symbol"] for x in study.state["obs"]["open"].values())
        task = asyncio.create_task(listen(tape, "Bybit", sorted(selected)))
        try:
            while not task.done():
                await asyncio.sleep(30)
                if set(universe) - selected:
                    break
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


async def sample(tape, study):
    while True:
        await asyncio.sleep(max(0.01, 1 - time.time() % 1))
        t = now_ms()
        study.step(t, tape.frame(t), tape.snapshot(t))


def dashboard(study):
    page = Path(__file__).with_name("alpha.html").read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ("/alpha", "/alpha.html"):
                return self.send_error(404)
            html = self.path.endswith(".html")
            data = page if html else study.view
            self.send_response(200)
            self.send_header(
                "Content-Type",
                ("text/html" if html else "application/json") + "; charset=utf-8",
            )
            self.send_header("Cache-Control", "private, no-store")
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    return Handler


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--db", type=Path, default=Path(f"/data/alpha-v{VERSION}.sqlite")
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    study = Research(args.db, now_ms())
    tape = Tape()
    universe = []
    with ThreadingHTTPServer(("0.0.0.0", 8768), dashboard(study)) as http:
        Thread(target=http.serve_forever, daemon=True).start()
        await asyncio.gather(
            sample(tape, study),
            bybit(tape, universe, study),
            *(listen(tape, k) for k in FEEDS),
            *(poll(study, k, universe) for k in URLS),
        )


if __name__ == "__main__":
    asyncio.run(main())
