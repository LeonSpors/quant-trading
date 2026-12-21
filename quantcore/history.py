"""Private projection of released gateway observations. All clocks in UTC ms."""

import hashlib
import json
import sqlite3
from decimal import Decimal
from pathlib import Path

DAY = 86400000


def reader(path):
    db = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    db.execute("pragma query_only=ON")
    return db


def archive(path):
    db = sqlite3.connect(path, timeout=15)
    db.execute("pragma journal_mode=WAL")
    db.executescript("""
        create table if not exists checkpoint(seq integer primary key);
        insert into checkpoint select 0 where not exists(select 1 from checkpoint);
        create table if not exists signals(
            id text primary key, source text, coin text, kind text, side integer,
            event integer, receipt integer, confirmed integer, known integer, price text);
        create index if not exists match_signal on signals(source,confirmed);
        create index if not exists timeline on signals(known);
        create table if not exists decisions(
            account text, signal text references signals, reason text not null,
            occupied integer, decided integer, primary key(account,signal));
        create table if not exists entries(
            seq integer primary key, account text, source text, confirmed integer,
            quote integer, ledger integer, size text, signal text references signals,
            status text, price text, fill integer);
        create index if not exists pending on entries(account,status);
        create table if not exists rounds(
            seq integer primary key, account text, source text, coin text,
            closed integer, known integer, net real, gross real, fee real,
            spread real, funding real);
        create index if not exists selection on rounds(account,known);
        create table if not exists equity(
            account text, day integer, opening text, realized text, fees text,
            funding text, change_marks text, flows text, ending text, residual text,
            primary key(account,day));
        create table if not exists marks(
            account text, day integer, observed integer, equity text, cash text,
            fees text, funding text, booked text, stale integer, primary key(account,day));
    """)
    db.execute("pragma foreign_keys=ON")
    return db


def digest(*values):
    return hashlib.sha256(json.dumps(values, separators=(",", ":")).encode()).hexdigest()


def ingest(db, seq, known, e):
    if "signal" in e:
        x = e["signal"]
        key = digest(x["alias"], x["coin"], x["kind"], x["direction"], x["stamp"], x.get("first"))
        db.execute("insert or ignore into signals values(?,?,?,?,?,?,?,?,?,?)",
                   (key, digest(x["alias"]), x["coin"], x["kind"], x["direction"],
                    x["stamp"], x.get("seen"), x["checked"], known, x.get("px")))
    elif "analysis" in e and e["label"] == "Einzelwallet":
        x = e["analysis"]
        db.execute("insert into rounds values(?,?,?,?,?,?,?,?,?,?,?)",
                   (seq, e["portfolio"], digest(x["alias"]), x["coin"], x["time"],
                    known, x["net"], x["gross"], x["fees"], x["spread"], x["funding"]))
    elif "fill" in e:
        x = e["fill"]
        db.execute("insert into entries values(?,?,?,?,?,?,?,null,'pending',null,null)",
                   (seq, x["portfolio"] + "/" + x["label"], digest(x["alias"]),
                    x["checked"], x["quote"], x["ledger"], x["size"]))
    elif e.get("trial", {}).get("position"):
        t = e["trial"]
        p = t["position"]
        account = e["portfolio"] + "/" + t["label"]
        row = db.execute("""select seq,source,confirmed,size,quote from entries
            where account=? and status='pending' order by seq desc limit 1""", (account,)).fetchone()
        if not row:
            return
        entry, source, checked, size, quote = row
        if source != digest(p["alias"]) or Decimal(size) != Decimal(p["qty"]) or quote != e["at"]:
            return
        matches = db.execute("""select id from signals where source=? and confirmed=?
            and coin=? and side=? and kind in ('Neu','Mehr','Wechsel')""",
            (source, checked, p["coin"], 1 if Decimal(size) > 0 else -1)).fetchall()
        signal = matches[0][0] if len(matches) == 1 else None
        db.execute("update entries set signal=?,status=?,price=?,fill=? where seq=?",
                   (signal, "linked" if signal else "unresolved", p["price"], e["at"], entry))


def sync(db, source, limit=2000):
    cursor = db.execute("select seq from checkpoint").fetchone()[0]
    rows = source.execute("select seq,stamp,body from journal where seq>? order by seq limit ?",
                          (cursor, limit)).fetchall()
    if not rows:
        if (source.execute("select max(seq) from journal").fetchone()[0] or 0) < cursor:
            raise ValueError("source rewound")
        return 0
    with db:
        for seq, stamp, body in rows:
            if seq != cursor + 1:
                raise ValueError("journal gap")
            event = json.loads(body)
            ingest(db, seq, stamp, event.get("p48", event.get("p54", {})))
            cursor = seq
        db.execute("update checkpoint set seq=?", (cursor,))
    return len(rows)


def screen(db, account, now):
    cutoff = now // DAY * DAY
    history = {}
    for source, closed, net, fee in db.execute("""select source,closed,net,fee from rounds
            where account=? and known<? and closed<? order by closed,seq""", (account, cutoff, cutoff)):
        history.setdefault(source, []).append((closed // DAY, net, fee))
    for source, rows in history.items():
        days, gains, fees = zip(*rows)
        split = len(rows) * 2 // 3
        net = sum(gains)
        robust = net - sum(sorted((g for g in gains if g > 0), reverse=True)[:2])
        reasons = [reason for reason, failed in (
            ("sample", len(rows) < 10), ("days", len(set(days)) < 3),
            ("top two", robust <= 0), ("split", min(sum(gains[:split]), sum(gains[split:])) <= 0),
            ("fees", sum(fees) >= net)) if failed]
        yield dict(source=source, count=len(rows), net=net, robust=robust, reasons=reasons)


def close_day(db, account, day, opening, realized, fees, funding, change_marks, flows, ending):
    values = [Decimal(str(x)) for x in (opening, realized, fees, funding, change_marks, flows, ending)]
    if not all(x.is_finite() for x in values):
        raise ValueError("missing mark")
    start, gross, cost, carry, marks, cash, end = values
    residual = abs(end - (start + gross - cost + carry + marks + cash))
    db.execute("insert into equity values(?,?,?,?,?,?,?,?,?,?)",
               (account, day, *map(str, values), str(residual)))
    return residual < Decimal("0.01")


def snapshot(db, accounts, stamp):
    """Keep the last observed marked state. Reconcile against closed trade totals."""
    day = stamp // DAY
    for a in accounts:
        key = a["portfolio"] + "/" + a["label"]
        booked = Decimal(str(a["profits"])) + Decimal(str(a["losses"]))
        if a["position"]:
            booked += Decimal(a["cash"]) - Decimal(a["base"])
        stale = bool(a["position"] and (not 0 <= stamp - a["stamp"] < 10000
                                        or a["reason"] == "Funding offen"))
        db.execute("insert or replace into marks values(?,?,?,?,?,?,?,?,?)",
                   (key, day, stamp, a["equity"], a["cash"], a["fees"],
                    a["funding"], str(booked), stale))
        if db.execute("select 1 from equity where account=? and day=?", (key, day - 1)).fetchone():
            continue
        rows = db.execute("""select day,observed,equity,cash,fees,funding,booked from marks
            where account=? and day between ? and ? and stale=0 order by day""",
            (key, day - 2, day - 1)).fetchall()
        if len(rows) != 2 or any((d + 1) * DAY - t > 15000 for d, t, *_ in rows):
            continue
        (start, cash, fees, funding, pnl), (end, balance, cost, carry, net) = (
            map(Decimal, row[2:]) for row in rows)
        gross = net - pnl + cost - fees + carry - funding
        close_day(db, key, day - 1, start, gross, cost - fees, funding - carry,
                  (end - balance) - (start - cash), 0, end)
