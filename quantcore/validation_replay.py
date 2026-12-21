"""Private development replay. No paper queue, account connections or network."""

import hashlib
import json
import zlib
from collections import defaultdict
from decimal import Decimal as D

from .collector import PERIOD
from .execution import ACCOUNTS, initial, transition
from .handoff import RULES
from .history import DAY, digest
from .primary import C
from .validation_stats import PLAN, SCENARIOS
from p28.feeds import COINS


def instruments(account, rule):
    venue = account.split("/")[0]
    return [venue + "/" + coin for coin in RULES[rule].get("assets", COINS)]


def lookup(history, research, account, rule, signal, stamp, target):
    """Recover the registered decision identity using only then-known inputs."""
    streams = instruments(account, rule)
    side = D(target)
    result = dict(confirmed=stamp, target=target, signal=signal)
    if rule == "A":
        stream = next((s for s in streams if digest(s, stamp // DAY) == signal), None)
        if stream and abs(side) <= D(str(RULES[rule]["max_weight"])):
            return dict(result, stream=stream)
    elif rule == "B":
        row = history.execute("""select source,coin,event,receipt,confirmed,known,kind,side
            from signals where id=?""", (signal,)).fetchone()
        if row:
            source, coin, event, receipt, checked, known, kind, direction = row
            stream = account.split("/")[0] + "/" + coin
            spec = RULES[rule]
            valid = ((kind in spec["exit"] and not side) or
                     (kind in spec["entry"] and side == direction * D(str(spec["max_weight"]))))
            if (valid and stream in streams and receipt is not None
                    and event <= receipt <= checked <= stamp and known <= stamp
                    and stamp - checked <= 15000):
                return dict(result, stream=stream, source=source)
    else:
        for stream in streams:
            row = research.execute("""select quoted,received from books
                where stream=? and slot=?""", (stream + "/spot", stamp // PERIOD)).fetchone()
            if row and row[1] == stamp and digest(stream, row[0]) == signal and side > 0:
                rates = [x[0] for x in history.execute("""select rate from payments
                    where stream=? and due>? and due<=? and known<=? order by due""",
                    (stream, stamp-DAY, stamp, stamp))]
                if rates:
                    return dict(result, stream=stream, target=str(-side), rates=rates)
    return None


def read_day(history, research, day, cursor, end=None, wallet_rows=None):
    """Read bounded blocks without holding a long transaction on a writer."""
    start = day * DAY
    end = end or start + DAY
    events = defaultdict(list)
    hashes = defaultdict(hashlib.sha256)
    def add(stream, stamp, kind, value):
        events[stamp // PERIOD].append((stamp, kind, stream, value))
        hashes[stream].update(repr((stamp, kind, value)).encode())

    for db, spot in [(history, False), (research, True)]:
        for stream, known, body in db.execute("""select stream,known,parameters from rules
                where known>=? and known<? order by known,stream""", (start-900000, end)):
            add(stream, known, "meta", json.loads(body))
        for lo in range(start//PERIOD, end//PERIOD, 360):
            hi = min(lo + 360, end//PERIOD)
            for stream, quoted, seen, depth in db.execute("""select stream,quoted,received,depth
                    from books indexed by expiry where slot>=? and slot<? order by slot,stream""",
                    (lo, hi)).fetchall():
                if stream.endswith("/spot") == spot and 0 <= seen - quoted < 4000:
                    add(stream, seen, "book", (quoted, depth))
    for stream, due, known, rate in history.execute("""select stream,due,known,rate from payments
            where due>=? and due<? order by due,stream""", (start, end)):
        add(stream, due, "due", (known, rate))
    counts = defaultdict(int)
    unavailable = defaultdict(int)
    causal = defaultdict(lambda: True)
    ids = defaultdict(hashlib.sha256)
    if wallet_rows is not None:
        for account, signal, stamp, reason, target in wallet_rows:
            key = account, "B"
            counts[key] += 1
            unavailable[key] += int(reason in ("observation gap", "missing quote"))
            ids[key].update(repr((signal, stamp, reason, target)).encode())
            if target is not None:
                item = lookup(history, research, account, "B", signal, stamp, target)
                if item is None:
                    causal[key] = False
                else:
                    events[stamp//PERIOD].append((stamp, "signal", key, item))
    high = cursor
    while True:
        batch = research.execute("""select rowid,account,rule,id,stamp,reason,target from decisions
            where rowid>? order by rowid limit 4096""", (cursor,)).fetchall()
        if not batch:
            break
        for seq, account, rule, signal, stamp, reason, target in batch:
            cursor = seq
            if rule == "B" and wallet_rows is not None:
                if high == seq-1:
                    high = seq
                continue
            if stamp >= end:
                continue
            if stamp < start:
                if high == seq - 1:
                    high = seq
                continue
            key = account, rule
            counts[key] += 1
            if reason in ("daily history", "funding gap", "missing leg", "asynchronous legs"):
                unavailable[key] += 1
            ids[key].update(repr((signal, stamp, reason, target)).encode())
            if target is not None:
                item = lookup(history, research, account, rule, signal, stamp, target)
                if item is None:
                    causal[key] = False
                else:
                    ids[key].update(json.dumps(item, sort_keys=True).encode())
                    events[stamp//PERIOD].append((stamp, "signal", key, item))
            if high == seq - 1:
                high = seq
        if batch[-1][4] >= end + 60000:
            break
    return events, hashes, counts, unavailable, causal, ids, high


class Trial:
    def __init__(self, account, rule, scenario, state=None):
        self.account, self.rule, self.scenario = account, rule, scenario
        self.state = state or dict(ledger=initial(ACCOUNTS[account]), pending=[], pnl={}, carry=[])
        self.s = self.state["ledger"]
        self.opening = self.s.copy()
        self.closed = []
        self.worst = 0
        self.gaps = self.fills = self.rejections = 0

    def send(self, stream, stamp, **kwargs):
        cash = D(self.s["cash"])
        trades = self.s["trades"]
        e = dict(account=self.account, rule=self.rule, stream=stream, ledger=stamp, **kwargs)
        decision = transition(self.s, e)
        self.worst = min(self.worst, float(D(self.s["equity"]) / D(self.s["peak"]) - 1))
        if decision["reason"] == "filled":
            self.fills += 1
        elif decision["reason"] != "observed":
            self.rejections += 1
        pnl = self.state["pnl"]
        change = D(self.s["cash"]) - cash
        if change:
            pnl[stream] = str(D(pnl.get(stream, 0)) + change)
        if self.s["trades"] > trades:
            self.closed.append([stream, float(pnl.pop(stream, 0))])

    def due(self, stream, due, known, rate, books):
        p = self.s["positions"].get(self.rule + "/" + stream)
        if not p:
            return
        b = books.get(stream)
        if not b or not 0 <= due - b["time"] <= 20000 or known < due:
            self.gaps += 1
            return
        mid = sum(D(x[0][0]) for x in b["levels"]) / 2
        self.state["carry"].append(dict(stream=stream, due=due, known=known, rate=rate,
                                        inventory=p["qty"], settlement=str(mid)))

    def settle(self, stamp):
        for payment in self.state["carry"][:]:
            if payment["known"] <= stamp:
                self.send(stamp=payment["known"], **payment)
                self.state["carry"].remove(payment)

    def fresh(self, books, stream, after, stamp):
        keys = [stream, stream + "/spot"] if self.rule == "C" else [stream]
        result = {}
        for label, key in zip(("book", "spot"), keys):
            b = books.get(key)
            if not b or "received" not in b or not after < b["time"] <= b["received"] <= stamp < b["time"] + 4000:
                return None
            if self.scenario == "double":
                b = dict(b, rules=dict(b["rules"], bps=2 * float(b["rules"]["bps"])))
            result[label] = b
        return result

    def tick(self, stream, stamp, books):
        key = self.rule + "/" + stream
        pos = self.s["positions"].get(key)
        if pos:
            stop = pos.get("stop")
            if self.rule == "C":
                stop = stop or self.s["positions"][key + "/spot"].get("stop")
                due = pos["opened"] + C["holding_hours"] * 3600000
                if stamp >= due:
                    stop = stop or due
            after = max(pos["marked"], stop or 0)
            pair = self.fresh(books, stream, after, stamp)
            if pair:
                if stop:
                    pair["target"] = "0"
                self.send(stream, stamp, confirmed=after, **pair)
        for intent in self.state["pending"][:]:
            if intent["stream"] != stream:
                continue
            after = intent.get("skip", intent["confirmed"])
            pair = self.fresh(books, stream, after, stamp)
            if stamp - after > 15000:
                self.gaps += 1
                self.state["pending"].remove(intent)
                continue
            if not pair:
                continue
            if self.scenario == "late" and "skip" not in intent:
                intent["skip"] = stamp
                continue
            self.state["pending"].remove(intent)
            target = D(intent["target"])
            pos = self.s["positions"].get(key)
            if (not target and not pos) or (self.rule == "B" and pos and
                    (target or pos.get("source") != intent["source"])):
                continue
            if self.rule == "C" and pos:
                continue
            factor = {"near": D(".9"), "far": D(".8")}.get(self.scenario, D(1))
            if self.rule == "C":
                pair["rates"] = [str(D(x) / (2-factor)) for x in intent["rates"]]
            else:
                limit = min(D(ACCOUNTS[self.account]), max(D(0), D(self.s["equity"])))
                target *= factor * limit / max(D(x[0][0]) for x in pair["book"]["levels"])
            self.send(stream, stamp, confirmed=after, target=str(target),
                      source=intent.get("source"), **pair)

    def result(self, end):
        start = D(self.opening["equity"])
        fees = D(self.s["fees"]) - D(self.opening["fees"])
        funding = D(self.s["funding"]) - D(self.opening["funding"])
        gain = D(self.s["equity"]) - start
        stale = any(end - p["marked"] > 30000 for p in self.s["positions"].values())
        return dict(net=float(gain/start), gross=float((gain+fees-funding)/start),
                    fees=float(fees), funding=float(funding), closed=self.closed, worst=self.worst,
                    fills=self.fills, rejected=self.rejections, gaps=self.gaps, stale=stale)


def replay(history, research, day, states, cursor, end=None, wallet_rows=None):
    end = end or (day + 1) * DAY
    events, hashes, counts, unavailable, causal, ids, high = read_day(
        history, research, day, cursor, end, wallet_rows)
    runs, by_stream = {}, defaultdict(list)
    for account in ACCOUNTS:
        for rule in RULES:
            key = account, rule
            runs[key] = [Trial(account, rule, v, states.get((*key, v))) for v in SCENARIOS]
            for stream in instruments(*key):
                by_stream[stream].extend(runs[key])
    specs, books = {}, {}
    samples = defaultdict(int)
    payments = defaultdict(int)
    for stream in by_stream:
        prev = history.execute("select quoted,depth from books where stream=? and slot in (?,?) order by slot desc limit 1",
                               (stream, day*DAY//PERIOD-1, day*DAY//PERIOD-2)).fetchone()
        if prev:
            books[stream] = dict(time=prev[0], levels=json.loads(zlib.decompress(prev[1])))
            hashes[stream].update(repr(prev).encode())
    order = {"due": 0, "meta": 1, "book": 2, "signal": 3}
    for slot in sorted(events):
        for stamp, kind, key, value in sorted(events.pop(slot), key=lambda x: (x[0], order[x[1]])):
            if kind == "meta":
                specs[key] = stamp, value
            elif kind == "signal":
                for run in runs[key]:
                    if D(value["target"]) or run.s["positions"] or run.state["pending"]:
                        run.state["pending"].append(value.copy())
            elif kind == "due":
                payments[key] += 1
                for run in by_stream[key]:
                    run.settle(stamp)
                    run.due(key, stamp, *value, books)
            elif key in specs and stamp - specs[key][0] < 900000:
                quoted, data = value
                samples[key] += 1
                stream = key.removesuffix("/spot")
                active = [r for r in by_stream[stream] if (r.state["pending"] or r.s["positions"]
                          or r.state["carry"]) and (key == stream or r.rule == "C")]
                if active or key == stream:
                    books[key] = dict(stream=key, time=quoted, received=stamp,
                                      levels=json.loads(zlib.decompress(data)), rules=specs[key][1])
                for run in active:
                    run.settle(stamp)
                    run.tick(stream, stamp, books)
    output = {}
    for key, trials in runs.items():
        streams = instruments(*key)
        if key[1] == "C":
            streams += [s + "/spot" for s in streams]
        coverage = min(samples[s] * PERIOD / DAY for s in streams)
        funding_ok = all(s in specs and payments[s] * specs[s][1]["interval"] == DAY
                         for s in streams if not s.endswith("/spot"))
        row = dict(day=day, coverage=coverage, decisions=counts[key], causal=causal[key],
                   unavailable=unavailable[key], warmup=counts[key] > 0 and counts[key] == unavailable[key],
                   funding_complete=funding_ok, fingerprint=digest(ids[key].hexdigest(),
                   [hashes[s].hexdigest() for s in streams]))
        for trial in trials:
            trial.settle(end-1)
            row[trial.scenario] = trial.result(end)
            states[(*key, trial.scenario)] = trial.state
        row["verified"] = (coverage >= PLAN["minimum_coverage"] and funding_ok
                           and counts[key] > 0 and unavailable[key] <= .01 * counts[key]
                           and not any(row[v]["stale"] for v in SCENARIOS)
                           and row["base"]["gaps"] <= .01 * max(1, row["base"]["fills"]))
        output[key] = row
    return output, high
