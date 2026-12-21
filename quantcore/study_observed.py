"""Causal book replay and separately enrolled forward accounts."""

import json
import zlib
from collections import Counter
from decimal import Decimal as D

from p28.feeds import COINS, HOUR
from .history import DAY
from .study_execution import Engine
from .study_series import begin, finish
from . import study_trend, study_wallet, study_carry

PRIMARY = {"A":"vote","B":"consensus-60","C":"dynamic"}
STRESS = ("near","far","double","late")
VARIANTS = {"A":study_trend.VARIANTS,"B":study_wallet.VARIANTS+STRESS,"C":study_carry.VARIANTS}


def observations(db,lo,hi,spot=False):
    for s,t,seen,raw in db.execute("""select stream,quoted,received,depth from books indexed by expiry
            where slot>=? and slot<=? and received>=? and received<? order by slot,stream""",
            (lo//10000,(hi-1)//10000,lo,hi)):
        if not 0<=seen-t<4000 or s.endswith("/spot")!=spot:
            continue
        row = db.execute("""select parameters from rules where stream=? and known<=? and known>?
                            order by known desc limit 1""",(s,seen,seen-900000)).fetchone()
        if row:
            yield seen,2,s,dict(stream=s,time=t,received=seen,levels=json.loads(zlib.decompress(raw)),
                                rules=json.loads(row[0]))


def wallet_replay(account,day,screen,ticks,states,variants):
    runs = {v:Engine(account,"B",states.get(v)) for v in variants}
    starts = {v:begin(e,day) for v,e in runs.items()}
    for t,kind,s,x in ticks:
        for v,e in runs.items():
            pos = e.positions.get(e.key(s))
            mode,minutes = (v if v not in STRESS else PRIMARY["B"]).split("-")
            if kind==3:
                signal,side,style,lag = x
                if style!=("consensus" if mode=="sized" else mode) or pos or s in e.data["pending"]:
                    continue
                edge = study_wallet.edge(screen,account,mode,int(minutes),day)
                book = e.data.get("reference",{}).get(s)
                if edge is None or edge<=0 or not book or not 0<=t-book["time"]<4000:
                    e.reject("history or cost")
                    continue
                bid,ask = (float(level[0][0]) for level in book["levels"])
                fee = book["rules"]["bps"]*(4 if v=="double" else 2)/10000
                if edge <= (ask-bid)/bid+fee or lag>15000:
                    e.reject("cost")
                    continue
                weight = {"near":.09,"far":.08,"sized-60":.15}.get(v,.1)
                qty = min(e.capital,float(e.s["equity"]))*weight/ask
                if v=="late":
                    e.data.setdefault("delayed",{})[s] = [t,side*qty]
                else:
                    e.request(s,t,side*qty)
            elif kind==2:
                e.data.setdefault("reference",{})[s] = x
                if pos and t-pos["opened"]>=int(minutes)*60000:
                    pos.setdefault("stop",t)
                delayed = e.data.get("delayed",{}).pop(s,None)
                if delayed and not pos and t-delayed[0]<=15000:
                    e.request(s,t,delayed[1])
                if pos or s in e.data["pending"]:
                    b = dict(x,rules=dict(x["rules"],bps=x["rules"]["bps"]*2)) if v=="double" else x
                    e.book(b)
            if pos or e.data["fills"]:
                starts[v]["worst"] = min(starts[v]["worst"],float(e.s["equity"])/float(e.s["peak"])-1)
    results = {}
    for v,e in runs.items():
        mode,h = (v if v not in STRESS else PRIMARY["B"]).split("-")
        results[v] = dict(finish(e,starts[v]),ready=study_wallet.edge(screen,account,mode,int(h),day) is not None)
    return dict(results=results,states={v:e.data for v,e in runs.items()})


def streams(account,rule):
    venue = account.split("/")[0]
    legs = [venue+"/"+coin for coin in (COINS if rule=="B" else ("BTC","ETH"))]
    return legs+[s+"/spot" for s in legs] if rule=="C" else legs


def replay(account,rule,day,markets,ticks,states,screen,paper=False):
    variants = (PRIMARY[rule],) if paper else VARIANTS[rule]
    if rule=="B":
        return wallet_replay(account,day,screen,ticks,states,variants)
    fn = study_trend.replay if rule=="A" else study_carry.replay
    return fn(account,day,markets,ticks,states,variants)


def settled(states,rule,stream,stamp,rate):
    for data in states.values():
        pos = data["ledger"]["positions"].get(rule+"/"+stream)
        if pos and pos["opened"]<stamp:
            p = pos["perp"] if rule=="C" else pos["mark"]
            qty = D(pos["qty"])*(-1 if rule=="C" else 1)
            if stamp-pos["marked"]>20000:
                data["gaps"]+=1
            data.setdefault("due",[]).append([stream,stamp,str(qty),p])


def release(account,rule,states,stream,due,known,rate):
    for data in states.values():
        for item in data.get("due",[])[:]:
            if item[:2]!=[stream,due]:
                continue
            _,_,q,p = item
            e = Engine(account,rule,data)
            cash = D(e.s["cash"])
            e.send(stream,known,due=due,known=known,rate=str(rate),inventory=q,settlement=p)
            if rule=="C":
                pos = e.positions.get(e.key(stream))
                if pos and pos["opened"]<due:
                    pos["net"] = str(D(pos["net"])+D(e.s["cash"])-cash)
            data["due"].remove(item)


def consume(account,rule,day,markets,events,states,screen,paper=False):
    allowed = set(streams(account,rule))
    ticks = []
    for t,kind,s,x in events:
        if s not in allowed or (kind==3 and rule!="B"):
            continue
        if kind in (0,1):
            if ticks:
                states = replay(account,rule,day,markets,ticks,states,screen,paper)["states"]
                ticks = []
            if kind==0:
                settled(states,rule,s,t,None)
            else:
                release(account,rule,states,s,*x)
        else:
            ticks.append((t,kind,s,x))
    return replay(account,rule,day,markets,ticks,states,screen,paper)


def events(h,r,lo,hi,lab):
    ticks = list(observations(h,lo,hi))+list(observations(r,lo,hi,True))
    day = lo//DAY
    for s,due,known,rate in h.execute("""select stream,due,known,rate from payments
                                     where known>=? and known<?""",(lo,hi)):
        ticks.append((known,1,s,(due,known,rate)))
    for venue,interval in (("Bybit",8*HOUR),("Hyperliquid",HOUR)):
        for t in range((lo+interval-1)//interval*interval,hi,interval):
            ticks.extend((t,0,venue+"/"+c,None) for c in COINS)
    for uid,coin,side,t,style,lag in study_wallet.candidates(
            h,day,study_wallet.weights(lab,day),Counter(),lo,hi):
        for venue in ("Bybit","Hyperliquid"):
            ticks.append((t,3,venue+"/"+coin,(uid,side,style,lag)))
    return sorted(ticks,key=lambda x:x[:3])
