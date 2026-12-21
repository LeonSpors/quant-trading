"""Conservative daily development simulation. No execution events are emitted."""

import math

from .development_sources import ASSETS
from .execution import ACCOUNTS
from .history import DAY
from .primary import C, trend
from .validation_stats import SCENARIOS

# Frozen simulation limits. Historical exchange filters are unknown.
STEPS = {"Bybit/BTC": .001, "Bybit/ETH": .01,
         "Hyperliquid/BTC": .00001, "Hyperliquid/ETH": .0001}
WEIGHTS = {"near": .9, "far": .8}


def charge(stream, scenario, half_spread=0):
    fee = 25 if stream.startswith("Bybit/") and stream.endswith("/spot") else 20
    # Half spread and slippage reserves on each side, in addition to the fee.
    return (fee + max(5, half_spread*10000) + 5) * (2 if scenario == "double" else 1) / 10000


def quantity(stream, budget, opening, previous_volume):
    step = STEPS[stream]
    minimum = 5 if stream.startswith("Bybit/") else 10
    size = math.floor(budget / opening / step) * step
    if size * opening < minimum or size > previous_volume * .0001:
        return 0
    return size


def windows(markets, venue, rule):
    if rule not in ("A", "C"):
        raise ValueError("event observations required")
    legs = [venue + "/" + c for c in ASSETS]
    required = legs + ([s+"/spot" for s in legs] if rule == "C" else [])
    if not all(s in markets for s in required):
        return [], {}
    bars = {s: markets[s][0] for s in required}
    common = set.intersection(*[{d for d, b in data.items() if b[4] > 0} for data in bars.values()])
    days = common & {d-1 for d in common} & {d+1 for d in common} & {d+2 for d in common}
    signals = {}
    for s in legs:
        rates = markets[s][1]
        days.intersection_update(rates)
        if rule == "A":
            closes = {d: x[3] for d, x in bars[s].items() if x[4] > 0}
            signals[s] = {d: trend(closes, d*DAY) for d in common}
            days = {d for d in days if all(signals[s].get(i) is not None for i in (d, d-1))}
        else:
            days = {d for d in days if d-1 in rates and d-2 in rates}
    return sorted(days), signals


def funding(q, rates, high, low, stopped):
    # Bound unknown settlement prices against the strategy. Do not earn
    # favorable payments after a possible stop or at the entry boundary.
    total = 0
    for i, rate in enumerate(rates):
        cash = -q * rate
        if cash < 0:
            total += cash * high
        elif i and not stopped:
            total += cash * low
    return total


class Simulation:
    def __init__(self, account, scenario):
        self.capital = self.equity = self.peak = ACCOUNTS[account]
        self.scenario = scenario
        self.factor = WEIGHTS.get(scenario, 1)
        self.positions = {}
        self.halted = False
        self.week = None

    def daily_trend(self, s, bars, rates, d, signal, last):
        o, high, low, _, _ = bars[d]
        prior, entry, pnl = self.positions.pop(s, (0, 0, 0))
        size = quantity(s, self.budget*abs(signal)*self.factor, o, self.liquidity[s])
        target = math.copysign(size, signal) if signal else 0
        fee = self.costs[s]
        if prior and prior*target <= 0:
            cost = fee * abs(prior) * o
            self.fees += cost
            self.closed.append([s, pnl-cost])
            prior = pnl = 0
        if not target:
            self.rejected += int(bool(signal))
            return
        if prior and abs(target-prior)*o < (5 if s.startswith("Bybit/") else 10):
            target = prior
        added = max(0, abs(target)-abs(prior))
        entry = (entry*(abs(target)-added) + o*added) / abs(target)
        cost = fee * abs(target-prior) * o
        end = bars[d+1][0]
        adverse = min(low, end) if target > 0 else max(high, end)
        stopped = target*(adverse-entry) <= -.01*self.capital
        exit_price = adverse if stopped else end
        gain = target*(exit_price-o)
        carry = funding(target, rates[d], high, low, stopped)
        if last or stopped:
            cost += fee * abs(target) * exit_price
            self.closed.append([s, pnl+gain+carry-cost])
        else:
            self.positions[s] = (target, entry, pnl+gain+carry-cost)
        self.gross += gain
        self.paid += carry
        self.fees += cost
        self.adverse += min(0, target*(adverse-o))

    def daily_carry(self, s, bars, spot, rates, d, prev):
        o, high, low, _, _ = bars[d]
        cash, _, bottom, _, _ = spot[d]
        fp, fs = self.costs[s], self.costs[s+"/spot"]
        basis = bars[prev][3]/spot[prev][3]-1
        projected = sum(rates[prev]) / (2-self.factor)
        if min(projected, projected+basis) <= 2*(fp+fs):
            self.rejected += 1
            return
        q = quantity(s, self.budget*C["max_weight"], cash, min(self.liquidity[s+"/spot"], self.liquidity[s]))
        reserve = q*(cash*(1+2*fs)+o*(C["margin"]+2*fp))
        if not q or q*o < (5 if s.startswith("Bybit/") else 10) or reserve > self.budget/2:
            self.rejected += 1
            return
        sp, pp = spot[d+1][0], bars[d+1][0]
        bottom, high = min(bottom, sp), max(high, pp)
        stopped = q*max(cash-bottom, high-o) >= self.capital*.01
        if stopped:
            sp, pp = bottom, high
        gain = q*((sp-cash)+(o-pp))
        cost = q*((cash+sp)*fs+(o+pp)*fp)
        carry = funding(-q, rates[d], high, low, stopped)
        self.gross += gain
        self.paid += carry
        self.fees += cost
        self.adverse += q*((bottom-cash)+(o-high))
        self.closed.append([s, gain+carry-cost])

    def step(self, markets, legs, rule, d, signals, last):
        start = self.equity
        self.budget = min(start, self.capital)
        week = (d+3)//7
        if self.week != week:
            self.week, self.week_start = week, start
        self.gross = self.paid = self.fees = self.adverse = self.rejected = 0
        self.closed = []
        decision = d - int(self.scenario == "late")
        if not self.halted:
            self.costs, self.liquidity = {}, {}
            for s in legs + ([x+"/spot" for x in legs] if rule == "C" else []):
                spread, depth = markets[s][4].get(d-1, (0, math.inf))
                self.costs[s] = charge(s, self.scenario, spread)
                # Cap at ten percent of observed depth and one bp of prior volume.
                self.liquidity[s] = min(markets[s][0][d-1][4], 1000*depth)
            for s in legs:
                bars, rates = markets[s][:2]
                if rule == "A":
                    self.daily_trend(s, bars, rates, d, signals[s][decision], last)
                else:
                    self.daily_carry(s, bars, markets[s+"/spot"][0], rates, d, decision-1)
        worst = start + self.adverse - self.fees + min(0, self.paid)
        if worst <= max(.97*start, .94*self.week_start, .88*self.peak, .9*self.capital):
            self.halted = True
            for s, (qty, _, pnl) in self.positions.items():
                bars = markets[s][0]
                end = bars[d+1][0]
                price = min(end, bars[d][2]) if qty > 0 else max(end, bars[d][1])
                extra = qty*(price-end)
                cost = abs(qty)*price*self.costs[s]
                self.fees += cost
                self.gross += extra
                self.closed.append([s, pnl+extra-cost])
                worst -= cost
            self.positions.clear()
        self.equity = start+self.gross+self.paid-self.fees
        if self.equity <= 0:
            raise ValueError("insolvent simulation")
        result = dict(net=self.equity/start-1, gross=self.gross/start, fees=self.fees,
                      funding=self.paid, closed=self.closed, rejected=self.rejected,
                      halted=self.halted, worst=min(worst, self.equity)/self.peak-1)
        self.peak = max(self.peak, self.equity)
        return result


def simulate(markets, account, rule, prepared):
    days, signals = prepared
    legs = [account.split("/")[0]+"/"+c for c in ASSETS]
    runs = {k: Simulation(account, k) for k in SCENARIOS}
    rows = []
    for i, day in enumerate(days):
        last = i+1 == len(days) or days[i+1] != day+1
        row = dict(day=day, verified=True, causal=True, coverage=1, modeled=True,
                   decisions=2, flat=last)
        for k, sim in runs.items():
            row[k] = sim.step(markets, legs, rule, day, signals, last)
        rows.append(row)
    return rows
