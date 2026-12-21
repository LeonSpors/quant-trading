"""Private forward research. No strategy can bypass the evidence gates."""

import json
import sqlite3
import sys
import time
from decimal import Decimal as D
from pathlib import Path

from p28.feeds import INFO, bybit, read
from .collector import now, record, setup
from .diagnostic import diagnostic
from .execution import ACCOUNTS, quote
from .history import DAY, digest, reader, screen
from .lifecycle import advance, review
from .handoff import MOUNT, approved, enqueue, validations
from .primary import A, B, C, REGISTER, carry, clusters, trend, wallet
from .workload import deployment

ROOT = Path("/data")


def instruments():
    meta = read(INFO, dict(type="spotMeta"))
    tokens = {x["index"]: x for x in meta["tokens"]}
    result = {}
    for coin in C["assets"]:
        symbol = coin + "USDC"
        item = bybit("instruments-info?category=spot&symbol=" + symbol)["list"][0]
        if item["symbol"] != symbol or item["status"] != "Trading":
            raise ValueError("spot pair")
        lot = item["lotSizeFilter"]
        result["Bybit/" + coin] = dict(symbol=symbol, step=lot["basePrecision"],
            size=lot["minOrderQty"], minimum=lot["minOrderAmt"], bps=25)
        pair = next(x for x in meta["universe"] if
                    [tokens.get(i, {}).get("name") for i in x["tokens"]] == ["U" + coin, "USDC"])
        step = D(1).scaleb(-tokens[pair["tokens"][0]]["szDecimals"])
        result["Hyperliquid/" + coin] = dict(symbol=pair["name"], step=str(step),
                                              size=str(step), minimum="10", bps=10)
    return result


def spot(stream, rules):
    symbol = rules["symbol"]
    if stream.startswith("Bybit/"):
        x = bybit("orderbook?category=spot&limit=10&symbol=" + symbol)
        if x["s"] != symbol:
            raise ValueError("spot symbol")
        return x["ts"], now(), [x["b"], x["a"]]
    x = read(INFO, dict(type="l2Book", coin=symbol))
    if x["coin"] != symbol:
        raise ValueError("spot symbol")
    return x["time"], now(), [[[r["px"], r["sz"]] for r in side[:10]] for side in x["levels"]]


def init(path):
    db = sqlite3.connect(path)
    db.execute("pragma journal_mode=WAL")
    setup(db)
    db.executescript("""
        create table if not exists decisions(account text, rule text, id text, stamp integer,
          reason text, occupied integer, target text, primary key(account,rule,id));
        create table if not exists closes(stream text,day integer,price real,stamp integer,
          primary key(stream,day));
        create table if not exists experiments(id text primary key,stamp integer,definition text);
        create table if not exists progress(id text primary key,value integer);
        create table if not exists outbox(id text primary key,confirmed integer,body text);
        create index if not exists pending_targets on outbox(confirmed);
    """)
    with db:
        db.execute("insert or ignore into experiments values(?,?,?)",
                   (digest(REGISTER), now(), json.dumps(REGISTER)))
    return db


def gate(rule, proxy):
    evidence = dict(hypothesis_written=True, variants_declared=1)
    if rule == "A" and proxy:
        x = proxy["primary"]["full"]
        evidence.update(days=x["days"], total_net=x["net"], max_drawdown=-x["drawdown"],
                        sharpe=min(x["sharpe"], proxy["late"]["full"]["sharpe"]))
    stage = "RESEARCH"
    while stage != "PAPER" and advance(stage, evidence, rule) != stage:
        stage = advance(stage, evidence, rule)
    return dict(stage=stage, eligible=approved(evidence, rule),
                failed=[x["check"] for x in review(stage, evidence, rule) if not x["passed"]])


def log(db, account, rule, signal, stamp, reason, target=None, occupied=0):
    db.execute("insert or ignore into decisions values(?,?,?,?,?,?,?)",
               (account, rule, signal, stamp, reason, occupied, None if target is None else str(target)))


def groups_at(history, stamp):
    cutoff = stamp // DAY * DAY
    return clusters(history.execute("""select source,coin,side,event from signals
        where known>=? and known<? and confirmed<? and event<=receipt and receipt<=confirmed
        and kind in ('Neu','Wechsel')""",
        (cutoff - B["history_days"] * DAY, cutoff, cutoff)))


def wallets(db, history, stamp, groups, screens, grants=None):
    row = db.execute("select value from progress where id='B'").fetchone()
    last = row[0] if row else history.execute("select coalesce(max(rowid),0) from signals").fetchone()[0]
    rows = history.execute("""select rowid,id,source,coin,kind,side,confirmed,max(known,confirmed),event,receipt,price
        from signals where rowid>? order by rowid limit 2000""", (last,)).fetchall()
    for seq, signal, source, coin, kind, side, confirmed, known, origin, seen, price in rows:
        if known > stamp:
            break
        last = seq
        event = dict(source=source, coin=coin, kind=kind, side=side, confirmed=confirmed, known=known)
        votes = [dict(zip(("source","coin","kind","side","confirmed","known"), x))
                 for x in history.execute("""select source,coin,kind,side,confirmed,max(known,confirmed) from signals
                   where known between ? and ? and rowid<=? and coin=?""",
                   (confirmed - B["window_ms"], known, last, coin))]
        for account, capital in ACCOUNTS.items():
            stream = account.split("/")[0] + "/" + coin
            eligible = screens[account]
            edge = cost = None
            if source in eligible and known // DAY == stamp // DAY and stamp - confirmed <= 15000:
                book = quote(history, stream, stamp - 4000, stamp)
                if book:
                    bids, asks = book["levels"]
                    spread = 2 * (float(asks[0][0]) - float(bids[0][0])) / (
                        float(asks[0][0]) + float(bids[0][0]))
                    cost = capital * B["max_weight"] * (spread + 2 * book["rules"]["bps"] / 10000)
                    edge = eligible[source]
            target, reason = wallet(event, votes, groups, eligible, edge, cost, kind in B["exit"])
            if seen is None or not origin <= seen <= confirmed or not price:
                reason, target = "observation gap", None
            if known // DAY != stamp // DAY or stamp - confirmed > 15000:
                reason, target = "observation gap", None
            log(db, account, "B", signal, stamp, reason, target)
            enqueue(db, grants or {}, account, "B", stream, signal, stamp, target,
                    price, origin, seen, source)
    db.execute("insert or replace into progress values('B',?)", (last,))


def selection(history, stamp):
    result = {}
    cutoff = stamp // DAY * DAY
    for account, capital in ACCOUNTS.items():
        key = ("global-" if account.startswith("Bybit") else "hl-") + str(capital)
        result[account] = {r["source"]: history.execute("""select avg(gross) from rounds
            where source=? and account=? and known<? and closed<?""",
            (r["source"], key, cutoff, cutoff)).fetchone()[0]
            for r in screen(history, key, stamp) if not r["reasons"]}
    return result


def paired_book(history, stream, t, receipt):
    """Only sample the matching interval. Execution still uses first post-confirmation depth."""
    book = quote(history, stream, max(receipt - 4000, t - 4000), receipt)
    if book and abs(book["time"] - t) < 4000:
        return book


def markets(db, history, stamp, specs, grants=None):
    for stream, spec in specs.items():
        key = stream + "/spot"
        try:
            t, receipt, depth = spot(stream, spec)
        except Exception:
            with db:
                for account in ACCOUNTS:
                    if stream.startswith(account.split("/")[0] + "/"):
                        log(db, account, "C", digest(stream, stamp), stamp, "missing leg")
            continue
        with db:
            db.execute("insert or ignore into rules values(?,?,?)", (key, stamp, json.dumps(spec)))
            if not record(db, key, t, receipt, depth):
                for account in ACCOUNTS:
                    if stream.startswith(account.split("/")[0] + "/"):
                        log(db, account, "C", digest(stream, stamp), receipt, "missing leg")
                continue
            db.execute("delete from books where slot<?", ((stamp - 35 * DAY) // 10000,))
            db.execute("delete from rules where known<?", (stamp - 35 * DAY,))
            perp = paired_book(history, stream, t, receipt)
            cash = quote(db, key, t - 1, receipt)
            day = receipt // DAY
            rates = [x[0] for x in history.execute("""select rate from payments
                where stream=? and due>? and due<=? and known<=?""", (stream, receipt - DAY, receipt, receipt))]
            if perp:
                mid = sum(float(side[0][0]) for side in perp["levels"]) / 2
                if perp["time"] // DAY == day:
                    db.execute("insert or replace into closes values(?,?,?,?)", (stream, day, mid, perp["time"]))
                if len(rates) * perp["rules"]["interval"] != DAY:
                    rates = []
            closes = dict(db.execute("""select day,price from closes where stream=?
                and (? - day) between 1 and 91 and (day+1)*? - stamp <= 30000""", (stream, day, DAY)))
            for account, capital in ACCOUNTS.items():
                if not stream.startswith(account.split("/")[0] + "/"):
                    continue
                target = trend(closes, receipt)
                daily = digest(stream, day)
                first = not db.execute("select 1 from decisions where account=? and rule='A' and id=?",
                                       (account, daily)).fetchone()
                log(db, account, "A", digest(stream, day), receipt,
                    "daily history" if target is None else "candidate", target)
                if first and target is not None:
                    enqueue(db, grants or {}, account, "A", stream, daily, receipt, target,
                            closes[day - 1], day * DAY, receipt)
                pair, reason = carry(cash, perp, capital, rates)
                log(db, account, "C", digest(stream, t), receipt, reason,
                    pair["spot"][0] if pair else None)
                if pair:
                    enqueue(db, grants or {}, account, "C", stream, digest(stream, t), receipt,
                            -pair["spot"][0], mid, t, receipt, rates=rates)


def publish(db, history, proxy, screens, stamp, grants=None):
    result = dict(stamp=stamp, proxy=proxy, roster=B["roster"], variants=len(REGISTER["variants"]),
                  rules={r["id"]: dict(name=r["name"], **gate(r["id"], proxy)) for r in REGISTER["variants"]},
                  accounts={})
    for account in ACCOUNTS:
        result["accounts"][account] = dict(screened=len(screens[account]),
            approved=[k for k in result["rules"] if (account, k) in (grants or {})], reasons={
            rule: dict(db.execute("""select reason,count(*) from decisions where account=? and rule=?
                group by reason""", (account, rule))) for rule in result["rules"]})
    tmp = ROOT / "summary.tmp"
    tmp.write_text(json.dumps(result, allow_nan=False))
    tmp.replace(ROOT / "summary.json")


def main():
    db = init(ROOT / "research.sqlite")
    history = reader("/history/history.sqlite")
    proxy_path = ROOT / "diagnostic.json"
    if not proxy_path.exists():
        tmp = proxy_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(diagnostic(), allow_nan=False))
        tmp.replace(proxy_path)
    proxy = json.loads(proxy_path.read_text())
    day = refresh = slot = -1
    while True:
        stamp = now()
        if stamp // DAY != day:
            groups, screens = groups_at(history, stamp), selection(history, stamp)
            day = stamp // DAY
        if stamp // 3600000 != refresh:
            specs = instruments()
            refresh = stamp // 3600000
        grants = validations(stamp)
        with db:
            wallets(db, history, stamp, groups, screens, grants)
        # Allow the collector to commit the current slot before the spot requests.
        if stamp // 10000 != slot and 1250 <= stamp % 10000 < 3300:
            slot = stamp // 10000
            markets(db, history, stamp, specs, grants)
            publish(db, history, proxy, screens, stamp, grants)
            Path("/tmp/heartbeat").touch()
        time.sleep(1)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        print(json.dumps(deployment("paper-rules", "quantcore.research", *sys.argv[1:], [
            MOUNT,
            ("history", "/srv/quant/live/paper-history", "/history", True),
            ("research", "/srv/quant/live/paper-rules", "/data", False),
        ])))
    else:
        main()
