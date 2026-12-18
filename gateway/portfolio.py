"""Forward-only paper portfolios. No credentials, account signing or order endpoint."""

import copy
import json
import os
import shutil
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as D
from http.client import HTTPConnection
from threading import Lock

from p27 import core
from p27.accounts import valid
from p28 import feeds
from p28.books import RULES, TECH, offer, step, mark

if __package__:
    from . import following as flow
    from . import readiness as rd
    from .plans import configure, clock, signals
else:
    import following as flow
    import readiness as rd
    from plans import configure, clock, signals

DAY = 86400000
MODES = RULES + ("Spot Trend", "Spot Ausbruch")
RANGES = {
    "size": (1, 50),
    "risk": (1, 5),
    "day": (1, 10),
    "week": (1, 15),
    "dd": (1, 19),
    "count": (1, 3),
}
DEFAULT = dict(size=20, risk=1, day=3, week=6, dd=12, count=3)
REGIONS = {
    "usdt": "Bybit",
    "global": "Bybit",
    "hl": "Hyperliquid",
    "hlsub": "Hyperliquid",
}


def ledger(region, cap, mode):
    spot = mode.startswith("Spot ")
    if spot:
        a = core.initial(REGIONS[region], cap)
        a.update(mode=mode[5:], funding="0", closed=0, position=None, stamp=0, missed=0)
    else:
        a = configure(
            region,
            None,
            dict(
                action="plan",
                venue=region,
                revision="",
                mode=mode,
                capital=cap,
                budget=100,
                limit=12,
                paused=False,
            ),
        )
    a.update(
        pair="BybitUSDT" if region == "usdt" else a["venue"],
        label=mode,
        spot=spot,
        peak=str(cap),
        wins=0,
        profits=0,
        best=0,
        losses=0,
    )
    return a


def portfolio(region, cap):
    rules = ["Wallet", "Trend", "Ausbruch"]
    return dict(
        id=region + "-" + str(cap),
        region=region,
        currency="USDT" if region == "usdt" else "USDC",
        venue=REGIONS[region],
        capital=cap,
        revision=1,
        controls=DEFAULT.copy(),
        alloc=[40, 30, 30],
        halt=False,
        reason="",
        peak=cap,
        dd=0,
        maxDD=0,
        equity=cap,
        series=[],
        legs=[ledger(region, cap * p // 100, m) for m, p in zip(rules, [40, 30, 30])],
        bench=[ledger(region, cap, m) for m in MODES],
        events=[],
        started=clock(),
    )


def position(a):
    return bool(D(a["qty"])) if a["spot"] else bool(a["position"])


def pending_off(a):
    if not a["spot"]:
        a["pending"] = None
    elif a["pending"] == "buy":
        a["pending"] = ""


def stop(a, now):
    pending_off(a)
    if a["spot"] and position(a) and not a["pending"]:
        a.update(pending="sell", signal=now)
    elif a["position"]:
        a["position"].setdefault("exit", now)


def risk(p, now):
    equity = float(sum(D(a["equity"]) for a in p["legs"]))
    c = p["controls"]
    day = now // DAY
    for label, key in [("day", day), ("week", (day + 3) // 7)]:
        if p.get(label + "Key") != key:
            p[label + "Key"] = key
            p[label + "Base"] = p["equity"]
        base = p[label + "Base"]
        p[label + "Net"] = equity - base
        if equity <= base * (1 - c[label] / 100):
            p["reason"] = "Tageslimit" if label == "day" else "Wochenlimit"
    p["peak"] = max(p["peak"], equity)
    p["equity"] = equity
    p["dd"] = max(0, 1 - equity / p["peak"])
    p["maxDD"] = max(p["maxDD"], p["dd"])
    if p["dd"] * 100 + 1e-10 >= c["dd"]:
        p["reason"] = "Drawdown"
    if p["reason"]:
        p["halt"] = True
        for a in p["legs"]:
            stop(a, now)


def update(p, cmd):
    valid(cmd["revision"] == p["revision"])
    if "halt" in cmd:
        valid(type(cmd["halt"]) is bool)
        p.update(halt=cmd["halt"], reason="Not-Aus" if cmd["halt"] else "")
        risk(p, clock())
    else:
        c = cmd["controls"]
        valid(
            set(c) == set(RANGES)
            and all(
                type(c[k]) is int and low <= c[k] <= high
                for k, (low, high) in RANGES.items()
            )
        )
        modes, weights = cmd["modes"], cmd["alloc"]
        valid(
            len(modes) == len(weights) == 3
            and len(set(modes)) == 3
            and all(m in MODES for m in modes)
        )
        valid(
            all(type(w) is int and 0 <= w <= 100 and w % 5 == 0 for w in weights)
            and sum(weights) == 100
        )
        valid(not any(position(a) for a in p["legs"]))
        if weights != p["alloc"] or modes != [a["label"] for a in p["legs"]]:
            cap = p["capital"]
            p.update(
                legs=[
                    ledger(p["region"], max(10, cap * w // 100), m)
                    for m, w in zip(modes, weights)
                ],
                alloc=weights,
                equity=cap,
                peak=cap,
                dd=0,
                maxDD=0,
                series=[],
                events=[],
                started=clock(),
                dayKey=None,
                weekKey=None,
            )
            for a, w in zip(p["legs"], weights):
                part = cap * w // 100
                a.update(capital=part, cash=str(part), equity=str(part), peak=str(part))
        p["controls"] = c
        for a in p["legs"]:
            pending_off(a)
        risk(p, clock())
    p["revision"] += 1


def record(a, event, p):
    opening = event.get("side") == "buy" or event.get("kind") in ("Long", "Short")
    if opening:
        a["base"] = a.pop("before")
        a["opened"] = event["stamp"]
    else:
        pnl = float(D(a["cash"]) - D(a["base"]))
        event["net"] = pnl
        if a.get("trial"):
            a["topTwo"] = sorted(a["topTwo"] + [max(0, pnl)], reverse=True)[:2]
        a["best"] = max(a["best"], pnl)
        a["profits"] += max(0, pnl)
        a["losses"] += min(0, pnl)
        a["wins"] += int(pnl > 0)
        if a["spot"]:
            a["closed"] += 1
    e = dict(
        event,
        mode=a["label"],
        action=event.get("kind") or event["side"],
        coin=event.get("coin", "BTC"),
    )
    if p is not None:
        p["events"] = [e] + p["events"][:50]


def key_for(a):
    if a["spot"]:
        return a["pair"] + "/spot"
    return (
        a["pair"]
        + "/"
        + (a["position"] or a["pending"] or {"coin": a.get("target", "BTC")})["coin"]
    )


def prepare(a, recent, now):
    if a["spot"] or a["mode"] in TECH:
        return
    if recent is None:
        pending_off(a)
        return
    if a["pending"] and now - a["pending"]["at"] > 30000:
        pending_off(a)
        a["missed"] += 1
    for s in recent:
        if s["stamp"] > a["since"]:
            offer(a, s, now)
            a["since"] = s["stamp"]


def apply_quote(a, frames, specs, rates, block, p=None):
    key = key_for(a)
    if key not in frames:
        if block or clock() - a["stamp"] > 20000:
            pending_off(a)
        return
    stamp, frame = frames[key]
    if stamp <= a["stamp"] or a.get("trial") and stamp <= a["started"]:
        return
    if block:
        pending_off(a)
    a.update(stamp=stamp, market=key)
    if not a["spot"] and a["pending"]:
        a["pendingSource"] = a["pending"]["stamp"]
    if not position(a):
        a["before"] = a["cash"]
    if a["spot"]:
        if position(a) and D(frame[2]) <= D(a["entry"]) * D(".95"):
            stop(a, stamp)
        if a["pending"] and stamp <= a["signal"]:
            core.mark(a, frame[2])
            return
        event = core.step(a, frame, stamp)
    else:
        spec = specs[key]
        a["minimum"] = float(rd.minimum(spec, frame[4]))
        if a.get("trial"):
            spec = dict(spec, bps=a["rate"])
        event = step(a, key.split("/")[1], frame, stamp, spec, rates.get(key, {}))
        if (
            a.get("trial")
            and a["mode"] in TECH
            and a["pending"]
            and a["pending"]["at"] == stamp
        ):
            rd.filter_entry(a, frame, spec)
    if event:
        mid = (frame[2] + frame[4]) / 2
        a["spread"] = float(
            D(str(a.get("spread", 0)))
            + abs(D(event["price"]) - mid) * abs(D(event.get("qty", event.get("size"))))
        )
        if event.get("kind") in ("Long", "Short") and a.get("pendingSource"):
            a["delay"] = stamp - a["pendingSource"]
        record(a, event, p)
    if block:
        pending_off(a)


def execute(p, frames, specs, rates, now, halt):
    legs = p["legs"]
    c = p["controls"]
    for a in legs:
        if not position(a):
            continue
        k = key_for(a)
        if k not in frames:
            continue
        frame = frames[k][1]
        if a["spot"]:
            core.mark(a, frame[2])
        else:
            mark(a, (frame[2] + frame[4]) / 2)
    risk(p, now)
    stale = any(
        key_for(a) not in frames and now - a["stamp"] > 20000
        for a in legs
        if a["capital"]
    )
    for a in sorted(legs, key=position, reverse=True):
        if not a["capital"]:
            continue
        if halt or p["halt"]:
            stop(a, now)
        # 5% stop plus costs and an execution buffer. Never use borrowed notional.
        amount = min(p["capital"], max(0, p["equity"])) * min(
            c["size"] / 100, c["risk"] / 6
        )
        a["budget"] = min(
            99, int(100 * amount / max(a["capital"], float(a["cash"]), 1))
        )
        a["limit"] = c["dd"]
        block = (
            halt
            or p["halt"]
            or stale
            or a["locked"]
            or (not position(a) and sum(position(x) for x in legs) >= c["count"])
        )
        apply_quote(a, frames, specs, rates, block, p)
        risk(p, now)
    for a in p["bench"]:
        a["budget"] = 20
        a["limit"] = 12
        if halt or p["halt"]:
            stop(a, now)
        apply_quote(a, frames, specs, rates, halt or p["halt"], None)
    for a in p.get("lab", []):
        rd.choose(a, frames, specs)
        if a.get("pilot"):
            if a["label"] == flow.MODES[2]:
                flow.select(a, frames, specs)
            coin = key_for(a).split("/")[1]
            if not a["position"]:
                a["rate"] = a["rates"][coin]
                a["feeSource"] = a["sources"][coin]
        if halt or p["halt"] or a["locked"]:
            stop(a, now)
        apply_quote(
            a,
            frames,
            specs,
            rates,
            halt or p["halt"] or a["locked"] or not a.get("ready", True),
        )
    p["stale"] = stale
    if not stale and (not p["series"] or now - p["series"][-1][0] >= 60000):
        p["series"].append([now, p["equity"]])
        del p["series"][:-1441]


def tether_specs():
    out = {}
    for c in feeds.COINS:
        symbol = c + "USDT"
        row = feeds.bybit("instruments-info?category=linear&symbol=" + symbol)["list"][
            0
        ]
        valid(
            row["symbol"] == symbol
            and row["status"] == "Trading"
            and row["settleCoin"] == "USDT"
            and row["contractType"] == "LinearPerpetual"
        )
        lot = row["lotSizeFilter"]
        out["BybitUSDT/" + c] = dict(
            step=lot["qtyStep"],
            minimum=lot["minNotionalValue"],
            size=lot["minOrderQty"],
            interval=int(row["fundingInterval"]) * feeds.MIN,
            bps=5.5,
        )
    row = feeds.bybit("instruments-info?category=spot&symbol=BTCUSDT")["list"][0]
    lot = row["lotSizeFilter"]
    valid(
        row["symbol"] == "BTCUSDT"
        and row["status"] == "Trading"
        and D(lot["basePrecision"]) == D(core.VENUES["Bybit"]["step"])
        and D(lot["minOrderAmt"]) <= 5
        and D(lot["minOrderQty"]) <= D(".000001")
    )
    out["BybitUSDT/spot"] = {}
    return out


def fetch_spot():
    client = HTTPConnection("paper-engine", 8790, timeout=3)
    try:
        client.request("GET", "/paper")
        data = json.loads(client.getresponse().read(512001))
        valid(data["paper"] is True)
        return {v["venue"] + "/spot": v["quote"] for v in data["venues"] if v["fresh"]}
    finally:
        client.close()


def fetch_frames(state, specs, pool, now, shared):
    keys = set()
    due = {}
    for p in state["items"]:
        for a in p["legs"] + p["bench"] + p.get("lab", []):
            k = key_for(a)
            keys.add(k)
            if a.get("pilot"):
                keys.update(a["pair"] + "/" + c for c in flow.MARKETS)
            if a["label"] == "Marktwahl":
                keys.update(a["pair"] + "/" + c for c in ("BTC", "ETH"))
            if (
                a["position"]
                and a["position"]["due"] <= now
                and (k, a["position"]["due"]) not in due
            ):
                due[k, a["position"]["due"]] = pool.submit(
                    rd.limited, 20, feeds.funding, k, a["position"]["due"]
                )
    jobs = {
        k: pool.submit(rd.limited, 2, feeds.quote, k)
        for k in keys
        if k in specs and k not in shared
    }
    quotes = {k: q for k, q in shared.items() if k in keys and k in specs}
    try:
        quotes.update(fetch_spot())
    except Exception:
        pass
    rates = {}
    for (k, t), job in due.items():
        try:
            rates.setdefault(k, {})[t] = job.result()
        except Exception:
            pass
    for k, j in jobs.items():
        try:
            quotes[k] = j.result()
        except Exception:
            pass
    frames = {}
    for k, q in quotes.items():
        try:
            h = state["history"].setdefault(k, [])
            if h and q[0] == h[-1][0]:
                continue
            f = core.market(h, q, clock())
            if f[0]:
                state["gaps"] += 1
            frames[k] = (q[0], f)
        except Exception:
            continue
    return frames, rates


def notice(s, msg):
    s["alerts"] = [dict(time=clock(), text=msg)] + s["alerts"][:79]


def deliver(msg):
    # Explicit operator opt-in only. Do not send account names, addresses or balances.
    import re
    from http.client import HTTPSConnection

    path = os.getenv("PAPER_DISCORD_PATH", "")
    if not re.fullmatch(r"/api/webhooks/[0-9]+/[a-zA-Z0-9_.-]+", path):
        return
    conn = HTTPSConnection("discord.com", timeout=3)
    try:
        conn.request(
            "POST",
            path,
            json.dumps({"content": msg[:1500], "allowed_mentions": {"parse": []}}),
            {"Content-Type": "application/json"},
        )
        valid(conn.getresponse().status in (200, 204))
    finally:
        conn.close()


def public_leg(a):
    keep = (
        "label",
        "equity",
        "cash",
        "maxDD",
        "dd",
        "fees",
        "funding",
        "position",
        "qty",
        "entry",
        "stamp",
        "reason",
        "locked",
        "missed",
        "wins",
        "profits",
        "losses",
        "closed",
        "best",
        "capital",
        "market",
        "exposed",
        "grossNet",
        "delay",
        "spread",
        "minimum",
        "rejects",
        "scaled",
        "started",
        "rate",
        "feeSource",
        "budget",
    )
    return {k: a[k] for k in keep if k in a}


def fresh_state():
    return dict(
        items=[
            portfolio(region, cap) for cap in (180, 500) for region in ("global", "hl")
        ],
        paper=True,
        halt=False,
        history={},
        gaps=0,
        stamp=0,
        alerts=[],
        revision=1,
    )


class Engine:
    def __init__(self, path, store=None):
        self.lock = Lock()
        self.store = store
        self.last_board = 0
        self.live_specs = {}
        self.pulse = {}
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.executescript("""
          pragma journal_mode=WAL;
          pragma synchronous=FULL;
          create table if not exists snapshots(id text primary key, body text);
          create table if not exists journal(seq integer primary key, stamp integer, body text);
          create table if not exists daily(id text, day integer, value real, primary key(id,day));
        """)
        self.s = self.load("state") or fresh_state()
        self.research = self.load("research") or {}
        self.notify = ThreadPoolExecutor(max_workers=1)

    def load(self, key):
        row = self.db.execute(
            "select body from snapshots where id=?", (key,)
        ).fetchone()
        return json.loads(row[0]) if row else None

    def write(self, key, obj):
        self.db.execute(
            "insert or replace into snapshots values(?,?)",
            (key, json.dumps(obj, allow_nan=False, separators=(",", ":"))),
        )

    def publish(self, changes):
        with self.lock, self.db:
            r = self.research | changes
            self.write("research", r)
            self.research = r

    def save(self, s, events):
        with self.db:
            self.write("state", s)
            for e in events:
                self.db.execute(
                    "insert into journal(stamp,body) values(?,?)",
                    (clock(), json.dumps(e, allow_nan=False)),
                )
            for p in s["items"]:
                if not p.get("stale", True) and s["stamp"] >= p["started"]:
                    self.db.execute(
                        "insert or replace into daily values(?,?,?)",
                        (
                            p["id"] + "-" + str(p["started"]),
                            s["stamp"] // DAY,
                            p["equity"],
                        ),
                    )
        if s["alerts"][:1] != self.s["alerts"][:1] and os.getenv("PAPER_DISCORD_PATH"):
            self.notify.submit(
                deliver,
                "\n".join(x["text"] for x in s["alerts"] if x not in self.s["alerts"]),
            )
        self.s = s

    def change(self, cmd):
        with self.lock:
            s = copy.deepcopy(self.s)
            if cmd.get("id") == "all":
                valid(type(cmd["halt"]) is bool and s["revision"] == cmd["revision"])
                s["halt"] = cmd["halt"]
                s["revision"] += 1
                for p in s["items"]:
                    for a in p["legs"] + p["bench"] + p.get("lab", []):
                        if s["halt"]:
                            stop(a, clock())
            else:
                p = next(x for x in s["items"] if x["id"] == cmd["id"])
                update(p, cmd)
            notice(
                s,
                "Paper · "
                + cmd["id"]
                + " · "
                + ("Not-Aus" if cmd.get("halt") else "Einstellungen aktualisiert"),
            )
            self.save(
                s,
                [
                    dict(
                        id=cmd["id"],
                        revision=cmd["revision"],
                        halt=cmd.get("halt"),
                        controls=cmd.get("controls"),
                        modes=cmd.get("modes"),
                        alloc=cmd.get("alloc"),
                    )
                ],
            )

    def view(self):
        with self.lock:
            out = {k: v for k, v in self.s.items() if k not in ("history", "items")}
            out.update(
                self.research,
                pulse=self.pulse,
                modes=MODES,
                items=[],
                discord=bool(os.getenv("PAPER_DISCORD_PATH")),
            )
            if "flow" in out:
                data = out["flow"]
                out["flow"] = {k: v for k, v in data.items() if k != "sources"}
                out["flow"]["wallets"] = [
                    dict(
                        alias=k,
                        stamp=v["stamp"],
                        leverage=v["leverage"],
                        positions=len(v["amounts"]),
                    )
                    for k, v in data["sources"].items()
                ]
            for p in self.s["items"]:
                row = {
                    k: v
                    for k, v in p.items()
                    if k not in ("legs", "bench", "lab", "series")
                }
                for group in ("legs", "bench"):
                    row[group] = [public_leg(a) for a in p[group]]
                row["lab"] = [
                    public_leg(a) | rd.evidence(a, self.s["stamp"])
                    for a in p.get("lab", [])
                ]
                row["series"] = p["series"][:: max(1, len(p["series"]) // 120)]
                daily = self.db.execute(
                    "select day,value from daily where id=? order by day desc limit 32",
                    (p["id"] + "-" + str(p["started"]),),
                ).fetchall()
                row["daily"] = daily[::-1]
                row["used"] = sum(
                    float(a["qty"]) * float(a["entry"])
                    if a["spot"]
                    else abs(float(a["position"]["qty"]))
                    * float(a["position"]["price"])
                    for a in p["legs"]
                    if position(a)
                )
                row["monthly"] = None
                days = (self.s["stamp"] - p["started"]) / DAY
                if days >= 30 and p["equity"] > 0:
                    row["monthly"] = (p["equity"] / p["capital"]) ** (
                        30.4375 / days
                    ) - 1
                out["items"].append(row)
            return out

    def tick(self, pool, specs):
        with self.lock:
            s = copy.deepcopy(self.s)
            previous = self.s
        try:
            shared = {}
            recent = signals(shared)
        except Exception:
            recent = None
        now = clock()
        s["offline"] = recent is None
        linked = {}
        if self.store:
            linked = self.store.snapshot()["cards"]
            if "hlsub" in linked and not any(
                p["region"] == "hlsub" for p in s["items"]
            ):
                s["items"].extend(portfolio("hlsub", n) for n in (180, 500))
            s["accountIssues"] = [
                k
                for k, v in linked.items()
                if k in REGIONS
                and (v.get("error") or v.get("agentStatus") in ("unknown", "invalid"))
            ]
        if "BybitUSDT/spot" in specs and not any(
            p["region"] == "usdt" for p in s["items"]
        ):
            s["items"].extend(portfolio("usdt", n) for n in (180, 500))
        board = self.research.get("wallets", {})
        selected = {
            w["alias"]: w
            for w in board.get("rows", [])
            if w.get("selected")
            and board["cut"] == now // DAY * DAY
            and board.get("published", now) <= now
        }
        for p in s["items"]:
            rd.setup(p, ledger, now)
            if all(p["venue"] + "/" + coin in specs for coin in flow.MARKETS) and p[
                "region"
            ] in ("hl", "global"):
                flow.setup(p, ledger, now)
            card = linked.get(p["region"], {})
            p["feesObserved"] = (
                card.get("taker")
                if not card.get("error") and 0 <= now - card.get("stamp", 0) < 300000
                else None
            )
            for a in p["legs"] + p["bench"]:
                if a["capital"]:
                    prepare(a, recent, now)
            for a in p["lab"]:
                if "rate" not in a or (
                    a["feeSource"] == "Modell" and not a["closed"] and not position(a)
                ):
                    observed = (p["feesObserved"] or {}).get("perp")
                    a["rate"] = (
                        observed
                        if observed is not None
                        else specs[a["pair"] + "/BTC"]["bps"]
                    )
                    a["feeSource"] = "Konto" if observed is not None else "Modell"
                candidates = recent
                if a.get("pilot"):
                    if p["feesObserved"]:
                        a["observedRates"] = p["feesObserved"]
                    fees = a.get("observedRates", {})
                    a["rates"] = {}
                    a["sources"] = {}
                    for coin in flow.MARKETS:
                        field = "perp" if coin == "BTC" or p["region"] == "hl" else coin
                        a["rates"][coin] = fees.get(
                            field, specs[a["pair"] + "/" + coin]["bps"]
                        )
                        a["sources"][coin] = "Konto" if field in fees else "Modell"
                    if a["mode"] not in TECH:
                        candidates = flow.follow(
                            a, self.research.get("flow", {}), now, stop
                        )
                if a["label"] == "Dynamischer Pool":
                    candidates = (
                        None
                        if recent is None
                        else [
                            dict(x, eligible=True)
                            for x in recent
                            if x["alias"] in selected
                            and x["stamp"] > board["published"]
                        ]
                    )
                    if not selected:
                        pending_off(a)
                        if not position(a):
                            a["reason"] = "Pool wartet"
                    if a["pending"] and a["pending"]["alias"] not in selected:
                        pending_off(a)
                prepare(a, candidates, now)
                if a["label"] == "Dynamischer Pool" and a["pending"]:
                    leverage = selected[a["pending"]["alias"]]["leverage"]
                    a["budget"] = max(5, int(16 / max(1, leverage)))
        frames, rates = fetch_frames(s, specs, pool, now, shared)
        now = clock()
        events = []
        for p in s["items"]:
            before = p["events"][:]
            prior = [(a["closed"], bool(a["position"]), a["missed"]) for a in p["lab"]]
            old = p["halt"]
            last = p.get("dayKey")
            week = p.get("weekKey")
            execute(p, frames, specs, rates, now, s["halt"])
            for a, status in zip(p["lab"], prior):
                if status != (a["closed"], bool(a["position"]), a["missed"]):
                    events.append(dict(portfolio=p["id"], trial=public_leg(a)))
            if old != p["halt"]:
                notice(s, p["id"] + " · " + p["reason"])
            if last is not None and last != p["dayKey"]:
                notice(
                    s,
                    p["id"]
                    + " · UTC-Tagesabschluss · "
                    + str(round(p["dayBase"] - p["capital"], 2))
                    + " "
                    + p["currency"]
                    + " seit Start",
                )
            if week is not None and week != p["weekKey"]:
                notice(
                    s,
                    p["id"]
                    + " · Wochenvergleich · "
                    + ", ".join(
                        a["label"]
                        + " "
                        + str(round(float(a["equity"]) - a["capital"], 2))
                        for a in p["legs"]
                    ),
                )
            for event in p["events"]:
                if event not in before:
                    events.append(dict(portfolio=p["id"], event=event))
                    notice(
                        s,
                        p["id"]
                        + " · "
                        + event["mode"]
                        + " · "
                        + event["action"]
                        + " "
                        + event["coin"],
                    )
        s["stamp"] = now
        disk = shutil.disk_usage(os.environ.get("PORTFOLIO_DIR", "."))
        s["freeGB"] = round(disk.free / 2**30, 1)
        s["issues"] = []
        if s["freeGB"] < 10:
            s["issues"].append("Wenig Speicher")
        if s["offline"]:
            s["issues"].append("Wallet-Signale fehlen")
        if any(p["stale"] for p in s["items"]):
            s["issues"].append("Kurs veraltet")
        watch = self.research.get("flow", {})
        if watch and any(now - v["stamp"] > 300000 for v in watch["sources"].values()):
            s["issues"].append("Wallet-Quelle veraltet")
        if s.get("accountIssues"):
            s["issues"].append("Kontoverbindung prüfen")
        if any(
            a["reason"] == "Funding offen"
            for p in s["items"]
            for a in p["legs"] + p["bench"] + p.get("lab", [])
        ):
            s["issues"].append("Funding offen")
        if any(now - a["stamp"] > 20000 for p in s["items"] for a in p["lab"]):
            s["issues"].append("Vergleichskurs fehlt")
        s["deferred"] = rd.denied
        s["quality"] = (
            "Gestört"
            if s["issues"]
            else "Lücke"
            if s["gaps"] > previous["gaps"]
            else "Aktuell"
        )
        for issue in s["issues"]:
            if issue not in previous.get("issues", []):
                notice(s, issue)
        if s["gaps"] > previous["gaps"]:
            notice(s, "Kurslücke erkannt")
        with self.lock:
            if previous is self.s:
                self.save(s, events)

    def run(self):
        check = 0
        with ThreadPoolExecutor(max_workers=6) as pool:
            while True:
                begin = time.monotonic()
                try:
                    if begin >= check:
                        specs = feeds.instruments()
                        if os.environ.get("PAPER_USDT") == "1":
                            try:
                                specs.update(tether_specs())
                            except Exception:
                                print("USDT reference data unavailable", flush=True)
                        self.live_specs=specs
                        check = begin + 3600
                    self.tick(pool, specs)
                except Exception as exc:
                    print("Paper tracking unavailable", type(exc).__name__, flush=True)
                time.sleep(max(1, 8 - (time.monotonic() - begin)))
