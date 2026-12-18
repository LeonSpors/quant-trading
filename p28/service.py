"""One chronological writer. No private accounts, wallet keys or order routes."""

from concurrent.futures import ThreadPoolExecutor
import json
import sqlite3
import time
from pathlib import Path
from threading import Lock, Thread
from http.server import ThreadingHTTPServer

from p27.accounts import valid
from p27.core import market
from p27.service import Handler, clock
from . import feeds
from .books import books, offer, step
from .feeds import VENUES, MIN, DAY


def attempt(fn, *args):
    try:
        return fn(*args)
    except Exception as e:
        print(fn.__name__, type(e).__name__, flush=True)
        return None


def ingest(s, events):
    for t, tid, alias, coin, direction, eligible, crossing in sorted(events):
        index = alias + "/" + coin
        prior = s["waiting"].get(index)
        if prior and (crossing or prior["direction"] != direction):
            del s["waiting"][index]
        for a in s["books"]:
            pending = a["pending"]
            if (
                pending
                and pending["alias"] == alias
                and pending["coin"] == coin
                and (crossing or pending["direction"] != direction)
            ):
                a["pending"] = None
        if direction and crossing:
            s["signals"] += 1
            s["waiting"][index] = dict(
                stamp=t, alias=alias, coin=coin, direction=direction, eligible=eligible
            )


def ready(s, now, confirm):
    if s["partial"] or now >= s["until"]:
        return
    for key, item in sorted(list(s["waiting"].items()), key=lambda x: x[1]["stamp"]):
        end = (item["stamp"] // MIN + 6) * MIN
        if now > end + 2 * MIN:
            s["expired"] += 1
            del s["waiting"][key]
        elif now >= end and s["cursor"] >= end:
            ok = attempt(confirm, item)
            if ok is None:
                continue
            del s["waiting"][key]
            if clock() > end + 2 * MIN:
                s["expired"] += 1
                continue
            if ok:
                s["confirmed"] += 1
                at = clock()
                for a in s["books"]:
                    offer(a, item, at)
            s["recent"] = [dict(item, confirmed=ok)] + s["recent"][:19]


def scan(s, people, executor):
    end = (clock() - 5000) // MIN * MIN
    start = s["cursor"]
    if end <= start or end >= s["until"]:
        return
    if end - start > 10 * MIN:
        start = end - MIN
        s["missing"] += (start - s["cursor"]) // MIN
        s["waiting"].clear()
        s["cursor"] = start
    jobs = [executor.submit(attempt, feeds.changes, p, start, end) for p in people]
    results = [j.result() for j in jobs]
    if None in results:
        s["partial"] = True
        return
    s["partial"] = False
    ingest(s, [e for batch in results for e in batch])
    s["cursor"] = end
    s["scans"] += 1
    return [e for batch in results for e in batch]


def process(s, key, q, now, rate_cache):
    venue, c = key.split("/")
    spec = s["specs"][key]
    history = s["history"].setdefault(key, [])
    frame = market(history, q, now)
    if frame[0]:
        s["gaps"] += 1
    s["quotes"][key] = q
    events = []
    for a in s["books"]:
        if a["venue"] != venue:
            continue
        pos = a["position"]
        if (
            pos
            and pos["coin"] == c
            and pos["due"] <= q[0]
            and pos["due"] not in rate_cache
        ):
            rate = attempt(feeds.funding, key, pos["due"])
            if rate is not None:
                rate_cache[pos["due"]] = rate
        event = step(a, c, frame, q[0], spec, rate_cache)
        if event:
            events.append(event)
    return events


class Observer:
    def __init__(self, path, watch):
        self.lock = Lock()
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        pragma journal_mode=WAL;
        pragma synchronous=FULL;
        create table if not exists checkpoint(id integer primary key,body text);
        create table if not exists log(seq integer primary key,stamp integer,body text);
        """)
        row = self.db.execute("select body from checkpoint where id=1").fetchone()
        now = clock()
        self.people = watch["people"]
        aliases = [p["alias"] for p in self.people]
        valid(watch["cutoff"] < now and len(set(aliases)) == 24)
        self.s = (
            json.loads(row[0])
            if row
            else dict(
                start=now,
                until=now + 30 * DAY,
                cutoff=watch["cutoff"],
                aliases=aliases,
                eligible=sum(p["eligible"] for p in self.people),
                cursor=(now // MIN + 1) * MIN,
                signals=0,
                scans=0,
                confirmed=0,
                missing=0,
                expired=0,
                waiting={},
                recent=[],
                books=books(),
                history={},
                quotes={},
                gaps=0,
                trades=[],
                partial=False,
                specs={},
                rates={},
            )
        )
        valid(self.s["aliases"] == aliases and self.s["cutoff"] == watch["cutoff"])
        self.save([])

    def save(self, changes):
        s = self.s
        s["updated"] = clock()
        body = json.dumps(s, allow_nan=False)
        with self.db:
            self.db.execute("insert or replace into checkpoint values(1,?)", (body,))
            if changes:
                self.db.execute(
                    "insert into log(stamp,body) values(?,?)",
                    (s["updated"], json.dumps(changes)),
                )
        with self.lock:
            self.public = {
                k: s[k]
                for k in (
                    "start",
                    "until",
                    "updated",
                    "cutoff",
                    "cursor",
                    "eligible",
                    "signals",
                    "scans",
                    "confirmed",
                    "expired",
                    "missing",
                    "partial",
                    "recent",
                    "gaps",
                    "trades",
                    "quotes",
                    "books",
                )
            }
            self.public = json.loads(
                json.dumps(
                    dict(
                        self.public,
                        paper=True,
                        pool=len(self.people),
                        waiting=len(s["waiting"]),
                    )
                )
            )

    def view(self):
        with self.lock:
            return self.public

    def change(self, cmd):
        raise ValueError()

    def run(self):
        s = self.s
        check = scan_at = 0
        with ThreadPoolExecutor(max_workers=5) as pool:
            while True:
                begin = time.monotonic()
                if begin >= check:
                    specs = attempt(feeds.instruments)
                    if not specs:
                        time.sleep(10)
                        continue
                    s["specs"] = specs
                    check = begin + 3600
                changes = []
                if begin >= scan_at and clock() < s["until"]:
                    scan_at = begin + 30
                    observed = scan(s, self.people, pool)
                    ready(s, clock(), feeds.confirm)
                    changes.append(
                        dict(
                            cursor=s["cursor"],
                            observed=observed,
                            signals=s["signals"],
                            recent=s["recent"][:1],
                        )
                    )
                active = {v + "/BTC" for v in VENUES}
                for a in s["books"]:
                    if a["pending"] and clock() - a["pending"]["at"] > 30000:
                        a.update(
                            pending=None,
                            missed=a["missed"] + 1,
                            reason="Signal abgelaufen",
                        )
                    target = a["position"] or a["pending"]
                    if target:
                        active.add(a["venue"] + "/" + target["coin"])
                for key in set(s["history"]) - active:
                    del s["history"][key]
                jobs = {k: pool.submit(attempt, feeds.quote, k) for k in sorted(active)}
                for k, job in jobs.items():
                    q = job.result()
                    if not q:
                        continue
                    lead = q[0] - clock()
                    if 0 < lead <= 2000:
                        time.sleep(lead / 1000)
                    rates = {int(t): r for t, r in s["rates"].get(k, {}).items()}
                    try:
                        events = process(s, k, q, clock(), rates)
                    except ValueError:
                        print("Invalid observation", k, flush=True)
                        continue
                    s["rates"][k] = rates
                    s["trades"] = (events + s["trades"])[:100]
                    changes.append(dict(key=k, quote=q, events=events, rates=rates))
                self.save(changes)
                time.sleep(max(0.5, 8 - (time.monotonic() - begin)))


if __name__ == "__main__":
    import fcntl

    guard = open("/data/writer.lock", "a")
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
    engine = Observer(
        "/data/follow.sqlite", json.loads(Path("/watch/watch.json").read_bytes())
    )
    server = ThreadingHTTPServer(("0.0.0.0", 8790), Handler)
    server.engine = engine
    Thread(target=server.serve_forever, daemon=True).start()
    engine.run()
