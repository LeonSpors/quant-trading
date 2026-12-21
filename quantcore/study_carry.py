"""Matched spot and perpetual research with one economic risk position per pair."""

import json
import statistics
import time
from decimal import Decimal as D

from p28.feeds import INFO, bybit, read, HOUR
from .backfill import WALLET
from .development_sources import atomic, VENUES
from .execution import plan, risk
from .history import DAY
from .study_execution import Engine, historical_book
from .study_series import ASSETS, begin, finish, process

TERMS = dict(original=1, week=7, fortnight=14, month=30, dynamic=30,
             near=30, far=30, double=30, late=30)
VARIANTS = tuple(TERMS)


def bootstrap(root):
    path = root/"funding.json"
    old = json.loads(path.read_bytes()) if path.exists() else {}
    now = time.time_ns()//1000000
    if now-old.get("stamp",0)<HOUR:
        return
    start = max(WALLET*DAY, (now//DAY-8)*DAY)
    stop = now-120000
    if stop <= start:
        return
    result = {}
    for venue in VENUES:
        for coin in ASSETS:
            s = venue+"/"+coin
            if venue=="Bybit":
                symbol = coin+"PERP"
                data = bybit(f"funding/history?category=linear&symbol={symbol}&limit=200"
                             f"&startTime={start}&endTime={stop}")
                rows = [(int(r["fundingRateTimestamp"]),float(r["fundingRate"]))
                        for r in data["list"] if r["symbol"]==symbol]
            else:
                time.sleep(15)
                data = read(INFO,dict(type="fundingHistory",coin=coin,startTime=start,endTime=stop))
                rows = [(r["time"]//HOUR*HOUR,float(r["fundingRate"])) for r in data if r["coin"]==coin]
            if not rows or len(dict(rows))!=len(rows) or not all(
                    start<=t<=stop and abs(r)<1 for t,r in rows):
                raise ValueError("invalid funding")
            result[s] = sorted(rows)
    atomic(path,dict(stamp=time.time_ns()//1000000, rates=result))


def forecast(history,day,v):
    width = 1 if v=="original" else 7
    end = day-int(v=="late")
    values = [history.get(i) for i in range(end-width,end)]
    if not all(values):
        return None
    rates = [sum(x) for x in values]
    if width==1:
        return rates[0]
    # Penalize dispersion and require persistent positive payments.
    if sum(r>0 for r in rates)<5:
        return 0
    return (statistics.mean(rates)-.5*statistics.pstdev(rates))/dict(near=1.1,far=1.2).get(v,1)


def paired_plan(spot,perp,capital,projection,qty=None):
    if spot["stream"]!=perp["stream"]+"/spot" or abs(spot["time"]-perp["time"])>4000:
        raise ValueError("synchronization")
    entering = qty is None
    if entering:
        step = max(D(x["rules"]["step"]) for x in (spot,perp))
        price = max(D(x["levels"][1][0][0]) for x in (spot,perp))
        qty = (capital/D(5)/price//step)*step
    sq,sp,sm,sf = plan(spot,qty if entering else -qty,not entering)
    pq,pp,pm,pf = plan(perp,-sq,not entering)
    if sq!=-pq or abs(sq)!=qty:
        raise ValueError("delta")
    if entering:
        _,sx,_,sc = plan(spot,-qty,True)
        _,px,_,pc = plan(perp,qty,True)
        if qty*(sp+pp)+sf+pf+sc+pc>capital/2:
            raise ValueError("collateral")
        cost = sf+pf+sc+pc+qty*(sp-sx+px-pp)
        if qty*(D(str(projection))*pp+min(D(0),pm-sm))<=cost:
            raise ValueError("cost")
    return qty,sp-pp,sm-pm,sf+pf,(sp-sm+pm-pp)*sq


def mid(b):
    return sum(D(level[0][0]) for level in b["levels"])/2


class Pair(Engine):
    def cash(self,gross=0,fee=0,funding=0,spread=0):
        s = self.s
        change = gross+funding-fee
        for field,x in (("cash",change),("fees",fee),("gross",gross),("funding",funding),("spread",spread)):
            s[field] = str(D(s[field])+x)
        s["pnl"]["C"] = str(D(s["pnl"].get("C",0))+change)

    def settle(self,s,t,rate):
        pos = self.positions.get(self.key(s))
        if pos and pos["opened"]<t:
            if not 0<=t-pos["marked"]<=20000:
                self.data["gaps"]+=1
                pos.setdefault("stop",t)
                return
            amount = D(pos["qty"])*D(pos["perp"])*D(str(rate))
            pos["net"] = str(D(pos["net"])+amount)
            self.cash(funding=amount)
            risk(self.s,t,self.capital)

    def tick(self,v,spot,perp,estimate,start):
        s = perp["stream"]
        key = self.key(s)
        t = max(x["received"] for x in (spot,perp))
        if any(not 0<=t-x["time"]<4000 for x in (spot,perp)):
            return
        pos = self.positions.get(key)
        pending = self.data["pending"]
        if pos:
            pos.update(mark=str(mid(spot)-mid(perp)),marked=t,perp=str(mid(perp)))
            risk(self.s,t,self.capital)
            age = t-pos["opened"]
            if (age>=TERMS[v]*DAY or mid(perp)*D(pos["qty"])>D(self.s["equity"])/2
                    or (v in ("dynamic","near","far","late","double") and age>=DAY
                        and (estimate is None or estimate<=0))):
                pos.setdefault("stop",t)
            if "stop" not in pos:
                return
            pending[s] = [pos["stop"],0]
        if s not in pending:
            return
        after,projection = pending[s]
        if min(spot["time"],perp["time"])<=after:
            return
        if t-after>15000:
            self.data["gaps"]+=1
            if not pos:
                pending.pop(s)
                self.reject("stale pair")
                return
        if not pos and (self.s["halted"] or self.s["locked"]):
            pending.pop(s)
            return
        try:
            q,price,mark,fee,spread = paired_plan(spot,perp,min(D(self.capital),D(self.s["equity"])),
                                                  projection,D(pos["qty"]) if pos else None)
        except ValueError as exc:
            self.reject(str(exc))
            if not pos:
                pending.pop(s)
            return
        pending.pop(s)
        self.data["fills"]+=2
        if pos:
            gross = q*(price-D(pos["price"]))
            self.cash(gross,fee,spread=spread)
            self.data["closed"].append([s,float(D(pos["net"])+gross-fee)])
            del self.positions[key]
            self.s["trades"]+=1
        else:
            self.cash(fee=fee,spread=spread)
            self.positions[key] = dict(qty=str(q),price=str(price),mark=str(mark),perp=str(mid(perp)),
                                       net=str(-fee),opened=t,marked=t)
        risk(self.s,t,self.capital)


def replay(account,day,markets,ticks,states,variants=VARIANTS):
    runs = {v:Pair(account,"C",states.get(v)) for v in variants}
    starts = {v:begin(e,day) for v,e in runs.items()}
    forecasts = {}
    for coin in ASSETS:
        s = account.split("/")[0]+"/"+coin
        for v,e in runs.items():
            estimates = starts[v].setdefault("estimates",{})
            new = s not in estimates
            f = estimates.setdefault(s,forecast(markets[s][1],day,v))
            forecasts[v,s] = f
            if new and e.key(s) not in e.positions:
                if not f or f<0:
                    e.reject("funding gap" if f is None else "unstable funding")
                else:
                    e.data["pending"][s] = [day*DAY,f*TERMS[v]]
    books = next(iter(starts.values())).setdefault("books",{})
    for t,kind,s,x in ticks:
        if kind==0:
            for e in runs.values():
                e.settle(s,t,x)
        if kind!=2:
            continue
        books[s] = historical_book(s,t,x)
        s = s.removesuffix("/spot")
        if s not in books or s+"/spot" not in books:
            continue
        for v,e in runs.items():
            if s not in e.data["pending"] and e.key(s) not in e.positions:
                continue
            spot,perp = books[s+"/spot"],books[s]
            if v=="double":
                spot,perp = [dict(b,rules=dict(b["rules"],bps=2*b["rules"]["bps"])) for b in (spot,perp)]
            e.tick(v,spot,perp,forecasts[v,s],starts[v])
            starts[v]["worst"] = min(starts[v]["worst"],float(e.s["equity"])/float(e.s["peak"])-1)
    results = {v:dict(finish(e,starts[v]),ready=all(f is not None for (k,_),f in forecasts.items() if k==v))
               for v,e in runs.items()}
    return dict(results=results,states={v:e.data for v,e in runs.items()})


def run(root):
    result = process(root,"C",VARIANTS,"study_carry.py",replay)
    bootstrap(root)
    return result
