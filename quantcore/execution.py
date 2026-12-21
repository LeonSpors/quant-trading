"""Event-sourced USDC paper ledger. The same transition processes recorded and fresh books."""

import copy
import json
import sqlite3
import zlib
from decimal import Decimal as D, ROUND_DOWN

from .history import DAY, close_day

ACCOUNTS = {f"{v}/{c}": c for v in ("Bybit", "Hyperliquid") for c in (180, 500)}


def quote(db, stream, confirmed, now):
    row = db.execute("""select quoted,received,depth from books
        where stream=? and slot>=? and quoted>? and received>? and received<=?
        order by slot limit 1""", (stream, confirmed // 10000, confirmed, confirmed, now)).fetchone()
    if not row:
        return None
    t, seen, compressed = row
    rule = db.execute("""select parameters from rules where stream=? and known<=?
        and known>? order by known desc limit 1""", (stream, seen, seen - 900000)).fetchone()
    if not rule:
        return None
    return dict(time=t, received=seen, stream=stream, levels=json.loads(zlib.decompress(compressed)),
                rules=json.loads(rule[0]))


def plan(book, amount, reduce=False):
    spec = book["rules"]
    step = D(spec["step"])
    if step <= 0 or D(str(spec["bps"])) < 0:
        raise ValueError("invalid rules")
    qty = (amount / step).to_integral_value(rounding=ROUND_DOWN) * step
    if not qty or abs(qty) < D(spec["size"]):
        raise ValueError("minimum quantity")
    bids, asks = book["levels"]
    mid = (D(bids[0][0]) + D(asks[0][0])) / 2
    remaining = abs(qty)
    value = D(0)
    for px, volume in (asks if qty > 0 else bids):
        take = min(remaining, D(volume))
        value += take * D(px)
        remaining -= take
        if not remaining:
            break
    if remaining:
        raise ValueError("depth")
    if not reduce and value < D(spec["minimum"]):
        raise ValueError("minimum notional")
    return qty, value / abs(qty), mid, value * D(str(spec["bps"])) / 10000


def initial(capital):
    return dict(cash=str(capital), peak=str(capital), equity=str(capital), halted=False,
                positions={}, gross="0", fees="0", funding="0", spread="0", waiting="0",
                pnl={}, locked=[], day=None, week=None, trades=0)


def risk(s, stamp, capital):
    equity = D(s["cash"])
    pnl = {k: D(v) for k, v in s["pnl"].items()}
    for key, p in s["positions"].items():
        change = D(p["qty"]) * (D(p["mark"]) - D(p["price"]))
        equity += change
        rule = key.split("/")[0]
        pnl[rule] = pnl.get(rule, D(0)) + change
        if change <= -D(capital) / 100:
            p.setdefault("stop", stamp)
    s["equity"] = str(equity)
    s["peak"] = str(max(D(s["peak"]), equity))
    for field, period, limit in (("day", stamp // DAY, 3), ("week", (stamp // DAY + 3) // 7, 6)):
        if s[field] != period:
            s[field] = period
            s[field + "_base"] = s["equity"]
        if equity * 100 <= D(s[field + "_base"]) * (100 - limit):
            s["halted"] = True
    if equity * 100 <= D(s["peak"]) * 88:
        s["halted"] = True
    for rule, value in pnl.items():
        if value <= -D(capital) / 10 and rule not in s["locked"]:
            s["locked"].append(rule)
    for key, p in s["positions"].items():
        if s["halted"] or key.split("/")[0] in s["locked"]:
            p.setdefault("stop", stamp)


def paired(s, e):
    """Commit both simulated legs together, including during protective unwinds."""
    from .primary import carry
    result = dict(occupied=len(s["positions"]))
    spot, perp = e["spot"], e["book"]
    if not spot or not perp or spot["stream"] != e["stream"] + "/spot":
        return dict(result, reason="missing leg")
    if abs(spot["time"] - perp["time"]) > 4000:
        return dict(result, reason="asynchronous legs")
    trial = copy.deepcopy(s)
    left = {k: v for k, v in e.items() if k != "spot"}
    right = dict(left, stream=spot["stream"], book=spot, reference=None)
    if "target" in e:
        qty = D(e["target"])
        if qty:
            if "C/" + e["stream"] in s["positions"]:
                return dict(result, reason="occupied")
            pair, reason = carry(spot, perp, ACCOUNTS[e["account"]], e["rates"])
            if not pair or pair["perp"][0] != qty:
                return dict(result, reason=reason if not pair else "changed size")
        right["target"] = str(-qty)
    expected = "filled" if "target" in e else "observed"
    legs = []
    for event in (left, right):
        leg = transition(trial, event)
        if leg["reason"] != expected:
            return dict(result, reason=leg["reason"])
        legs.append(leg)
    s.update(trial)
    if expected == "filled" and not D(e["target"]):
        s["trades"] -= 1
    return dict(legs[0], spot=legs[1])


def transition(s, e):
    """Apply one observation or target. Return a decision even on rejection."""
    if "spot" in e:
        return paired(s, e)
    if "rejected" in e:
        return dict(occupied=len(s["positions"]), reason=e["rejected"])
    account, rule, stream, stamp = (e[k] for k in ("account", "rule", "stream", "ledger"))
    capital = ACCOUNTS[account]
    key = rule + "/" + stream
    positions = s["positions"]
    pos = positions.get(key)
    risk(s, stamp, capital)
    result = dict(occupied=len(positions), reason="observed")
    if "withdrawn" in e:
        if pos:
            pos.setdefault("stop", stamp)
        return dict(result, reason="validation withdrawn")
    if not stream.startswith(account.split("/")[0] + "/"):
        return dict(result, reason="venue")
    if "rate" in e:
        if e["due"] <= e["known"] <= stamp:
            payment = -D(e["inventory"]) * D(e["settlement"]) * D(e["rate"])
            s["funding"] = str(D(s["funding"]) + payment)
            s["cash"] = str(D(s["cash"]) + payment)
            s["pnl"][rule] = str(D(s["pnl"].get(rule, 0)) + payment)
            risk(s, stamp, capital)
        return result
    book = e.get("book")
    if not book or book["stream"] != stream or not (
            e["confirmed"] < book["time"] <= book["received"] <= stamp
            and stamp - book["time"] < 4000):
        return dict(result, reason="missing or stale quote")
    bids, asks = book["levels"]
    mid = (D(bids[0][0]) + D(asks[0][0])) / 2
    if pos:
        pos.update(mark=str(mid), marked=book["time"])
        risk(s, stamp, capital)
    if "target" not in e:
        return result
    current = D(pos["qty"]) if pos else D(0)
    target = D(e["target"])
    if current and target * current < 0:
        target = D(0)
    reducing = abs(target) < abs(current)
    if not reducing:
        if s["halted"] or rule in s["locked"] or e.get("paused") or any(
                "stop" in p or stamp - p["marked"] > 30000 for p in positions.values()):
            return dict(result, reason="risk pause")
        if not pos and len(positions) >= 3:
            return dict(result, reason="capacity")
        if stamp - e["confirmed"] > 15000:
            return dict(result, reason="observation gap")
    try:
        qty, price, mid, fee = plan(book, target - current, reducing)
    except ValueError as exc:
        return dict(result, reason=str(exc))
    after = current + qty
    if not reducing:
        limit = min(D(capital), D(s["equity"]))
        other = sum(abs(D(v["qty"]) * D(v["mark"])) for k, v in positions.items() if k != key)
        value = abs(after) * max(price, mid)
        if value > limit / 5 or value + other > limit * D(".6"):
            return dict(result, reason="exposure")
    cost = (price - mid) * qty
    wait = (mid - D(e.get("reference") or mid)) * qty
    gross = -qty * (price - D(pos["price"])) if reducing else D(0)
    if after:
        basis = D(pos["price"]) if reducing else (
            current * D(pos["price"] if pos else 0) + qty * price) / after
        p = positions.setdefault(key, dict(opened=book["received"]))
        if e.get("source"):
            p["source"] = e["source"]
        p.update(qty=str(after), price=str(basis), mark=str(mid), marked=book["time"])
    else:
        del positions[key]
        s["trades"] += 1
    for field, delta in (("cash", gross - fee), ("fees", fee), ("gross", gross),
                         ("spread", cost), ("waiting", wait)):
        s[field] = str(D(s[field]) + delta)
    s["pnl"][rule] = str(D(s["pnl"].get(rule, 0)) + gross - fee)
    risk(s, stamp, capital)
    return dict(result, reason="filled", quantity=str(qty), price=str(price), fee=str(fee),
                fill=book["received"], quote=book["time"], spread=str(cost), waiting=str(wait))


def ledger(path):
    db = sqlite3.connect(path)
    db.execute("pragma journal_mode=WAL")
    db.executescript("""
        create table if not exists events(seq integer primary key, account text, id text,
            stamp integer, request blob, decision text, unique(account,id));
        create index if not exists by_account on events(account,stamp);
        create table if not exists balances(account text primary key, state text);
        create table if not exists reports(account text, day integer, result text,
            primary key(account,day));
        create table if not exists equity(account text, day integer, opening text,
            realized text, fees text, funding text, change_marks text, flows text,
            ending text, residual text, primary key(account,day));
    """)
    return db


def balance(db, account):
    row = db.execute("select state from balances where account=?", (account,)).fetchone()
    return json.loads(row[0]) if row else initial(ACCOUNTS[account])


def apply(db, e):
    account = e["account"]
    with db:
        db.execute("begin immediate")
        previous = db.execute("select decision from events where account=? and id=?",
                              (account, e["id"])).fetchone()
        if previous:
            return json.loads(previous[0])
        last = db.execute("select max(stamp) from events where account=?", (account,)).fetchone()[0]
        if last and last > e["ledger"]:
            raise ValueError("ledger clock reversed")
        state = balance(db, account)
        result = transition(state, e)
        db.execute("insert into events(account,id,stamp,request,decision) values(?,?,?,?,?)",
                   (account, e["id"], e["ledger"], zlib.compress(json.dumps(e).encode()), json.dumps(result)))
        db.execute("insert or replace into balances values(?,?)", (account, json.dumps(state)))
    return result


def backtest(events, account):
    state = initial(ACCOUNTS[account])
    seen = set()
    for e in events:
        if e["account"] == account and e["id"] not in seen:
            transition(state, e)
            seen.add(e["id"])
    return state


def reconcile(db, account, day=None):
    state = initial(ACCOUNTS[account])
    opening = state.copy()
    count = 0
    for stamp, raw, recorded in db.execute(
            "select stamp,request,decision from events where account=? order by seq", (account,)):
        if day is not None and stamp >= (day + 1) * DAY:
            break
        decision = transition(state, json.loads(zlib.decompress(raw)))
        if decision != json.loads(recorded):
            raise ValueError("decision mismatch")
        if day is not None and stamp < day * DAY:
            opening = state.copy()
        else:
            count += 1
    actual = balance(db, account)
    if day is None and state != actual:
        raise ValueError("ledger mismatch")
    if day is None or not count:
        return
    def delta(k):
        return D(state[k]) - D(opening[k])
    marks = delta("equity") - delta("cash")
    error = (abs(D(state["equity"]) - D(actual["equity"])) * 10000 /
             D(opening["equity"])) if D(opening["equity"]) > 0 else D("Infinity")
    fresh = all(0 <= (day + 1) * DAY - p["marked"] <= 30000
                for p in actual["positions"].values())
    with db:
        ok = close_day(db, account, day, opening["equity"], delta("gross"), delta("fees"),
                       delta("funding"), marks, 0, actual["equity"])
        report = dict(events=count, bps=str(error), reconciled=ok and fresh and error <= 5 and state == actual,
                      attribution={k: str(delta(k)) for k in ("gross", "fees", "funding", "spread", "waiting")})
        db.execute("insert into reports values(?,?,?)", (account, day, json.dumps(report)))
