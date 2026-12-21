"""Released diagnostics. Model returns never enter lifecycle evidence."""

import json
import time
import zlib
from collections import defaultdict, deque
from contextlib import closing
from pathlib import Path

from .backfill import FIRST, END, WALLET, HOUR, collect, database
from .execution import ACCOUNTS, quote
from .history import DAY, digest, reader, archive
from .primary import A, B, C, trend, clusters, wallet
from .research import selection
from .validation_stats import metrics
from .workload import deployment

ROOT = Path("/data")


def daily_data(db, venue):
    bars, rates, audit = {}, {}, {}
    interval = 8 if venue == "Bybit" else 1
    for coin in A["assets"]:
        stream = venue + "/" + coin
        for key in (stream, stream+"/spot"):
            data = {t: (o,c) for t,o,c in db.execute(
                "select day,opening,closing from bars where stream=? order by day", (key,))}
            bars[key] = data
            audit[key] = dict(days=len(data), first=min(data,default=None), last=max(data,default=None),
                              holes=max(data)-min(data)+1-len(data) if data else None)
        days = defaultdict(list)
        for t, rate in db.execute("select due,rate from funding where stream=? order by due", (stream,)):
            days[t//DAY].append((t,rate))
        rates[stream] = {d: sum(x[1] for x in rows) for d, rows in days.items()
                         if [t//HOUR % 24 for t,_ in rows] == list(range(0,24,interval))}
        audit[stream].update(funding_days=len(rates[stream]), incomplete=len(days)-len(rates[stream]))
    return bars, rates, audit


def model(bars, rates, rule, lag, cost):
    closes = {s: {k: v[1] for k,v in rows.items()} for s,rows in bars.items()}
    legs = list(rates)
    rows = []
    missing = 0
    positions = {}
    for d in range(FIRST, END-1):
        pnl = carry = fees = 0
        closed = []
        targets = {}
        decision = d-lag
        for s in legs:
            spot = s+"/spot"
            if not (d in bars[s] and d+1 in bars[s] and d in rates[s]):
                break
            opening, end = bars[s][d][0], bars[s][d+1][0]
            if rule == "A":
                weight = trend(closes[s], decision*DAY)
                if weight is None:
                    break
                targets[s] = weight
                pnl += weight * (end/opening-1)
                carry -= weight * rates[s][d]
                prior = positions.get(s, 0)
                fees += abs(weight-prior)*cost
                if prior and prior*weight <= 0:
                    closed.append((s,0))
            else:
                prev = decision-1
                if (prev not in rates[s] or prev not in bars[s] or
                        not {prev,d,d+1}.issubset(bars[spot])):
                    break
                projection = rates[s][prev]
                basis = bars[s][prev][1] / bars[spot][prev][1] - 1
                if min(projection, projection+basis) <= 4*cost:
                    continue
                cash, unwind = bars[spot][d][0], bars[spot][d+1][0]
                qty = min(C["max_weight"]/cash, .5/(cash+opening*C["margin"]))
                net_move = qty*((unwind-cash)+(opening-end))
                pnl += net_move
                carry += qty*opening*rates[s][d]
                fees += qty*(cash+opening+unwind+end)*cost
                closed.append((s,net_move))
        else:
            positions = targets
            rows.append(dict(day=d, gross=pnl, net=pnl+carry-fees, funding=carry, fees=fees, closed=closed))
            continue
        if rows:
            missing += 1
            if positions:
                rows[-1]["net"] -= cost * sum(map(abs, positions.values()))
                rows[-1]["fees"] += cost * sum(map(abs, positions.values()))
            positions = {}
    if positions:
        charge = cost*sum(map(abs,positions.values()))
        rows[-1]["fees"] += charge
        rows[-1]["net"] -= charge
    return dict(first=rows[0]["day"] if rows else None, last=rows[-1]["day"] if rows else None,
                missing=missing, full=metrics(rows), validation=metrics(rows[len(rows)*7//10:]))


def diagnostics(db):
    result = {}
    for venue in ("Bybit", "Hyperliquid"):
        bars, rates, audit = daily_data(db, venue)
        reports = {}
        for rule in ("A","C"):
            reports[rule] = {name: model(bars,rates,rule,lag,fee)
                             for name,lag,fee in (("base",0,.002),("double",0,.004),("late",1,.002))}
        result[venue] = dict(audit=audit, reports=reports, fingerprint=digest(bars,rates))
    return result


def wallet_diagnostic(history, end):
    """Use only the released cohort journal. No hindsight roster or invented quotes."""
    end = min(end, WALLET+3)
    results = {a: dict(signals=0, eligible=0, candidates=0, missing=0, invalid=0) for a in ACCOUNTS}
    seen = set()
    for day in range(WALLET, end):
        start = day*DAY
        groups = clusters(history.execute("""select source,coin,side,event from signals
            where known>=? and known<? and confirmed<? and event<=receipt and receipt<=confirmed
            and kind in ('Neu','Wechsel')""", (WALLET*DAY,start,start)))
        screens = selection(history, start)
        for account, allowed in screens.items():
            results[account]["eligible"] = max(results[account]["eligible"],len(allowed))
        recent = deque()
        for source,coin,side,kind,t,receipt,confirmed,known in history.execute(
                """select source,coin,side,kind,event,receipt,confirmed,max(known,confirmed)
                from signals where known>=? and known<? order by max(known,confirmed),rowid""",
                (start,start+DAY)).fetchall():
            if known >= start+DAY:
                continue
            seen.add(source)
            if receipt is None or not t <= receipt <= confirmed:
                for r in results.values():
                    r["invalid"] += 1
                continue
            event = dict(source=source,coin=coin,side=side,kind=kind,confirmed=confirmed,known=known)
            while recent and recent[0]["known"] < known-B["window_ms"]:
                recent.popleft()
            recent.append(event)
            for account, allowed in screens.items():
                r = results[account]
                r["signals"] += 1
                if source not in allowed or kind not in B["entry"]:
                    continue
                stream = account.split("/")[0]+"/"+coin
                book = quote(history, stream, known-4000, known)
                if not book:
                    r["missing"] += 1
                    continue
                bid,ask = (float(x[0][0]) for x in book["levels"])
                cost = ACCOUNTS[account]*B["max_weight"]*(2*(ask-bid)/(ask+bid)+2*book["rules"]["bps"]/10000)
                target,_ = wallet(event,recent,groups,allowed,allowed[source],cost,False)
                r["candidates"] += int(bool(target))
    return dict(observed=len(seen), accounts=results, start=WALLET, end=end,
                limitation="No independent historical roster or complete receipt and book history")


def released_wallets(src, end):
    with closing(archive(":memory:")) as db:
        for table, n in (("rounds",11), ("signals",10)):
            rows = src.execute(f"select * from {table} where known>=? and known<? order by rowid",
                               (WALLET*DAY, min(end,WALLET+3)*DAY))
            db.executemany(f"insert into {table} values({','.join('?'*n)})",rows)
        from .collector import setup
        setup(db)
        for table, clock, n in (("rules","known",3),("books","received",5)):
            rows = src.execute(f"select * from {table} where {clock}>=? and {clock}<?",
                               (WALLET*DAY,min(end,WALLET+3)*DAY))
            db.executemany(f"insert into {table} values({','.join('?'*n)})",rows)
        return wallet_diagnostic(db,end)


def depth_quality(db):
    pairs = {}
    for coin in A["assets"]:
        stream = "Bybit/"+coin
        usable = 0
        for t, u, p, s in db.execute("""select a.quoted,b.quoted,a.body,b.body from depth a
                join depth b on a.day=b.day where a.stream=? and b.stream=?""", (stream,stream+"/spot")):
            if abs(t-u) > 4000:
                continue
            sides = [side for data in (p,s) for side in json.loads(zlib.decompress(data))]
            if min(sum(float(px)*float(sz) for px,sz in side) for side in sides) >= 100:
                usable += 1
        pairs[coin] = usable
    return pairs


def publish(db, summary, root=ROOT):
    summary["paired_open_samples"] = depth_quality(db)
    summary["coverage"] = {stream: dict(days=n, funding_records=m) for stream,n,m in db.execute(
        """select stream,count(*),(select count(*) from funding f where f.stream=b.stream)
           from bars b group by stream""")}
    summary["archive"] = {stream: dict(listed=n, sampled=m) for stream,n,m in db.execute(
        """select f.stream,count(*),count(d.day) from files f left join depth d
           on f.stream=d.stream and f.day=d.day group by f.stream""")}
    summary["stamp"] = time.time_ns()//1000000
    tmp = root/"summary.tmp"
    tmp.write_text(json.dumps(summary,allow_nan=False))
    tmp.replace(root/"summary.json")
    Path("/tmp/heartbeat").touch()


def main():
    with closing(database(ROOT/"public.sqlite")) as db:
        while True:
            try:
                with closing(reader("/history/history.sqlite")) as src:
                    summary = dict(wallet=released_wallets(src,time.time_ns()//1000000//DAY),
                                   venues=diagnostics(db), eligible=False)
                def update():
                    n = db.execute("select count(*) from completed").fetchone()[0]
                    if n != summary.get("sources"):
                        summary.update(sources=n, venues=diagnostics(db))
                    publish(db,summary)
                update()
                collect(db,update)
            except Exception as exc:
                print("historical import incomplete",type(exc).__name__,flush=True)
            time.sleep(3600)


if __name__ == "__main__":
    import sys
    if len(sys.argv) == 3:
        obj = deployment("market-archive","quantcore.historical_study",*sys.argv[1:],[
            ("history","/srv/quant/live/paper-history","/history",True),
            ("cache","/srv/quant/live/market-archive","/data",False)])
        pod = obj["spec"]["template"]["spec"]
        pod["terminationGracePeriodSeconds"] = 5
        worker = pod["containers"][0]
        worker["readinessProbe"]["exec"]["command"][-1] = (
            "import os,time; assert time.time()-os.stat('/tmp/heartbeat').st_mtime<4500")
        worker["resources"]["limits"]["memory"] = "1Gi"
        print(json.dumps(obj))
    else:
        main()
