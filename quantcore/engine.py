"""Event-driven daily simulator shared by every strategy.

A strategy returns target weights that are known at the close of each bar.
The simulator turns them into orders and fills them at a later open. One day:

1. Open: positions in contracts that stopped trading are closed at the last
   price. Pending orders fill at the open plus fee, spread and impact, after
   the no-trade band, participation cap, lot rounding, exchange minimums and
   the gross exposure limit. Every skipped or reduced order is recorded.
2. Intraday: a liquidation test marks every position at its adverse extreme.
3. Close: positions are marked, funding for the bar is paid or received, the
   drawdown stop is evaluated and the next decision is queued.

No future bar is read when a decision is taken. Fills never use a price that
was not published. Spread and impact are stated assumptions, not observed
order books.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, replace
from typing import Protocol

import numpy as np
import pandas as pd

from .data import Panel


class Strategy(Protocol):
    """The single decision interface for backtest, paper and live adapters."""

    def weights(self, panel: Panel) -> pd.DataFrame:
        """Signed target weights [time x symbol]; row t may use bars <= t only."""


@dataclass(frozen=True)
class Costs:
    perp_fee_bps: float = 5.5  # Bybit base taker fee, linear contracts
    spot_fee_bps: float = 10.0  # Bybit base spot taker fee
    spread_bps: float = 2.0  # half spread plus slippage per fill (assumption)
    impact: float = 1.0  # multiplier on daily volatility * sqrt(order / daily turnover)
    participation: float = 0.01  # largest order as a share of prior-day turnover

    def scaled(self, factor: float) -> "Costs":
        return replace(
            self,
            perp_fee_bps=self.perp_fee_bps * factor,
            spot_fee_bps=self.spot_fee_bps * factor,
            spread_bps=self.spread_bps * factor,
            impact=self.impact * factor,
        )


@dataclass(frozen=True)
class Limits:
    max_gross: float = 2.0  # total absolute exposure over equity
    max_weight: float = 1.0  # absolute weight per symbol
    band: float = 0.0  # skip rebalances smaller than this share of equity
    maintenance: float = 0.01  # equity below this share of exposure liquidates
    drawdown_stop: float | None = None  # flatten after this loss from the peak
    cooldown: int = 30  # days flat after a drawdown stop


@dataclass
class Result:
    daily: pd.DataFrame
    fills: pd.DataFrame
    episodes: pd.DataFrame
    events: pd.DataFrame
    capital: float

    @property
    def net(self) -> pd.Series:
        return self.daily["net"]


def run(
    panel: Panel,
    weights: pd.DataFrame,
    capital: float = 500.0,
    costs: Costs = Costs(),
    limits: Limits = Limits(),
    start=None,
    end=None,
    delay: int = 1,
    pairs: tuple[tuple[str, str], ...] = (),
) -> Result:
    """Simulate target weights. `delay` is the number of bars from decision to fill.

    `pairs` lists (spot, perpetual) symbols that must stay equal and opposite:
    the perpetual is rounded to its lot first and the spot leg copies it.
    """
    if delay < 1:
        raise ValueError("A decision cannot fill before the next bar")
    idx, n = panel.index, len(panel.symbols)
    raw = weights.reindex(index=idx, columns=panel.symbols).to_numpy(dtype=float)
    decided = ~np.isnan(raw).all(axis=1)  # an all-NaN row means: keep the current quantities
    target = np.clip(np.nan_to_num(raw), -limits.max_weight, limits.max_weight)
    hedge = [(panel.symbols.index(a), panel.symbols.index(b)) for a, b in pairs]
    if (target[:, panel.spot] < 0).any():
        raise ValueError("Spot holdings cannot be negative")
    first = 0 if start is None else int(idx.searchsorted(pd.Timestamp(start)))
    last = len(idx) if end is None else int(idx.searchsorted(pd.Timestamp(end), "right"))
    with np.errstate(invalid="ignore", divide="ignore"):
        change = np.diff(np.log(panel.close), axis=0, prepend=np.nan)
    vol = pd.DataFrame(change).rolling(30, min_periods=10).std().shift().to_numpy()
    fee = np.where(panel.spot, costs.spot_fee_bps, costs.perp_fee_bps) / 1e4

    qty = np.zeros(n)
    ref = np.full(n, np.nan)
    episode = np.zeros(n)
    opened = np.zeros(n, dtype=int)
    equity = peak = float(capital)
    alive, halted = True, -1
    pending: deque[tuple[int, np.ndarray]] = deque()
    days, fills, episodes, events = [], [], [], []
    tally = dict(fee=0.0, slip=0.0, traded=0.0)

    def fill(i, s, dq, price, reason):
        nonlocal equity
        notional = abs(dq) * price
        volume = panel.turnover[i - 1, s] if i else np.nan
        share = min(1.0, np.sqrt(notional / volume)) if np.isfinite(volume) and volume > 0 else 1.0
        sigma = vol[i, s] if np.isfinite(vol[i, s]) else 0.05
        slip = notional * (costs.spread_bps / 1e4 + costs.impact * sigma * share)
        paid = notional * fee[s]
        before, after = qty[s], qty[s] + dq
        if abs(after) < panel.step[s] * 1e-6:
            after = 0.0
        if before == 0:
            opened[s], episode[s] = i, 0.0
        equity -= paid + slip
        episode[s] -= paid + slip
        tally["fee"] += paid
        tally["slip"] += slip
        tally["traded"] += notional
        fills.append((idx[i], panel.symbols[s], dq, price, paid, slip, reason))
        if before != 0 and (after == 0 or np.sign(after) != np.sign(before)):
            episodes.append((panel.symbols[s], idx[opened[s]], idx[i], np.sign(before), episode[s]))
            opened[s], episode[s] = i, 0.0
        qty[s] = after
        ref[s] = price

    for i in range(first, last):
        o, h, l, c = panel.open[i], panel.high[i], panel.low[i], panel.close[i]
        tally.update(fee=0.0, slip=0.0, traded=0.0)
        price_pnl = paid_funding = 0.0
        start_equity = equity
        if alive:
            live = np.isfinite(o) & np.isfinite(c)
            for s in np.flatnonzero((qty != 0) & ~live):
                events.append((idx[i], panel.symbols[s], "ended", "closed at last price"))
                fill(i, s, -qty[s], ref[s], "ended")
            held = qty != 0
            move = np.where(held, qty * (o - ref), 0.0)
            move[~held] = 0.0
            equity += move.sum()
            episode += move
            price_pnl += move.sum()
            ref[held] = o[held]

            goal = None
            while pending and pending[0][0] <= i:
                goal = pending.popleft()[1]
            if goal is not None and equity > 0:
                delta = goal - qty
                blocked = (delta != 0) & ~live
                for s in np.flatnonzero(blocked):
                    events.append((idx[i], panel.symbols[s], "rejected", "no price"))
                delta[blocked] = 0.0
                px = np.where(live, o, 1.0)
                exits = goal == 0
                delta[(np.abs(delta) * px < limits.band * equity) & ~exits] = 0.0
                room = costs.participation * np.nan_to_num(panel.turnover[i - 1] if i else np.zeros(n)) / px
                capped = np.abs(delta) > room
                for s in np.flatnonzero(capped):
                    events.append((idx[i], panel.symbols[s], "partial", "participation cap"))
                delta = np.sign(delta) * np.minimum(np.abs(delta), room)
                asked = delta
                delta = _round(delta, qty, goal, panel, capped)
                for s in np.flatnonzero((asked != 0) & (delta == 0) & ~capped & (qty == 0)):
                    events.append((idx[i], panel.symbols[s], "rejected", "below one lot"))
                delta = _minimums(delta, qty, px, panel, events, idx[i])
                after = qty + delta
                excess = (np.abs(after) * px).sum() - limits.max_gross * equity
                if excess > 1e-9:
                    # Only the part of an order that opens exposure is scaled; closing parts always fill.
                    flip = np.sign(after) * np.sign(qty) < 0
                    close = np.where(flip, -qty, np.where(np.abs(after) < np.abs(qty), delta, 0.0))
                    opening = delta - close
                    grow = opening != 0
                    need = (np.abs(opening) * px).sum()
                    keep = max(0.0, 1 - excess / need) if need > 0 else 0.0
                    for s in np.flatnonzero(grow):
                        events.append((idx[i], panel.symbols[s], "scaled", f"gross limit x{keep:.3f}"))
                    delta = close + opening * keep
                    delta = _round(delta, qty, goal, panel, grow)
                    delta = _minimums(delta, qty, px, panel, events, idx[i])
                for spot, perp in hedge:
                    if live[spot] and live[perp]:
                        delta[spot] = -(qty[perp] + delta[perp]) - qty[spot]
                    else:
                        delta[spot] = delta[perp] = 0.0
                # Reductions first, so freed exposure exists before it is reused.
                order = sorted(np.flatnonzero(delta), key=lambda s: abs(qty[s] + delta[s]) > abs(qty[s]))
                for s in order:
                    fill(i, s, delta[s], o[s], "rebalance")

            held = qty != 0
            adverse = np.where(qty > 0, l, h)
            worst = equity + np.where(held, qty * (adverse - ref), 0.0).sum()
            exposure = np.where(held, np.abs(qty) * adverse, 0.0).sum()
            leveraged = np.where(held & ~panel.spot, np.abs(qty) * adverse, 0.0).sum()
            if leveraged > 0 and worst <= limits.maintenance * exposure:
                events.append((idx[i], "*", "liquidated", f"worst equity {worst:.2f}"))
                price_pnl -= equity
                equity, alive = 0.0, False
                qty[:] = 0.0
                pending.clear()
            else:
                move = np.where(held, qty * (c - ref), 0.0)
                equity += move.sum()
                episode += move
                price_pnl += move.sum()
                ref[held] = c[held]
                rate = panel.funding[i]
                if (held & ~np.isfinite(rate)).any():
                    missing = [panel.symbols[s] for s in np.flatnonzero(held & ~np.isfinite(rate))]
                    raise ValueError(f"No funding history for held {missing} on {idx[i].date()}")
                due = np.where(held, qty * c * np.nan_to_num(rate), 0.0)
                equity -= due.sum()
                episode -= due
                paid_funding = due.sum()
                if equity <= 0:
                    events.append((idx[i], "*", "bankrupt", "equity exhausted"))
                    equity, alive = 0.0, False
                    qty[:] = 0.0
                    pending.clear()

        gross = float((np.abs(qty) * np.nan_to_num(c)).sum())
        signed = float((qty * np.nan_to_num(c)).sum())
        days.append((
            equity, price_pnl, tally["fee"], tally["slip"], paid_funding, tally["traded"],
            gross / equity if equity > 0 else 0.0, signed / equity if equity > 0 else 0.0,
            int((qty != 0).sum()), start_equity,
        ))
        if not alive:
            continue
        peak = max(peak, equity)
        if limits.drawdown_stop is not None and i >= halted and equity <= peak * (1 - limits.drawdown_stop):
            events.append((idx[i], "*", "halt", f"drawdown stop, flat for {limits.cooldown} days"))
            halted = i + 1 + limits.cooldown
            pending.clear()
            pending.append((i + 1, np.zeros(n)))
            peak = equity
            continue
        if i < halted:
            pending.append((i + 1, np.zeros(n)))  # retry until the book is flat
            continue
        if not decided[i]:
            continue
        with np.errstate(invalid="ignore", divide="ignore"):
            wanted = np.where(np.isfinite(c) & (c > 0), target[i] * equity / c, 0.0)
        pending.append((i + delay, wanted))

    cols = ["equity", "price", "fee", "slip", "funding", "traded", "gross_exposure", "net_exposure", "positions", "prior"]
    daily = pd.DataFrame(days, index=idx[first:last], columns=cols)
    prior = daily.pop("prior")
    safe = prior.where(prior > 0)
    daily["net"] = (daily["equity"] / safe - 1).fillna(0.0)
    daily["gross"] = ((daily["price"] - daily["funding"]) / safe).fillna(0.0)  # before fee, spread and impact
    daily["turnover"] = (daily["traded"] / safe).fillna(0.0)
    return Result(
        daily,
        pd.DataFrame(fills, columns=["time", "symbol", "qty", "price", "fee", "slip", "reason"]),
        pd.DataFrame(episodes, columns=["symbol", "opened", "closed", "side", "pnl"]),
        pd.DataFrame(events, columns=["time", "symbol", "kind", "detail"]),
        float(capital),
    )


def _round(delta, qty, goal, panel, touched):
    """Round orders toward zero to the lot step. Untouched full exits stay exact."""
    step = panel.step
    rounded = np.sign(delta) * np.floor(np.abs(delta) / step + 1e-9) * step
    exact = (goal == 0) & ~touched & (delta == -qty)
    return np.where(exact, delta, rounded)


def _minimums(delta, qty, px, panel, events, when):
    """Drop orders below the exchange minimum unless they close a position."""
    small = (delta != 0) & (delta != -qty) & (
        (np.abs(delta) < panel.min_qty - 1e-12) | (np.abs(delta) * px < panel.min_notional)
    )
    for s in np.flatnonzero(small):
        events.append((when, panel.symbols[s], "rejected", "below exchange minimum"))
    return np.where(small, 0.0, delta)


def causal(strategy: Strategy, panel: Panel, cuts: int = 6) -> None:
    """Fail if any past decision changes when later bars are removed."""
    full = strategy.weights(panel)
    for cut in panel.index[np.linspace(len(panel.index) // 3, len(panel.index) - 2, cuts).astype(int)]:
        part = strategy.weights(panel.select(until=cut))
        left = part.to_numpy(dtype=float)
        right = full.loc[part.index, part.columns].to_numpy(dtype=float)
        if not np.allclose(left, right, rtol=1e-9, atol=1e-12, equal_nan=True):
            raise AssertionError(f"Decisions before {cut.date()} depend on later data")
