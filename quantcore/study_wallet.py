"""Anonymized direction and execution measurements for the fixed cohort."""

import json
import math
import time
from collections import Counter, defaultdict, deque
from contextlib import closing
from decimal import Decimal as D
from pathlib import Path

from p28.feeds import INFO, read, COINS
from .backfill import WALLET
from .development_sources import atomic
from .history import DAY, digest, reader
from .execution import ACCOUNTS, quote, plan
from .primary import B, clusters
from .study_series import register

HORIZONS = (15,60,240)
VARIANTS = tuple(f"{name}-{h}" for name in ("direct","consensus") for h in HORIZONS)+("sized-60",)
WINDOW = 60000


def cohort():
    people = json.loads(Path("/watch.json").read_bytes())["people"]
    with closing(reader("/legacy/tracking.sqlite")) as db:
        for i in ("cohort","p46"):
            people += json.loads(db.execute("select body from snapshots where id=?",(i,)).fetchone()[0])
    result = {x["address"].lower():digest(x["alias"]) for x in people}
    if len(result)!=100 or len(set(result.values()))!=100:
        raise ValueError("fixed roster")
    return result


def normalized(old, current, equity):
    if not math.isfinite(equity) or equity<=0:
        return {}
    result = {}
    for coin,(qty,notional) in current.items():
        prev = (old or {}).get(coin,(0,0))[0]
        if qty and math.isfinite(qty) and 0<notional<math.inf:
            result[coin] = [1 if qty>0 else -1, min(1,notional/equity),
                            min(1,abs(qty-prev)/max(abs(prev),abs(qty))) if old is not None else None]
    return result


def reconstruct(rows,lo,hi):
    # Reconstruct each reported position transition locally, without assuming
    # that the first position is zero or that fills are a complete history.
    counts = Counter()
    seen = set()
    for r in rows:
        if r["coin"] not in COINS or not lo<=r["time"]<hi:
            continue
        key = (r["coin"],r["tid"])
        if key in seen:
            counts["duplicate"] += 1
            continue
        seen.add(key)
        start,size = D(r["startPosition"]),D(r["sz"])
        if not start.is_finite() or not size.is_finite() or size<=0 or r["side"] not in ("A","B"):
            raise ValueError("fill")
        end = start+(size if r["side"]=="B" else -size)
        kind = ("entry" if not start else "exit" if not end else "flip" if start*end<0
                else "increase" if abs(end)>abs(start) else "reduce")
        counts[kind] += 1
    counts["capped"] = int(len(rows)>=2000)
    return dict(counts)


def archive_sample(root,address,source,now):
    path = root/"public-transitions.json"
    data = json.loads(path.read_bytes()) if path.exists() else {}
    if source in data:
        return
    lo = WALLET*DAY
    rows = read(INFO,dict(type="userFillsByTime",user=address,startTime=lo,endTime=now-1))
    data[source] = dict(known=time.time_ns()//1000000,until=now,counts=reconstruct(rows,lo,now))
    atomic(path,data)


def sample(root):
    # Reuse the same public endpoint and cohort. Never persist addresses or account balances.
    prior = {}
    while True:
        try:
            roster = cohort()
            path = root/"roster.json"
            identity = digest(sorted(roster.values()))
            if path.exists() and json.loads(path.read_bytes())["identity"]!=identity:
                raise ValueError("cohort changed")
            if not path.exists():
                atomic(path,dict(identity=identity,size=100,known=time.time_ns()//1000000))
            for address,source in roster.items():
                time.sleep(15)
                try:
                    data = read(INFO,dict(type="clearinghouseState",user=address))
                    now = time.time_ns()//1000000
                    if not 0<=now-data["time"]<10000:
                        continue
                    positions = {x["coin"]:(float(x["szi"]),float(x["positionValue"]))
                                 for x in (a["position"] for a in data["assetPositions"]) if x["coin"] in COINS}
                    ratios = normalized(prior.get(source),positions,float(data["marginSummary"]["accountValue"]))
                    prior[source] = positions
                    with (root/f"weights-{now//DAY}.jsonl").open("a") as out:
                        out.write(json.dumps([now,source,ratios],allow_nan=False)+"\n")
                    try:
                        archive_sample(root,address,source,now)
                    except Exception as exc:
                        print("transition unavailable",type(exc).__name__,flush=True)
                except Exception as exc:
                    print("sample unavailable",type(exc).__name__,flush=True)
                    time.sleep(45)
        except Exception as exc:
            print("cohort unavailable",type(exc).__name__,flush=True)
            time.sleep(300)


def weights(root,day):
    for d in (day-1,day):
        path = root/f"weights-{d}.jsonl"
        if path.exists():
            for line in path.read_text().splitlines():
                try:
                    yield json.loads(line)
                except ValueError:
                    continue


def candidates(db,day,samples,stats,lo=None,hi=None):
    start = day*DAY if lo is None else lo
    end = (day+1)*DAY if hi is None else hi
    cutoff = day*DAY
    groups = clusters(db.execute("""select source,coin,side,event from signals
        where known>=? and known<? and confirmed<? and event<=receipt and receipt<=confirmed
        and kind in ('Neu','Wechsel')""",(cutoff-B["history_days"]*DAY,cutoff,cutoff)))
    snapshots = deque(sorted(samples))
    recent = {}
    votes = defaultdict(dict)
    seen = set()
    rows = db.execute("""select id,source,coin,kind,side,event,receipt,confirmed,known
          from signals where known>=? and known<? order by max(known,confirmed),rowid""",
          (start-WINDOW-15000,end))
    for uid,source,coin,kind,side,event,receipt,confirmed,known in rows:
        if uid in seen:
            stats["duplicates"]+=1
            continue
        seen.add(uid)
        if None in (event,receipt,confirmed,known) or not event<=receipt<=confirmed:
            stats["invalid"]+=1
            continue
        t = max(known,confirmed)
        if not start-WINDOW<=t<end:
            continue
        if t>=start:
            stats["events"]+=1
            stats["adjusted"]+=int(known<confirmed)
        while snapshots and snapshots[0][0]<=t:
            at,name,items = snapshots.popleft()
            recent[name] = (at,items)
        pool = votes[coin]
        for name in list(pool):
            if t-pool[name][0]>=WINDOW:
                del pool[name]
        if kind in B["exit"]:
            pool.pop(source,None)
            continue
        if side not in (-1,1) or t-event>15000:
            stats["delayed"]+=1
            continue
        if kind=="Mehr":
            if source in pool and pool[source][1]==side:
                pool[source][2] = min(1,pool[source][2]*1.1)
            continue
        if kind not in B["entry"]:
            continue
        stamp,items = recent.get(source,(0,{}))
        info = items.get(coin)
        weight = .5
        if info and info[0]==side and t-stamp<1800000 and info[2] is not None:
            weight = min(1,.5+.25*info[1]+.25*info[2])
            stats["weighted"]+=1
        else:
            stats["missing_weight"]+=1
        pool[source] = [t,side,weight/(1+(t-event)/2000)]
        if t<start:
            continue
        yield uid,coin,side,t,"direct",t-event
        independent = {}
        for name,(_,direction,w) in pool.items():
            group = groups.get(name,name)
            if group not in independent or abs(independent[group])<w:
                independent[group] = direction*w
        if sum(x*side>0 for x in independent.values())>=2 and sum(independent.values())*side>0:
            yield uid,coin,side,t,"consensus",t-event


def outcome(db,account,coin,side,t,horizon,delay=0,mode="",reasons=None):
    def reject(why):
        if reasons is not None:
            reasons[why] += 1
        return None
    stream = account.split("/")[0]+"/"+coin
    start = t+delay
    entry = quote(db,stream,start,start+15000)
    if not entry:
        return reject("entry")
    end = entry["received"]+horizon*60000
    exit_book = quote(db,stream,end,end+15000)
    if not exit_book:
        return reject("exit")
    budget = D(ACCOUNTS[account])*(D(".15") if mode=="sized" else D(".10"))
    try:
        qty,px,mid,fee = plan(entry,side*budget/D(entry["levels"][1][0][0]))
        other,close,mark,exit_fee = plan(exit_book,-qty,True)
    except ValueError as exc:
        return reject(str(exc))
    if qty!=-other:
        return reject("partial exit")
    interval = entry["rules"]["interval"]
    n = exit_book["received"]//interval-entry["received"]//interval
    rates = list(db.execute("""select rate,known from payments where stream=? and due>? and due<=?""",
                            (stream,entry["received"],exit_book["received"])))
    if len(rates)!=n:
        return reject("funding")
    funding = -qty*mid*sum(D(x) for x,_ in rates)
    gross = qty*(mark-mid)
    net = qty*(close-px)-fee-exit_fee+funding
    known = max([exit_book["received"]]+[u for _,u in rates])
    return float(gross/budget),float(net/budget),known,entry["received"]-t


def measure(db,day,root):
    stats = Counter()
    groups = defaultdict(list)
    checks = defaultdict(Counter)
    available = db.execute("select 1 from books where slot>=? and slot<? limit 1",
                           (day*8640,(day+1)*8640)).fetchone()
    for uid,coin,side,t,mode,lag in candidates(db,day,weights(root,day),stats):
        stats[mode]+=1
        if not available:
            stats["unresolved"]+=len(ACCOUNTS)*(len(HORIZONS)+int(mode=="consensus"))
            continue
        for account in ACCOUNTS:
            cases = [(mode,h) for h in HORIZONS]
            if mode=="consensus":
                cases.append(("sized",60))
            for style,h in cases:
                name = account+"/"+style+"-"+str(h)
                report = checks[name]
                report["signals"] += 1
                result = outcome(db,account,coin,side,t,h,mode=style,reasons=report)
                if result and result[2]<(day+1)*DAY:
                    groups[name].append(result)
                    report["executed"] += 1
                    report["lag_ms"] += result[3]
                    if style=="consensus" and h==60:
                        later = outcome(db,account,coin,side,t,h,delay=5000)
                        if later and later[2]<(day+1)*DAY:
                            report["simulated_5s"] += 1
                            report["delta_net"] += later[1]-result[1]
                else:
                    stats["unresolved"]+=1
    summary = {}
    for k,rows in groups.items():
        net = [r[1] for r in rows]
        summary[k] = dict(n=len(rows),gross=sum(r[0] for r in rows),net=sum(net),
                          best=sorted(net,reverse=True)[:2],execution=sum(r[3] for r in rows))
    return dict(counts=dict(stats), outcomes=summary, checks=checks)


def edge(days,account,mode,h,day):
    key = account+"/"+mode+"-"+str(h)
    rows = [v["outcomes"][key] for d,v in days.items() if int(d)<day and key in v["outcomes"]]
    n = sum(r["n"] for r in rows)
    if n<10 or len(rows)<3:
        return None
    top = sorted([x for r in rows for x in r["best"]],reverse=True)[:2]
    return (sum(r["net"] for r in rows)-sum(top))/(n-2)


def run(root):
    spec = register(root,"B",VARIANTS,["study_wallet.py"])
    path = root/"B-screen.json"
    data = json.loads(path.read_bytes()) if path.exists() else {}
    if data.get("method")!=spec["method"]:
        data = dict(spec,days={})
    today = (time.time_ns()//1000000-900000)//DAY
    with closing(reader("/history/history.sqlite")) as db:
        for day in range(WALLET,today):
            if str(day) not in data["days"]:
                data["days"][str(day)] = measure(db,day,root)
    data["stamp"] = time.time_ns()//1000000
    atomic(path,data)
    return data
