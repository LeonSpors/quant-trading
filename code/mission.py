"""Private phase nine observer. No upstream writes or shared mounts."""

import json
import logging
import os
import shutil
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from lab_signals import DAY, SYMBOLS
from mission_books import MONTHLY, accounts, update, weights
from mission_feed import Execution, Feed, now
from mission_sources import collect, get
from mission_stats import GOAL, study

REPORT = b"{}"
HOUR = DAY // 24


def visible(alpha):
    return {
        k: alpha[k]
        for k in ("start", "updated", "unlock", "phase", "markets", "events", "gaps")
    }


def advance(d, t, values, ok):
    hour = t // HOUR
    elapsed = t - d.get("last", t)
    if not ok or elapsed > 60000:
        if not d.get("gap"):
            d["outage"] = d.get("last", t)
            if "last" in d:
                d["gaps"] += 1
        d["gap"] = True
        d["pending"] = None
        d.pop("signal", None)
        d["last"] = t
        return
    if t - d.pop("outage", t) > 60000:
        d["hours"] = []
        d["days"] = []
    d["gap"] = False
    if hour != d.get("hour"):
        d["hour"] = hour
        if t % HOUR >= 60000 and hour % 24 == 0:
            d["days"] = []
        if t % HOUR < 60000:
            d["hours"] = (d["hours"] + [values])[-169:]
            if hour % 24 == 0:
                d["days"] = (d["days"] + [[a["net"] for a in d["books"]]])[-366:]
                if len(d["days"]) >= 2:
                    samples = d.setdefault("daily", [])
                    samples.append([hour // 24, d["days"][-2], d["days"][-1]])
                    d["daily"] = samples[-365:]
                    d["stats"] = study(d["daily"])
    d["last"] = t


def observe(d, feed, execution):
    lab = get("http://lab:8766/state")
    market = get("http://market:8767/market")
    m = market["state"]
    try:
        alpha = visible(get("http://alpha:8768/alpha"))
    except (OSError, ValueError, KeyError):
        alpha = None
    t = now()
    legs = [{x["symbol"]: x["qty"]} if x["qty"] else {} for x in lab["accounts"]] + [
        {s: v["q"] for s, v in x["legs"].items() if v["q"]} for x in m["accounts"][:6]
    ]
    sources = lab["accounts"] + m["accounts"][:6]
    held = {s for a in d["books"] for s in a["positions"]}
    needed = held.union(*legs)
    if d.get("pending"):
        needed.update(set().union(*d["pending"]["legs"]))
    feed.symbols = set(market["symbols"]) | set(SYMBOLS) | needed
    with feed.lock:
        quotes = feed.quotes(t)
        execution.observe(feed, d, t, lab, m)
        latency = sorted(x[-1][1] for x in feed.depth.values() if x)
    fresh = (
        lab["connected"]
        and market["online"]
        and t - min(lab["updated"], m["updated"]) < 20000
    )
    ok = fresh and needed <= quotes.keys() and len(quotes) >= 20 and len(legs) == 16
    if d.get("pending") and t - d["pending"]["time"] > 15000:
        ok = False
    advance(d, t, [a["net"] for a in sources], ok)
    if ok:
        pending = d["pending"]
        if pending and all(
            quotes[s]["ts"] > pending["time"] for s in held.union(*pending["legs"])
        ):
            for a, w in zip(d["books"], pending["weights"]):
                update(a, t, d["start"], quotes, feed.spec, (w, pending["legs"]))
            d["pending"] = None
        else:
            for a in d["books"]:
                update(a, t, d["start"], quotes, feed.spec)
        signal = [legs, m["regime"], t // HOUR]
        if signal != d.get("signal") and not d["pending"]:
            d["pending"] = {
                "legs": legs,
                "time": t,
                "weights": [w.tolist() for w in weights(16, d["hours"], m["regime"])],
            }
            d["signal"] = signal
    if any(a["liquidated"] for a in d["books"]):
        for i, a in enumerate(d["books"]):
            if a["liquidated"] and i < len(d["stats"]):
                d["stats"][i] = {"status": "Liquidiert"}
    d["phases"] = [
        {
            "id": 6,
            "updated": lab["updated"],
            "count": len(lab["accounts"]),
            "online": lab["connected"],
            "regime": lab["regime"],
        },
        {
            "id": 7,
            "updated": m["updated"],
            "count": len(market["symbols"]),
            "online": market["online"],
            "regime": m["regime"],
            "raw": market["raw"],
        },
        alpha,
    ]
    d["feed"] = {
        "symbols": len(feed.symbols),
        "quotes": len(quotes),
        "contracts": len(feed.symbols & feed.spec.keys()),
        "missing": sorted(needed - quotes.keys()),
        "lag": latency[len(latency) // 2] if latency else None,
    }
    d["updated"] = t


def serve():
    global REPORT
    db = sqlite3.connect("/data/mission.db")
    db.execute(
        "create table if not exists checkpoint(id integer primary key,data text)"
    )
    db.execute(
        "create table if not exists samples(minute integer primary key,data text)"
    )
    row = db.execute("select data from checkpoint where id=1").fetchone()
    d = (
        json.loads(row[0])
        if row
        else {
            "start": now(),
            "books": accounts(),
            "days": [],
            "hours": [],
            "stats": [],
            "gaps": 0,
            "context": {},
            "crises": {},
            "pending": None,
            "monthly": MONTHLY,
        }
    )
    if d["monthly"] != MONTHLY:
        raise ValueError("Expense change requires fresh volume")
    d["estimated"] = not bool(os.getenv("MONTHLY_USD"))
    d["goal"] = GOAL
    d["pending"] = None
    d.pop("signal", None)
    feed = Feed()
    execution = Execution()
    execution.cutoff = d.get("updated", d["start"]) - 2500
    cache = {k: d[k] for k in ("context", "crises")}
    for target, args in [(feed.run, ()), (feed.rules, ()), (collect, (cache,))]:
        threading.Thread(target=target, args=args, daemon=True).start()
    minute = -1
    while True:
        try:
            observe(d, feed, execution)
            d.update(
                complete=len(d.get("daily", [])),
                hoursReady=max(0, len(d["hours"]) - 1),
                free=shutil.disk_usage("/data").free,
                cpu=round(time.process_time(), 2),
                storage=Path("/data/mission.db").stat().st_size,
            )
            for i, a in enumerate(d["books"]):
                a["month"] = (
                    d["days"][-1][i] / d["days"][-31][i] - 1
                    if len(d["days"]) >= 31 and d["days"][-31][i]
                    else None
                )
            data = json.dumps(d, allow_nan=False)
            with db:
                db.execute("insert or replace into checkpoint values(1,?)", (data,))
                if minute != d["updated"] // 60000:
                    minute = d["updated"] // 60000
                    db.execute(
                        "insert or replace into samples values(?,?)",
                        (
                            minute,
                            json.dumps(
                                {
                                    k: d[k]
                                    for k in (
                                        "updated",
                                        "books",
                                        "context",
                                        "execution",
                                        "gap",
                                        "feed",
                                    )
                                }
                            ),
                        ),
                    )
                    db.execute(
                        "delete from samples where minute<?", (minute - 90 * 1440,)
                    )
            REPORT = json.dumps(
                {
                    k: v
                    for k, v in d.items()
                    if k not in ("daily", "hours", "days", "pending", "signal")
                },
                allow_nan=False,
            ).encode()
        except Exception:
            logging.getLogger(__name__).exception("Incomplete observation")
        time.sleep(3)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/mission", "/mission.html", "/"):
            return self.send_error(404)
        api = self.path == "/mission"
        body = REPORT if api else Path("mission.html").read_bytes()
        self.send_response(200)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.send_header(
            "Content-Type",
            ("application/json" if api else "text/html") + "; charset=utf-8",
        )
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8769), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    serve()
