"""Frozen trend comparison, measured with the paper accounting engine."""

import statistics
from decimal import Decimal as D

from .history import DAY
from .primary import trend
from .study_execution import Engine, historical_book
from .study_series import ASSETS, begin, finish, process

VARIANTS = ("original","risk90","vote","flat","pause","near","far","double","late")


def target(bars, day, variant):
    day -= int(variant=="late")
    lookback = 90 if variant in ("original","risk90") else 180
    prices = {d: bars[d][3] for d in range(day-lookback-1,day) if d in bars and bars[d][4]>0}
    if len(prices)!=lookback+1:
        return None
    if variant=="original":
        return trend(prices, day*DAY)
    last = prices[day-1]
    horizons = (90,) if variant=="risk90" else (30,90,180)
    vote = sum((last > prices[day-1-h])-(last < prices[day-1-h]) for h in horizons)
    direction = (vote>0)-(vote<0)
    if variant=="flat":
        direction = max(0,direction)
    vol = statistics.stdev(prices[d]/prices[d-1]-1 for d in range(day-30,day))
    size = min(.2, .005/max(.025,2*vol))
    return size*direction*{"near":.9,"far":.8}.get(variant,1)


def resume(engine, day):
    s = engine.s
    if not s["halted"] or engine.positions or s["locked"] or engine.data.get("hard"):
        return
    if day>s["day"] and ((day+3)//7>s["week"] or not engine.data.get("weekly")):
        s["halted"] = False
        engine.data["weekly"] = False


def size(engine, s, price, weight, step, minimum, band):
    equity = min(D(engine.capital),D(engine.s["equity"]))
    current = D(engine.positions.get(engine.key(s),{}).get("qty",0))
    amount = D(str(weight))*equity / price
    qty = (amount//step)*step
    if abs(qty)*price < minimum:
        qty = D(0)
    if current and current*qty>0 and abs(qty-current)*price < max(minimum,band*equity):
        return None
    if current == qty:
        return None
    return qty


def replay(account, day, markets, ticks, states, variants=VARIANTS):
    runs = {v:Engine(account,"A",states.get(v)) for v in variants}
    starts = {v:begin(e,day) for v,e in runs.items()}
    for v,e in runs.items():
        if v=="pause":
            resume(e,day)
    weights = {(s,v):target(markets[s][0],day,v) for s in markets
               if s.startswith(account.split("/")[0]+"/") and not s.endswith("/spot")
               and s.split("/")[-1] in ASSETS for v in variants}
    decided = set(next(iter(starts.values())).get("decided",[]))
    for t,kind,s,x in ticks:
        b = historical_book(s,t,x) if kind==2 else None
        for v,e in runs.items():
            pos = e.positions.get(e.key(s))
            if not pos and (e.s["halted"] or e.s["locked"] or s in decided and s not in e.data["pending"]):
                continue
            if kind==0:
                if pos:
                    price = markets[s][0][day][0] if t%DAY==0 and day in markets[s][0] else pos["mark"]
                    e.funding(s,t,t,x,price)
            elif kind==1:
                if pos:
                    e.mark(s,t,x)
            else:
                if v=="double":
                    book = dict(b,rules=dict(b["rules"],bps=2*b["rules"]["bps"]))
                else:
                    book = b
                if s not in decided and weights[s,v] is not None:
                    price = D(b["levels"][1][0][0])
                    q = size(e,s,price,weights[s,v],D(b["rules"]["step"]),D(b["rules"]["minimum"]),
                             D(0) if v=="original" else D(".02"))
                    if q is not None:
                        e.request(s,t,q)
                    elif not pos and weights[s,v]:
                        e.reject("minimum quantity")
                e.book(book)
            pos = e.positions.get(e.key(s))
            if pos and v!="original":
                if (D(pos["mark"])-D(pos["price"]))*D(pos["qty"]) <= -D(e.capital)*D(".005"):
                    pos.setdefault("stop",t)
            if pos or e.data["fills"]:
                equity = float(e.s["equity"])
                starts[v]["worst"] = min(starts[v]["worst"],equity/float(e.s["peak"])-1)
                if e.s["halted"]:
                    if equity <= .88*float(e.s["peak"]):
                        e.data["hard"] = True
                    if equity <= .94*float(e.s["week_base"]):
                        e.data["weekly"] = True
        if b:
            decided.add(s)
    result = {}
    for v,e in runs.items():
        starts[v]["decided"] = sorted(decided)
        result[v] = finish(e,starts[v])
        result[v]["ready"] = all(weights.get((s,v)) is not None for s in decided) and len(decided)==2
    return dict(results=result,states={v:e.data for v,e in runs.items()})


def run(root):
    return process(root,"A",VARIANTS,"study_trend.py",replay)
