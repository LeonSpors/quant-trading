"""Private, forward-only wallet research and EU spot simulation."""

import hashlib
import json
import queue
import secrets
import socket
import sqlite3
import threading
import time
from collections import Counter, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from smart_feeds import Feed, now, sync
from smart_paper import advance, begin, dump, release, save, setup
from smart_rules import COINS, DAY, WINDOW, choose, consensus, control, position, ranks

DB = "/data/smart.db"
PUBLIC = {}


def fingerprint():
    return hashlib.sha256(
        b"".join(
            Path(__file__).with_name(k + ".py").read_bytes().replace(b"\r\n", b"\n")
            for k in ("smart_rules", "smart_paper", "smart_feeds", "smart", "lab_book")
        )
    ).hexdigest()


def question(data, week):
    stats = [r["delays"][0] for r in data["periods"][0]["rows"]]
    values = " ".join(
        str(i + 1) + "=" + str(c["n"]) + "/" + str(round(c["edge"] * 10000))
        for i, c in enumerate(stats)
        if c["n"]
    )
    if not values:
        return None
    profiles = data.get("traders", [])
    risks = f"{len(profiles)} Profile, {sum(x['limited'] for x in profiles)} begrenzt, {sum(x['lossAdds'] > 0 for x in profiles)} Nachkäufer, {sum(x['leverage'] > 5 for x in profiles)} über 5x"
    prefix = f"Smart Money W{week + 1}. EU Spot 1h. {risks}. Prüfe Risiken, Abhängigkeit, Ausreißer. Gegenargument und Folgeexperiment. 1–4 Rang,5–6 Whale,7 Kontra,8 Flow,9 Liq,10 Regime,11 GMX,12 Lang. Paare/Ø Vorteil in 0,0001 USD ggü. Zufall: "
    while values and len(prefix + values) > 400:
        values = values.rpartition(" ")[0]
    return prefix + values if values else None


def claim(db, d, t):
    if not d or d["gap"] or d["sealed"] or t - d["updated"] > 20000:
        return {}
    age = t - d["start"]
    if not DAY <= age < WINDOW:
        return {}
    week = (age - DAY) // (7 * DAY)
    q = question(d, week)
    if (
        q
        and len(q) <= 400
        and db.execute(
            "INSERT OR IGNORE INTO reviews VALUES(?,?,?,NULL)", (week, t, q)
        ).rowcount
    ):
        return {"week": week, "question": q}
    return {}


class Study:
    def __init__(self, db, feed, t):
        self.db = db
        self.f = feed
        self.s = setup(db, t, fingerprint())
        self.profiles = {
            uid: json.loads(body)
            for uid, body in db.execute(
                "SELECT id,body FROM profiles ORDER BY stamp DESC LIMIT 500"
            )
        }
        self.ids = (
            self.s["frozen"]
            if self.s["frozen"] is not None
            else ranks(self.profiles.values(), t)
        )
        self.states = {}
        self.watch = {}
        self.counts = Counter()
        self.pool = {}
        self.lastSell = {}
        self.recent = deque(maxlen=50)
        self.whales = deque(maxlen=40)
        self.seen = {}
        self.confirmed = {}
        self.probed = {}
        self.latest = {}
        self.published = None
        self.stamp = 0
        self.refresh = 0
        self.changed = True

    def remember(self, uid, at, positions):
        self.states[uid] = (at, {p["coin"]: p["size"] for p in positions}, positions)

    def ingest(self, key, at, d, t):
        if key == "profile":
            uid = d["id"]
            d["received"] = at
            self.profiles[uid] = d
            self.remember(uid, d["stamp"], d["positions"])
            self.db.execute(
                "INSERT OR REPLACE INTO profiles VALUES(?,?,?)",
                (uid, d["stamp"], dump(d)),
            )
            self.db.execute(
                "INSERT OR REPLACE INTO audit VALUES(?,?,?,?,?,?)",
                (at // DAY, uid, at, d["score"], d["grade"], d["net"]),
            )
            if self.s["frozen"] is None:
                self.ids = ranks(self.profiles.values(), t)
            if len(self.profiles) > 500:
                victim = min(
                    (x for x in self.profiles if x not in self.ids),
                    key=lambda x: self.profiles[x]["stamp"],
                )
                self.profiles.pop(victim)
                self.db.execute("DELETE FROM profiles WHERE id=?", (victim,))
            self.refresh = 0
        elif key == "positions":
            uid, state = d
            self.remember(uid, at, [position(x) for x in state["assetPositions"]])
        elif key == "trades":
            for tr in d:
                c = tr["coin"]
                ts = tr["time"]
                tid = tr["tid"]
                if c not in COINS or not 0 <= t - ts <= 15000 or (c, tid) in self.seen:
                    continue
                self.seen[c, tid] = t
                px = float(tr["px"])
                usd = px * float(tr["sz"])
                self.latest[c] = (ts, px)
                for j, address in enumerate(tr["users"]):
                    uid = self.f.uid(address)
                    self.counts[uid] += 1
                    self.watch[uid] = (address, at)
                    if j == 0:
                        self.pool[uid] = {
                            "id": uid,
                            "coin": c,
                            "price": px,
                            "time": ts,
                            "seen": at,
                            "usd": usd,
                        }
                    if j == 1 and usd >= 50000:
                        self.lastSell[uid] = (c, t)
                    if usd >= 100000:
                        self.whales.appendleft(
                            {
                                "id": uid,
                                "coin": c,
                                "time": ts,
                                "price": px,
                                "usd": usd,
                                "side": "Kauf" if j == 0 else "Verkauf",
                            }
                        )
                    if (
                        uid in self.f.follow
                        and t - self.f.last.get("users", 0) < 600000
                    ):
                        continue
                    p = self.profiles.get(uid, {})
                    if (
                        (
                            usd >= 50000
                            or uid in self.ids
                            or (
                                uid in self.s["negative"]
                                if self.s["frozen"] is not None
                                else p.get("grade") == "Minus"
                            )
                        )
                        and t - self.probed.get(uid, 0) > 30000
                        and not self.f.confirm.full()
                    ):
                        self.probed[uid] = t
                        self.f.confirm.put_nowait((uid, address, ts, tid))
        elif key == "fill":
            uid, x = d
            c = x["coin"]
            ts = x["time"]
            ref = (uid, c, x["tid"])
            if ref in self.confirmed or c not in COINS or not 0 <= t - ts <= 15000:
                return
            self.confirmed[ref] = t
            before = float(x["startPosition"])
            qty = float(x["sz"]) * (1 if x["side"] == "B" else -1)
            after = before + qty
            if abs(after) < 1e-10:
                action = "Geschlossen"
            elif before * after <= 0:
                action = "Long" if after > 0 else "Short"
            elif abs(after) < abs(before):
                action = "Reduziert"
            else:
                action = "Mehr Long" if after > 0 else "Mehr Short"
            f = {
                "id": uid,
                "time": ts,
                "seen": at,
                "coin": c,
                "action": action,
                "usd": abs(qty) * float(x["px"]),
                "price": float(x["px"]),
            }
            self.recent.appendleft(f)
            p = self.profiles.get(uid, {})
            if p and p.get("received", p["stamp"]) >= ts:
                return
            if self.s["frozen"] is not None:
                p = dict(
                    p,
                    grade="Minus" if uid in self.s["negative"] else "Fix",
                    hold=4 if uid in self.s["slow"] else 0,
                )
            rotation = (
                uid in self.lastSell
                and self.lastSell[uid][0] != c
                and t - self.lastSell[uid][1] <= 900000
            )
            ctx = (
                self.f.context.get(c, {})
                if 0 <= t - self.f.last.get("context", 0) < 85000
                else {}
            )
            gmx = t - self.f.last.get("gmx", 0) < 90000 and self.f.gmx.get(c, 0) > 0
            votes = consensus(self.ids, self.states, t, c)
            flags = choose(f, self.ids, p, votes, ctx, rotation, gmx)
            for i, yes in enumerate(flags):
                if yes and begin(
                    self.db, self.s, t, i, f, control(self.pool, i, t, uid)
                ):
                    self.changed = True

    def rotate(self, t):
        for v in [self.seen, self.confirmed, self.probed]:
            for k in [k for k, ts in v.items() if t - ts > 90000]:
                v.pop(k)
        self.pool = {k: v for k, v in self.pool.items() if t - v["seen"] <= 60000}
        self.lastSell = {k: v for k, v in self.lastSell.items() if t - v[1] <= 900000}
        self.states = {k: v for k, v in self.states.items() if t - v[0] < DAY}
        self.watch = {
            k: v
            for k, v in self.watch.items()
            if t - v[1] < 1800000 or k in self.profiles
        }
        self.db.executemany(
            "INSERT INTO wallets VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET last=excluded.last,n=n+excluded.n",
            [(k, t, t, n) for k, n in self.counts.items()],
        )
        self.counts.clear()
        if self.s["frozen"] is None:
            self.ids = [
                k
                for k in self.ids
                if k in self.profiles and t - self.profiles[k]["stamp"] <= DAY
            ]
        available = {k: self.watch[k][0] for k in self.ids if k in self.watch}
        self.f.active = available
        self.f.follow = {k: available[k] for k in self.ids[:10] if k in available}
        waiting = [
            k
            for k in self.watch
            if k not in self.profiles or t - self.profiles[k]["stamp"] > 12 * 3600000
        ]
        if waiting:
            uid = min(
                waiting,
                key=lambda k: (
                    k not in self.ids,
                    k in self.profiles,
                    self.watch[k][1],
                    k,
                ),
            )
            self.f.targets = {uid: self.watch[uid][0]}
        else:
            self.f.targets = {}
        self.refresh = t

    def tick(self, t):
        s = self.s
        if t <= s["last"]:
            return
        if t - s["last"] > 5000:
            s["interruptions"] += 1
            for event in s["active"]:
                for pair in event["legs"]:
                    for leg in pair:
                        leg["gap"] = True
        if s["frozen"] is None and t >= s["start"] + WINDOW:
            s["frozen"] = self.ids[:]
            s["negative"] = [
                k for k, p in self.profiles.items() if p["grade"] == "Minus"
            ]
            s["slow"] = [k for k, p in self.profiles.items() if (p["hold"] or 0) >= 4]
            self.changed = True
        for _ in range(500):
            try:
                key, at, d = self.f.events.get_nowait()
            except queue.Empty:
                break
            try:
                self.ingest(key, at, d, t)
            except (TypeError, KeyError, ValueError, ArithmeticError, IndexError):
                self.f.errors["input"] += 1
        if t - self.refresh > 10000:
            self.rotate(t)
        if s["active"]:
            with self.f.lock:
                books = {
                    c: (b, *self.f.spec[c])
                    for c, b in self.f.quotes().items()
                    if c in self.f.spec and t - self.f.last.get("rules", 0) < 7200000
                }
                if advance(self.db, s, t, books, self.latest):
                    self.changed = True
        s["last"] = t
        if self.changed or t - self.stamp >= 5000:
            save(self.db, s)
            self.stamp = t
        if self.changed or not self.published or t - self.published["updated"] > 60000:
            self.published = dict(release(self.db, s, t), updated=t)
            self.changed = False

    def report(self, t):
        s = self.s
        feed = self.f
        sealed = self.published["sealed"]
        with feed.lock:
            coins = [
                c
                for c, b in feed.quotes().items()
                if 0 <= t - b.stamp <= 4000 and c in feed.spec
            ]
        rows = []
        if not sealed:
            order = self.ids + [
                k
                for k in sorted(self.profiles, key=lambda x: -self.profiles[x]["score"])
                if k not in self.ids
            ]
            for k in order[:100]:
                if k not in self.profiles:
                    continue
                p = self.profiles[k]
                row = {
                    a: v
                    for a, v in p.items()
                    if a not in ("daily", "curve", "equity", "positions", "recent")
                }
                last = self.states.get(k, (p["stamp"], {}, p["positions"]))
                row.update(
                    rank=self.ids.index(k) + 1 if k in self.ids else None,
                    asof=last[0],
                    positions=last[2][:12],
                    recent=p["recent"][:6],
                    series=p["equity"][-90:],
                )
                rows.append(row)
        counts = [
            {
                "coin": c,
                "votes": consensus(self.ids, self.states, t, c),
                "gmx": feed.gmx.get(c, 0)
                if t - feed.last.get("gmx", 0) < 90000
                else None,
            }
            for c in COINS
        ]
        reviews = [
            {"stamp": a, "question": b, "receipt": json.loads(r) if r else None}
            for a, b, r in self.db.execute(
                "SELECT stamp,body,receipt FROM reviews ORDER BY stamp DESC"
            )
        ]
        return {
            **self.published,
            "updated": t,
            "start": s["start"],
            "sha": s["sha"],
            "interruptions": s["interruptions"],
            "coins": coins,
            "gap": len(coins) < 6 or t - feed.last.get("trades", 0) > 15000,
            "traders": rows,
            "wallets": self.db.execute("SELECT count(*) FROM wallets").fetchone()[0],
            "profiles": len(self.profiles),
            "open": []
            if sealed
            else [
                {
                    "i": e["i"],
                    "leg": j,
                    "coin": e["source" if j == 0 else "control"]["coin"],
                    "entry": leg["entry"],
                    "price": leg["price"],
                    "qty": leg["qty"],
                }
                for e in s["active"]
                for j, leg in enumerate(e["legs"][0])
                if "entry" in leg and not leg.get("done")
            ],
            "ranked": len(self.ids),
            "watched": len(feed.follow),
            "votes": [] if sealed else counts,
            "events": [] if sealed else list(self.recent),
            "whales": [] if sealed else list(self.whales),
            "reviews": reviews,
            "sources": {
                k: feed.last.get(k)
                for k in (
                    "trades",
                    "users",
                    "profile",
                    "spot",
                    "gmx",
                    "context",
                    "dydx",
                )
            },
            "errors": dict(feed.errors),
            "vault": feed.dy,
        }


class Handler(BaseHTTPRequestHandler):
    def send_json(self, v):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "private, no-store")
        self.end_headers()
        self.wfile.write(dump(v).encode())

    def do_GET(self):
        if self.path != "/smart":
            return self.send_error(404)
        data = PUBLIC
        if not data or abs(time.time() * 1000 - data["updated"]) > 30000:
            return self.send_error(503)
        self.send_json(data)

    def do_POST(self):
        if (
            self.path not in ("/review", "/receipt")
            or self.client_address[0] not in socket.gethostbyname_ex("gateway")[2]
        ):
            return self.send_error(403)
        data = PUBLIC
        db = sqlite3.connect(DB)
        try:
            with db:
                if self.path == "/review":
                    q = claim(db, data, int(time.time() * 1000))
                else:
                    body = json.loads(
                        self.rfile.read(min(65536, int(self.headers["Content-Length"])))
                    )
                    db.execute(
                        "UPDATE reviews SET receipt=? WHERE week=? AND receipt IS NULL",
                        (dump(body["receipt"]), body["week"]),
                    )
                    q = None
        finally:
            db.close()
        self.send_json(q or {})

    def log_message(self, *args):
        pass


def run():
    global PUBLIC
    db = sqlite3.connect(DB)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA synchronous=NORMAL")
    salt = Path("/data/salt")
    if not salt.exists():
        salt.write_bytes(secrets.token_bytes(32))
    sync()
    feed = Feed(salt.read_bytes())
    with db:
        study = Study(db, feed, now())
    feed.start()
    server = ThreadingHTTPServer(("0.0.0.0", 8773), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    while True:
        t = now()
        with db:
            study.tick(t)
        if t - PUBLIC.get("updated", 0) >= 4000:
            PUBLIC = study.report(t)
        time.sleep(0.25)


if __name__ == "__main__":
    run()
