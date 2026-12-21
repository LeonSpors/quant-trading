"""Event-driven ledger for independent paper studies."""

from collections import Counter
from decimal import Decimal as D

from .execution import ACCOUNTS, initial, transition, risk
from .history import DAY
from .development import STEPS


def historical_book(stream, stamp, levels):
    if isinstance(levels,dict):
        if levels["stream"]!=stream or levels["received"]!=stamp or not 0<=stamp-levels["time"]<4000:
            raise ValueError("observation mismatch")
        return levels
    symbol = stream.removesuffix("/spot")
    fee = 25 if stream.endswith("/spot") else 20
    step = str(STEPS[symbol])
    return dict(stream=stream, time=stamp, received=stamp, levels=levels,
                rules=dict(step=step, size=step, minimum="5", bps=fee,
                           fee_source="development assumption"))


class Engine:
    def __init__(self, account, rule, state=None):
        self.account, self.rule = account, rule
        self.capital = ACCOUNTS[account]
        self.data = state or dict(ledger=initial(self.capital), pending={}, last={}, clock=0,
                                  rejected={}, fills=0, gaps=0, closed=[], attribution={})
        self.s = self.data["ledger"]
        self.positions = self.s["positions"]

    def key(self, stream):
        if not stream.startswith(self.account.split("/")[0]+"/"):
            raise ValueError("account venue")
        return self.rule+"/"+stream

    def request(self, stream, stamp, target):
        self.key(stream)
        if stamp < self.data["clock"] or stream in self.data["pending"]:
            return False
        self.data["pending"][stream] = [stamp,str(target)]
        return True

    def advance(self, stamp):
        if stamp < self.data["clock"]:
            raise ValueError("clock regression")
        self.data["clock"] = stamp

    def send(self, stream, stamp, **kwargs):
        cash = D(self.s["cash"])
        trades = self.s["trades"]
        out = transition(self.s, dict(account=self.account, rule=self.rule, stream=stream,
                                      ledger=stamp, **kwargs))
        pnl = self.data["attribution"]
        pnl[stream] = str(D(pnl.get(stream,0))+D(self.s["cash"])-cash)
        if self.s["trades"] > trades:
            self.data["closed"].append([stream,float(pnl.pop(stream))])
        if out["reason"] == "filled":
            self.data["fills"] += 1
        elif out["reason"] != "observed":
            self.reject(out["reason"])
        return out

    def reject(self, reason):
        reasons = self.data["rejected"]
        reasons[reason] = reasons.get(reason,0)+1

    def mark(self, stream, stamp, price):
        self.advance(stamp)
        pos = self.positions.get(self.key(stream))
        if pos and D(str(price)) > 0:
            pos.update(mark=str(price),marked=stamp)
            risk(self.s,stamp,self.capital)

    def book(self, b):
        stream, t, seen = b["stream"], b["time"], b["received"]
        self.advance(seen)
        if t <= self.data["last"].get(stream,0) or not 0 <= seen-t < 4000:
            return
        self.data["last"][stream] = t
        pos = self.positions.get(self.key(stream))
        stop = pos.get("stop") if pos else None
        pending = self.data["pending"]
        if stop is not None:
            pending[stream] = [stop,"0"]
        if stream in pending:
            after, target = pending[stream]
            if t > after:
                if seen-after > 15000:
                    self.data["gaps"] += 1
                    if D(target):
                        del pending[stream]
                        self.reject("observation gap")
                        return
                result = self.send(stream, seen, confirmed=after, target=target, book=b)
                if result["reason"] == "filled" or D(target) or not pos:
                    del pending[stream]
                return result
        if pos:
            self.mark(stream,seen,sum(D(x[0][0]) for x in b["levels"])/2)

    def funding(self, stream, due, known, rate, price):
        self.advance(known)
        pos = self.positions.get(self.key(stream))
        if pos and pos["opened"] < due <= known:
            self.send(stream,known,due=due,known=known,rate=str(rate),
                      inventory=pos["qty"],settlement=str(price))

    def status(self):
        return dict(active=bool(self.positions), halted=self.s["halted"] or bool(self.s["locked"]),
                    fills=self.data["fills"], gaps=self.data["gaps"], equity=float(self.s["equity"]),
                    trades=self.s["trades"], rejected=self.data["rejected"])
