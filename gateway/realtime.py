"""Public trades matched locally. Isolated paper ledgers with post-signal quotes."""

import copy
import json
import os
import time
import statistics
from collections import deque
from decimal import Decimal as D
from pathlib import Path
from queue import Queue, Empty, Full
from threading import Thread
from urllib.error import HTTPError

from p27.accounts import INFO, read, valid
from p27.core import market
from p28 import feeds
from p28.books import offer

if __package__:
    from . import portfolio as paper, following, readiness, selection
else:
    import portfolio as paper
    import following
    import readiness
    import selection

COINS = feeds.COINS
RULES = ("Direct Copy", "Consensus Copy", "Smart Copy")
clock = paper.clock


def initial():
    t = clock()
    accounts = []
    for region in ("global", "hl"):
        for cap in (180, 500):
            for rule in RULES:
                a = paper.ledger(region, cap, "Wallet")
                a.update(
                    label=rule,
                    started=t,
                    trial=True,
                    budget=16,
                    limit=12,
                    topTwo=[],
                    rejects={},
                    profiles={},
                    portfolio=region + "-" + str(cap),
                )
                accounts.append(a)
    return dict(
        start=t,
        accounts=accounts,
        events=[],
        matched=0,
        duplicates=0,
        unverified=0,
        gaps=0,
        errors=0,
        delays=[],
        seen=[],
        skipped=0,
        checks=0,
        late=0,
    )


def roster(engine):
    seed = json.loads(Path(os.environ["PUBLIC_WATCH"]).read_text())["people"]
    with engine.lock:
        base = engine.load("cohort") or []
        extra = engine.load("p46")
    valid(len(base) == 12)
    if not extra:
        extra = following.discover(seed + base, 64, "R")
        with engine.lock, engine.db:
            engine.write("p46", extra)
    people = {p["address"].lower(): p["alias"] for p in seed + base + extra}
    valid(len(set(people.values())) == len(people) == 100)
    return people


def stream(venue, people, queue):
    from simple_websocket import Client

    hl = venue == "Hyperliquid"
    url = (
        "wss://api.hyperliquid.xyz/ws"
        if hl
        else "wss://stream.bybit.com/v5/public/linear"
    )
    while True:
        ws = None
        try:
            ws = Client.connect(url, ping_interval=20, max_message_size=2000000)
            start = clock()
            queue.put(("reset", venue, start))
            if hl:
                for c in COINS:
                    for kind in ("trades", "l2Book"):
                        ws.send(
                            json.dumps(
                                dict(
                                    method="subscribe",
                                    subscription=dict(type=kind, coin=c),
                                )
                            )
                        )
            else:
                ws.send(
                    json.dumps(
                        dict(
                            op="subscribe",
                            args=["orderbook.1." + c + "PERP" for c in COINS],
                        )
                    )
                )
            heartbeat = time.monotonic()
            while True:
                raw = ws.receive(timeout=12)
                if raw is None:
                    raise TimeoutError()
                if time.monotonic() - heartbeat > 18:
                    ws.send(json.dumps({"method": "ping"} if hl else {"op": "ping"}))
                    heartbeat = time.monotonic()
                r = json.loads(raw)
                now = clock()
                data = r.get("data")
                if hl and r.get("channel") == "trades":
                    for trade in data:
                        if trade["time"] <= start:
                            continue
                        users = trade["users"]
                        if users[0] == users[1]:
                            continue
                        for i, user in enumerate(users):
                            alias = people.get(user.lower())
                            if alias:
                                queue.put_nowait(
                                    (
                                        "trade",
                                        alias,
                                        dict(
                                            coin=trade["coin"],
                                            stamp=trade["time"],
                                            seen=now,
                                            tid=str(trade["tid"]),
                                            size=trade["sz"],
                                            side=1 if i == 0 else -1,
                                            px=trade["px"],
                                        ),
                                    )
                                )
                elif hl and r.get("channel") == "l2Book":
                    b, a = [s[0] for s in data["levels"]]
                    queue.put_nowait(
                        (
                            "book",
                            venue + "/" + data["coin"],
                            [
                                data["time"],
                                b["px"],
                                b["sz"],
                                a["px"],
                                a["sz"],
                            ],
                        )
                    )
                elif not hl and r.get("type") == "snapshot":
                    queue.put_nowait(
                        (
                            "book",
                            venue + "/" + data["s"].removesuffix("PERP"),
                            [
                                r["ts"],
                                *data["b"][0],
                                *data["a"][0],
                            ],
                        )
                    )
                elif r.get("success") is False or r.get("channel") == "error":
                    raise ValueError()
        except Exception:
            queue.put(("down", venue, clock()))
        finally:
            if ws:
                try:
                    ws.close()
                except Exception:
                    pass
        time.sleep(8)


def snapshot(address):
    data = read(INFO, dict(type="clearinghouseState", user=address))
    margin = data["marginSummary"]
    value = D(margin["accountValue"])
    valid(0 <= clock() - data["time"] < 10000)
    return dict(
        stamp=data["time"],
        lev=float(D(margin["totalNtlPos"]) / value) if value > 0 else None,
        amounts={
            x["position"]["coin"]: x["position"]["szi"]
            for x in data["assetPositions"]
            if x["position"]["coin"] in COINS
        },
    )


def poll(people, urgent, inbox):
    # Prioritize coalesced trade notices. Reserve regular baseline refreshes.
    rotation = deque(people.values())
    addresses = {v: k for k, v in people.items()}
    last = 0
    budget = selection.Budget()
    while True:
        try:
            while (delay := budget.delay(time.monotonic())) > 0:
                time.sleep(delay)
            try:
                if clock() - last >= 3800:
                    raise Empty
                alias = urgent.get(timeout=1.5)
            except Empty:
                alias = rotation[0]
                rotation.rotate(-1)
                last = clock()
            inbox.put(("state", alias, snapshot(addresses[alias])))
        except Empty:
            continue
        except Exception as exc:
            inbox.put(("failure", alias, 0))
            if isinstance(exc, HTTPError) and exc.code == 429:
                time.sleep(90)


def reconcile(prev, current, trades):
    results = []
    for coin in COINS:
        old = D(prev["amounts"].get(coin, 0))
        new = D(current["amounts"].get(coin, 0))
        rows = [
            t
            for t in trades
            if t["coin"] == coin and prev["stamp"] < t["stamp"] <= current["stamp"]
        ]
        if not rows and old == new:
            continue
        if not rows or old + sum(D(t["size"]) * t["side"] for t in rows) != new:
            cause = "Mengenabweichung" if rows else "Trade fehlt"
            results.append(dict(coin=coin, kind="Lücke", cause=cause))
            continue
        if len({t["side"] for t in rows}) > 1:
            results.append(dict(coin=coin, kind="Gegenhandel"))
            continue
        last = max(rows, key=lambda t: t["stamp"])
        kind = (
            "Zu"
            if not new
            else "Neu"
            if not old
            else "Wechsel"
            if old * new < 0
            else "Mehr"
            if abs(new) > abs(old)
            else "Weniger"
            if abs(new) < abs(old)
            else "Neutral"
        )
        results.append(
            dict(
                coin=coin,
                kind=kind,
                direction=int(new > 0) - int(new < 0),
                stamp=last["stamp"],
                first=min(t["stamp"] for t in rows),
                seen=last["seen"],
                px=last["px"],
                lev=current["lev"],
                fills=len(rows),
            )
        )
    return results


def consensus(events, e, groups):
    for x in events:
        if (
            x["alias"] == e["alias"]
            or x["coin"] != e["coin"]
            or x["direction"] != e["direction"]
            or x["kind"] not in ("Mehr", "Neu", "Wechsel")
            or not 0 < e["stamp"] - x["stamp"] <= 60000
            or x["lev"] is None
            or x["lev"] > 3
        ):
            continue
        if groups.get(x["alias"], x["alias"]) == groups.get(e["alias"], e["alias"]):
            continue
        if any(
            y["alias"] == x["alias"]
            and y["coin"] == x["coin"]
            and y["checked"] > x["checked"]
            and y["kind"] in ("Weniger", "Zu", "Wechsel")
            for y in events
        ):
            continue
        return True
    return False


def candidate(a, e, events, groups, frame, rate):
    if e["lev"] is None or not 0 <= e["lev"] <= 3:
        return "Hebel"
    if not 0 <= e["checked"] - e["first"] <= 5000:
        return "Verzögerung"
    if a["label"] == RULES[1] and not consensus(events, e, groups):
        return "Zweite Wallet fehlt"
    if a["label"] == RULES[2]:
        if not frame:
            return "Kurs fehlt"
        _, _, bid, bs, ask, sz = frame
        drift = (
            (float(ask if e["direction"] > 0 else bid) / float(e["px"]) - 1)
            * 10000
            * e["direction"]
        )
        if e["checked"] - e["first"] > 2000 or drift > 5:
            return "Verzögerung / Preis"
        if (
            float((ask - bid) / bid) * 10000 + 2 * rate > 12
            or min(bid * bs, ask * sz) < a["capital"]
        ):
            return "Kosten / Tiefe"
        p = a["profiles"].get(e["alias"], {})
        if e["lev"] > 2 or p.get("net", 0) < 0 or p.get("dd", 0) >= 0.05:
            return "Quellrisiko"
    return None


def frame_for(q, now):
    if not q or not 0 <= now - q[0] <= 4000:
        return None
    return market([], q, now)


def profile(a, alias, now):
    result = a["profiles"].setdefault(
        alias, dict(closed=0, net=0, peak=0, dd=0, positive=0, best=0, held=0)
    )
    net = float(D(a["cash"]) - D(a["base"]))
    result["closed"] += 1
    result["held"] += now - a["opened"]
    result["net"] += net
    result["peak"] = max(result["peak"], result["net"])
    result["dd"] = max(
        result["dd"], (result["peak"] - result["net"]) / (a["capital"] + result["peak"])
    )
    result["positive"] += max(net, 0)
    result["best"] = max(net, result["best"])


class Desk:
    def __init__(self, engine, state):
        self.engine = engine
        self.s = state
        self.books = {}
        self.baseline = {}
        self.trades = {}
        self.urgent = Queue(100)
        self.waiting = set()
        self.deferred = {}
        self.connected = {}
        self.groups = {}
        self.funding = {}
        self.last = {}
        self.changes = []

        self.boot = clock()
        self.recover = set()
        self.deck = state.get("analysis")
        for a in self.all_accounts():
            if a.get("source", {}).get("direction") == 1 and "depth" not in a["source"]:
                a["waitCost"] = None
            if a["pending"]:
                readiness.reject(a, "Neustart")
            if a["position"]:
                self.recover.add(a["position"]["alias"])

    def all_accounts(self, alias=None):
        yield from self.s["accounts"]
        if self.deck:
            yield from self.deck["selected"]
            yield from self.deck.get("p54", {}).get("accounts", [])
            for name, batch in self.deck["shadows"].items():
                if alias is None or alias == name:
                    yield from batch

    def blocked(self, a):
        current = self.engine.s
        return (
            current["halt"]
            or a["locked"]
            or next(
                (p["halt"] for p in current["items"] if p["id"] == a["portfolio"]), True
            )
        )

    def signal(self, e):
        s = self.s
        key = e["coin"]
        now = clock()
        e["checked"] = now
        if self.deck:
            selection.expand(s, e, paper.ledger)
            if "seen" in e:
                self.deck["samples"] = (
                    self.deck["samples"]
                    + [
                        dict(
                            receive=e["seen"] - e["stamp"],
                            verify=now - e["seen"],
                            total=now - e["stamp"],
                        )
                    ]
                )[-1000:]
        for a in self.all_accounts(e["alias"]):
            active = a["position"] or a["pending"]
            if active:
                if (
                    active["coin"] == key
                    and active["alias"] == e["alias"]
                    and e["kind"]
                    in ("Weniger", "Zu", "Wechsel", "Lücke", "Gegenhandel")
                ):
                    if selection.defer_reduction(a, e["kind"], now):
                        continue
                    a.setdefault("exitReason", e.get("cause", e["kind"]))
                    paper.stop(a, now)
                continue
            if (
                not self.connected.get(a["pair"])
                or self.blocked(a)
                or e["kind"] not in ("Mehr", "Neu", "Wechsel")
            ):
                continue
            if a["label"] == selection.SELECTED:
                ranked = selection.rank(self.deck, a["portfolio"], self.groups, now)
                if not any(r["alias"] == e["alias"] and r["eligible"] for r in ranked):
                    continue
            k = a["pair"] + "/" + key
            spec = self.engine.live_specs.get(k)
            if not spec:
                continue
            portfolio = next(
                p for p in self.engine.s["items"] if p["id"] == a["portfolio"]
            )
            fees = portfolio.get("feesObserved") or {}
            field = "perp" if k.startswith("Hyperliquid") or key == "BTC" else key
            rate = fees.get(field, spec["bps"])
            reason = candidate(
                a, e, s["events"], self.groups, frame_for(self.books.get(k), now), rate
            )
            if reason:
                readiness.reject(a, reason)
                continue
            a.update(
                rate=rate,
                feeSource="Konto" if field in fees else "Modell",
                budget=max(5, int(16 / max(1, e["lev"]))),
                source=e,
            )
            offer(a, dict(e, eligible=True, retryBook=True), now)
        if "stamp" in e:
            s["confirmed"] = s.get("confirmed", 0) + 1
            s["events"] = [e] + s["events"][:99]
            self.changes.append(dict(signal=e))
            s["delays"] = (s["delays"] + [now - e["stamp"]])[-500:]

    def receive(self, kind, name, value):
        s = self.s
        if kind == "book":
            if value[0] > self.books.get(name, [0])[0]:
                self.books[name] = value
            return
        if kind in ("down", "reset"):
            if kind == "down":
                s["gaps"] += 1
            first = kind == "reset" and name not in self.connected
            self.connected[name] = kind == "reset"
            for k in list(self.books):
                if k.startswith(name + "/"):
                    self.books.pop(k, None)
            if name == "Hyperliquid":
                self.deferred.clear()
                self.baseline.clear()
                self.trades.clear()
            if first:
                if name == "Hyperliquid":
                    for alias in self.recover:
                        self.urgent.put_nowait(alias)
                        self.waiting.add(alias)
                return
            for a in self.all_accounts():
                if name == "Hyperliquid" or name == a["pair"]:
                    if a["position"]:
                        if "exit" not in a["position"]:
                            a["exposed"] += 1
                            a.setdefault(
                                "exitReason",
                                "Beobachtungslücke"
                                if name == "Hyperliquid"
                                else "Kurslücke",
                            )
                    paper.stop(a, clock())
            return
        if kind == "failure":
            self.waiting.discard(name)
            s["errors"] += 1
            if (
                name in self.recover
                and clock() - self.boot < 20000
                and not self.urgent.full()
            ):
                self.urgent.put_nowait(name)
                self.waiting.add(name)
            return
        if kind == "trade":
            t = value
            ident = f"{name}/{t['coin']}/{t['stamp']}/{t['tid']}"
            if ident in s["seen"]:
                s["duplicates"] += 1
                return
            s["seen"] = (s["seen"] + [ident])[-2048:]
            s["matched"] += 1
            stats = s.setdefault("activity", {}).setdefault(
                name, dict(fills=0, stamp=0)
            )
            stats["fills"] += 1
            stats["stamp"] = t["stamp"]
            if t["stamp"] <= self.baseline.get(name, {}).get("stamp", 0):
                s["late"] += 1
                return
            batch = self.trades.setdefault(name, [])
            if len(batch) >= 1000:
                batch.clear()
                self.baseline.pop(name, None)
                s["gaps"] += 1
            batch.append(t)
            if name not in self.waiting:
                try:
                    self.urgent.put_nowait(name)
                    self.waiting.add(name)
                except Full:
                    s["skipped"] += 1
            return
        if kind == "state" and name in self.deferred:
            self.receive("flush", name, self.deferred.pop(name)[1])
        self.waiting.discard(name)
        if not self.connected.get("Hyperliquid"):
            return
        if name in self.recover:
            self.recover.remove(name)
            for a in self.all_accounts(name):
                pos = a["position"]
                if not pos or pos["alias"] != name:
                    continue
                qty = D(value["amounts"].get(pos["coin"], "0"))
                previous = a.get("sourceQty")
                if qty * D(pos["qty"]) <= 0 or (
                    previous and abs(qty) < abs(D(previous))
                ):
                    a.setdefault("exitReason", "Reduktion bei Neustart")
                    paper.stop(a, clock())
                elif self.deck:
                    self.deck["resumes"] += 1
                a["sourceQty"] = str(qty)
        old = self.baseline.get(name)
        if old and old["stamp"] >= value["stamp"]:
            return
        # A snapshot can overtake public trades. Allow catch-up only when flat.
        if (
            kind == "state"
            and old
            and clock() - value["stamp"] < 600
            and any(
                e["kind"] == "Lücke"
                for e in reconcile(old, value, self.trades.get(name, []))
            )
            and not any(
                (a["position"] or a["pending"] or {}).get("alias") == name
                for a in self.all_accounts(name)
            )
        ):
            self.deferred[name] = (clock() + 200, value)
            return
        self.baseline[name] = value
        s["checks"] += 1
        batch = self.trades.get(name, [])
        self.trades[name] = [t for t in batch if t["stamp"] > value["stamp"]]
        if self.trades[name] and name not in self.waiting and not self.urgent.full():
            self.urgent.put_nowait(name)
            self.waiting.add(name)
        if not old or value["stamp"] - old["stamp"] > 600000:
            s["skipped"] += len(batch) - len(self.trades[name])
            if old:
                s["gaps"] += 1
            return
        for event in reconcile(old, value, batch):
            if "stamp" not in event:
                cause = event.get("cause", event["kind"])
                counts = s.setdefault("exceptions", {})
                counts[cause] = counts.get(cause, 0) + 1
                if event["kind"] == "Lücke":
                    s["unverified"] += 1
            else:
                last = next(
                    t
                    for t in batch
                    if t["coin"] == event["coin"] and t["stamp"] == event["stamp"]
                )
                event["depth"] = last.get("depth", {})
                event["reference"] = {
                    v: last[v] for v in ("Bybit", "Hyperliquid") if v in last
                }
            self.signal(dict(event, alias=name))

    def advance(self, now):
        for name, (deadline, value) in list(self.deferred.items()):
            if now >= deadline:
                del self.deferred[name]
                self.receive("flush", name, value)
        specs = self.engine.live_specs
        for a in self.all_accounts():
            active = a["position"] or a["pending"]
            if not active:
                continue
            alias = active["alias"]
            if self.blocked(a) or (
                now - self.baseline.get(alias, {}).get("stamp", 0) > 600000
                and not (alias in self.recover and now - self.boot < 30000)
            ):
                a.setdefault(
                    "exitReason",
                    "Risiko / Zeit" if self.blocked(a) else "Beobachtungslücke",
                )
                paper.stop(a, now)
            if a["pending"] and now - a["pending"]["at"] > 5000:
                readiness.reject(a, a["pending"].get("retry", "Folgekurs fehlt"))
            if not (a["position"] or a["pending"]):
                continue
            k = paper.key_for(a)
            q = self.books.get(k)
            frame = frame_for(q, now)
            if not frame or k not in specs:
                if (
                    a["position"]
                    and now - max(a["stamp"], self.boot) > 20000
                    and "exit" not in a["position"]
                ):
                    a["exposed"] += 1
                    a.setdefault("exitReason", "Kurslücke")
                    paper.stop(a, now)
                continue
            if q[0] <= a["stamp"]:
                continue
            pos = a["position"]
            if (
                pos
                and "reduceAt" in pos
                and "exit" not in pos
                and now >= pos["reduceAt"]
            ):
                a.setdefault("exitReason", "Weniger")
                paper.stop(a, pos["reduceAt"])
            if a.get("arm") == "cost" and a["pending"] and q[0] > a["pending"]["at"]:
                bid, ask = frame[2], frame[4]
                if (ask - bid) * 10000 / bid + 2 * D(str(a["rate"])) > 12:
                    readiness.reject(a, "Kosten")
                    continue
            if pos and pos["due"] <= now:
                due = pos["due"]
                rates = self.funding.setdefault(k, {})
                if due not in rates and now - self.last.get(k, 0) > 30000:
                    self.last[k] = now
                    try:
                        rates[due] = feeds.funding(k, due)
                    except Exception:
                        self.s["errors"] += 1
            before_spread = a.get("spread", 0)
            paper.apply_quote(
                a, {k: (q[0], frame)}, specs, self.funding, self.blocked(a)
            )
            if pos and a["position"] and a["position"].get("exit"):
                a.setdefault("exitReason", "Risiko / Zeit")
            if not pos and a["position"]:
                source = a["source"]
                ref = source["reference"].get(a["pair"])
                available = source.get("depth", {}).get(a["pair"])
                if not available or abs(D(a["position"]["qty"])) > D(available):
                    ref = None
                price = float(a["position"]["price"])
                a["drift"] = (
                    (price / float(source["px"]) - 1) * 10000 * source["direction"]
                )
                a["waitCost"] = (
                    (price / float(ref) - 1) * 10000 * source["direction"]
                    if ref
                    else None
                )
                self.changes.append(
                    dict(
                        fill=dict(
                            portfolio=a["portfolio"],
                            label=a["label"],
                            alias=alias,
                            checked=source["checked"],
                            quote=q[0],
                            ledger=clock(),
                            depth=str(frame[5 if source["direction"] > 0 else 3]),
                            size=a["position"]["qty"],
                        )
                    )
                )
                a["execution"] = q[0] - source["checked"]
                a["sourceQty"] = self.baseline[alias]["amounts"].get(
                    a["position"]["coin"]
                )
                a.pop("exitReason", None)
                if self.deck and not a.get("analysis"):
                    self.deck["samples"] = (
                        self.deck["samples"] + [dict(execution=a["execution"])]
                    )[-1000:]
                if a.get("analysis"):
                    a["entrySpread"] = a["spread"] - before_spread
                    size = abs(D(a["position"]["qty"]))
                    reference = source.get("depth", {}).get(a["pair"])
                    a["waiting"] = (
                        float(
                            (D(a["position"]["price"]) - D(ref))
                            * D(a["position"]["qty"])
                        )
                        if ref and reference and size <= D(reference)
                        else None
                    )
                    selection.opened(a, a["position"])
            if pos and not a["position"]:
                profile(a, alias, q[0])
                if a.get("analysis"):
                    report = selection.closed(a, pos, q[0], frame)
                    if report:
                        self.changes.append(
                            dict(
                                analysis=report,
                                label=a["label"],
                                portfolio=a["portfolio"],
                            )
                        )
            if bool(pos) != bool(a["position"]):
                self.changes.append(
                    dict(portfolio=a["portfolio"], trial=paper.public_leg(a), at=q[0])
                )

    def save(self, now):
        s = self.s
        delays = s["delays"]
        view = {
            k: v
            for k, v in s.items()
            if k not in ("accounts", "seen", "delays", "events", "analysis")
        }
        view.update(
            stamp=now,
            total=100,
            ready=len(self.baseline),
            venues=dict(self.connected),
            books=sum(0 <= now - q[0] < 4000 for q in self.books.values()),
            events=s["events"][:30],
            median=statistics.median(delays) if delays else None,
            rows=[],
        )
        if self.deck:
            view["selection"] = selection.summary(s, self.groups, now)
            self.deck["ready"] = len(self.baseline)
            self.deck["queue"] = self.urgent.qsize()
        view["groups"] = dict(self.groups)
        view["verified"] = s.get("confirmed", 0)
        view["delaysCount"] = len(delays)
        for a in s["accounts"]:
            row = paper.public_leg(a) | readiness.evidence(a, now)
            row.update(
                {
                    k: a[k]
                    for k in ("portfolio", "profiles", "drift", "waitCost", "execution")
                    if k in a
                }
            )
            view["rows"].append(row)
        with self.engine.lock, self.engine.db:
            self.engine.write("p48", s)
            for e in self.changes:
                label = e.get("label") or e.get("fill", e.get("trial", {})).get(
                    "label", ""
                )
                channel = "p54" if label.startswith("P54 ") else "p48"
                self.engine.db.execute(
                    "insert into journal(stamp,body) values(?,?)",
                    (now, json.dumps({channel: e})),
                )
            self.engine.pulse = copy.deepcopy(view)
        self.changes.clear()


def clusters(board, events):
    # Combine known daily correlations and repeated same-minute co-movement.
    groups = {}

    def merge(a, b):
        x, y = groups.get(a, a), groups.get(b, b)
        for k in list(groups):
            if groups[k] == y:
                groups[k] = x
        groups[a] = groups[b] = x

    for w in board.get("rows", []):
        pair = w.get("correlation")
        if pair and abs(pair[0]) >= 0.8:
            merge(w["alias"], pair[1])
    patterns = {}
    for e in events:
        patterns.setdefault(e["alias"], set()).add(
            (e["coin"], e["stamp"] // 60000, e["direction"])
        )
    for a, x in patterns.items():
        for b, y in patterns.items():
            overlap = len(x & y)
            if a < b and overlap >= 3 and overlap >= 0.8 * min(len(x), len(y)):
                merge(a, b)
    return groups


def run(engine):
    while True:
        try:
            people = roster(engine)
            break
        except Exception:
            print("Public wallet directory pending", flush=True)
            time.sleep(60)
    with engine.lock:
        state = engine.load("p48") or initial()
        selection.start(state, clock(), paper.ledger)
        selection.start_comparison(state["analysis"], clock(), paper.ledger)
        desk = Desk(engine, state)
    recent = [e["alias"] for e in engine.research.get("flow", {}).get("events", [])]
    people = dict(
        sorted(
            people.items(), key=lambda x: recent.index(x[1]) if x[1] in recent else 1000
        )
    )
    inbox = Queue(4096)
    for venue in feeds.VENUES:
        Thread(target=stream, args=(venue, people, inbox), daemon=True).start()
    Thread(target=poll, args=(people, desk.urgent, inbox), daemon=True).start()
    saved = 0
    while True:
        try:
            try:
                item = inbox.get(timeout=0.02)
                desk.receive(*item)
            except Empty:
                pass
            now = clock()
            for batch in desk.trades.values():
                for t in batch:
                    for venue in feeds.VENUES:
                        q = desk.books.get(venue + "/" + t["coin"])
                        if (
                            venue not in t
                            and q
                            and t["seen"] < q[0] <= now
                            and q[0] - t["stamp"] <= 3000
                        ):
                            t[venue] = q[3 if t["side"] > 0 else 1]
                            t.setdefault("depth", {})[venue] = q[
                                4 if t["side"] > 0 else 2
                            ]
            desk.advance(now)
            if now - saved >= 2000 or desk.changes:
                desk.groups = clusters(
                    engine.research.get("wallets", {}), desk.s["events"]
                )
                desk.save(now)
                saved = now
        except Exception as exc:
            desk.s["errors"] += 1
            print("Paper stream check", type(exc).__name__, flush=True)
            time.sleep(1)
