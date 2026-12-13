"""Event-driven linear perpetual replay. All timestamps are UTC bar opens."""

from dataclasses import dataclass
from math import floor

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Settings:
    initial: float = 100
    fee: float = 0.00055
    slip: float = 0.00020
    maintenance: float = 0.005
    step: float = 0.01
    minimum: float = 5
    risk: float = 0.01
    leverage: float = 1
    protected: bool = True
    interval: int = 1


def exit_trigger(q, opening, high, low, stop, target):
    """Gap fills at the open. Resolve uncertain intrabar ordering adversely."""
    if opening <= stop if q > 0 else opening >= stop:
        return opening, "gap_stop"
    if opening >= target if q > 0 else opening <= target:
        return opening, "gap_target"
    if low <= stop if q > 0 else high >= stop:
        return stop, "stop"
    if high >= target if q > 0 else low <= target:
        return target, "target"
    return None


def replay(bars, cfg=Settings()):
    """Input columns o,h,l,c,funding,side,distance. Signals already lagged."""
    if (
        not np.isfinite(list(vars(cfg).values())).all()
        or min(cfg.initial, cfg.step, cfg.leverage, cfg.risk) <= 0
        or min(cfg.fee, cfg.slip, cfg.minimum, cfg.maintenance) < 0
        or cfg.interval not in (1, 4)
        or cfg.maintenance >= 1
    ):
        raise ValueError("Invalid settings")
    if (
        list(bars.columns) != ["o", "h", "l", "c", "funding", "side", "distance"]
        or bars.empty
        or not bars.index.is_monotonic_increasing
        or bars.index.has_duplicates
        or not np.isfinite(bars.to_numpy()).all()
        or not bars.side.isin([-1, 0, 1]).all()
        or (bars.distance <= 0).any()
        or (bars.l <= 0).any()
    ):
        raise ValueError("Invalid input bars")
    balance = cfg.initial
    q = entry = stop = target = 0.0
    records = []
    ledger = []
    cost = cfg.fee + cfg.slip

    def close(price, reason):
        nonlocal balance, q, gross, execution
        pnl = q * (price - entry)
        charge = abs(q) * price * cost
        if reason == "liquidation":
            pnl = max(-balance, pnl)
            charge = balance + pnl
        balance += pnl - charge
        gross += pnl
        execution += charge
        ledger.append((t, reason, -q, price, charge))
        q = 0.0

    def liquidated(price):
        return balance + q * (price - entry) <= abs(q) * price * cfg.maintenance

    for t, o, h, l, c, rate, side, distance in bars.itertuples():
        gross = execution = 0.0
        funding = q * o * rate
        balance -= funding
        blocked = False
        if q:
            if liquidated(o):
                close(o, "liquidation")
                blocked = True
            elif cfg.protected and (hit := exit_trigger(q, o, o, o, stop, target)):
                close(*hit)
                blocked = True
            elif side != np.sign(q):
                close(o, "signal")
        if (
            not q
            and side
            and not blocked
            and balance > 0
            and t.hour % cfg.interval == 0
        ):
            limit = balance * cfg.leverage / (o * (1 + cost * cfg.leverage))
            if cfg.protected:
                limit = min(limit, balance * cfg.risk / (distance + 2 * cost * o))
            qty = floor(limit / cfg.step) * cfg.step
            if qty and qty * o >= cfg.minimum:
                q = side * qty
                entry = o
                stop, target = o - side * distance, o + side * 2 * distance
                execution += qty * o * cost
                balance -= qty * o * cost
                ledger.append((t, "open", q, o, qty * o * cost))
        if q:
            worst = l if q > 0 else h
            hit = exit_trigger(q, o, h, l, stop, target) if cfg.protected else None
            if hit and hit[1] == "stop" and not liquidated(stop):
                close(*hit)
            elif liquidated(worst):
                # Solve the constant maintenance threshold, not the candle extreme.
                threshold = (q * entry - balance) / (q - abs(q) * cfg.maintenance)
                close(threshold, "liquidation")
            elif hit:
                close(*hit)
            elif t == bars.index[-1]:
                close(c, "end")
        equity = max(0.0, balance + q * (c - entry))
        records.append((equity, gross, execution, funding))
    path = pd.DataFrame(
        records,
        index=bars.index,
        columns=["equity", "realized", "execution", "funding"],
    )
    orders = pd.DataFrame(
        ledger, columns=["utc", "reason", "quantity", "reference", "execution"]
    )
    return path, orders
