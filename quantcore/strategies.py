"""Research strategies with round, pre-declared parameters.

Every class is a frozen description of one rule. `weights(panel)` is the only
entry point and row t depends on bars at or before t. The same object can be
handed to the backtest today and to a paper adapter later.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .data import Panel

YEAR = 365


def _returns(panel: Panel) -> pd.DataFrame:
    return panel.frame("close").pct_change(fill_method=None)


def _hold(weights: pd.DataFrame, every: int) -> pd.DataFrame:
    """Keep decisions from every n-th calendar day. Other rows are NaN: hold quantities."""
    if every <= 1:
        return weights
    day = (weights.index - pd.Timestamp("1970-01-01")).days
    return weights.where(pd.Series(day % every == 0, index=weights.index), np.nan, axis=0)


def vol_target(raw: pd.DataFrame, returns: pd.DataFrame, target: float, window: int = 60, cap: float = 2.0) -> pd.DataFrame:
    """Scale each row to an ex-ante annual volatility using the trailing covariance."""
    out = np.zeros(raw.shape)
    weights, history = raw.to_numpy(dtype=float), returns.to_numpy(dtype=float)
    for i in range(window, len(raw)):
        w = weights[i]
        active = np.flatnonzero(w)
        if not len(active):
            continue
        sample = history[i - window + 1 : i + 1][:, active]
        if not np.isfinite(sample).all():
            continue
        cov = np.atleast_2d(np.cov(sample, rowvar=False)) * YEAR
        risk = float(np.sqrt(max(w[active] @ cov @ w[active], 0.0)))
        if risk <= 0:
            continue
        out[i] = w * min(target / risk, cap / np.abs(w).sum())
    return pd.DataFrame(out, index=raw.index, columns=raw.columns)


@dataclass(frozen=True)
class Trend:
    """Time-series momentum: side with each liquid contract's own past return.

    Hypothesis: crypto trends persist over weeks because information and
    leverage diffuse slowly. The signal is the mean sign of the returns over
    the lookbacks, weighted by inverse volatility and scaled to a portfolio
    volatility target.
    """

    lookbacks: tuple[int, ...] = (30, 90)
    top: int = 10
    short: bool = True
    target: float = 0.15
    every: int = 1
    cap: float = 2.0

    def weights(self, panel: Panel) -> pd.DataFrame:
        close, returns = panel.frame("close"), _returns(panel)
        member = panel.universe(self.top, history=max(120, max(self.lookbacks) + 1))
        signal = sum(np.sign(close / close.shift(n) - 1) for n in self.lookbacks) / len(self.lookbacks)
        if not self.short:
            signal = signal.clip(lower=0)
        risk = returns.rolling(30).std() * np.sqrt(YEAR)
        raw = (signal / risk).where(member, 0.0).replace([np.inf, -np.inf], 0.0).fillna(0.0)
        return _hold(vol_target(raw, returns, self.target, cap=self.cap), self.every)


@dataclass(frozen=True)
class CrossMomentum:
    """Cross-sectional momentum: long recent winners, short recent losers.

    Hypothesis: relative strength among liquid contracts continues for a few
    weeks. Equal weights per side, dollar neutral, rebalanced every `every`
    days. `sign=-1` tests the opposite hypothesis (short-term reversal).
    """

    lookback: int = 30
    top: int = 30
    share: float = 0.2
    every: int = 7
    sign: int = 1
    target: float = 0.15
    cap: float = 2.0

    def weights(self, panel: Panel) -> pd.DataFrame:
        close, returns = panel.frame("close"), _returns(panel)
        member = panel.universe(self.top, history=max(120, self.lookback + 1))
        score = (close / close.shift(self.lookback) - 1).where(member)
        raw = _long_short(score, self.share) * self.sign
        return _hold(vol_target(raw, returns, self.target, cap=self.cap), self.every)


@dataclass(frozen=True)
class FundingCarry:
    """Cross-sectional funding: long the cheapest funding, short the dearest.

    Hypothesis: crowded longs pay persistent funding and later underperform.
    The book collects the funding spread and carries price risk.
    """

    window: int = 7
    top: int = 30
    share: float = 0.2
    every: int = 7
    target: float = 0.15
    cap: float = 2.0

    def weights(self, panel: Panel) -> pd.DataFrame:
        returns = _returns(panel)
        member = panel.universe(self.top)
        # shift: the settlement stamped at the decision instant is not yet tradable information
        paid = panel.frame("funding").shift().rolling(self.window, min_periods=self.window).mean()
        raw = -_long_short(paid.where(member), self.share)
        return _hold(vol_target(raw, returns, self.target, cap=self.cap), self.every)


@dataclass(frozen=True)
class CashCarry:
    """Delta-neutral funding harvest: hold spot, short the same perpetual.

    Hypothesis: leveraged longs pay shorts for balance-sheet. Enter a pair
    when trailing funding annualises above `enter` and leave below `leave`.
    `gross` is spot plus short exposure over equity; 1.0 means no leverage.
    """

    bases: tuple[str, ...] = ("BTC", "ETH")
    window: int = 14
    enter: float = 0.10
    leave: float = 0.0
    gross: float = 1.0

    def weights(self, panel: Panel) -> pd.DataFrame:
        out = pd.DataFrame(0.0, index=panel.index, columns=panel.symbols)
        changed = np.zeros(len(panel.index), dtype=bool)
        changed[0] = True
        funding, close = panel.frame("funding"), panel.frame("close")
        for base in self.bases:
            perp, spot = f"{base}USDT", f"{base}USDT.S"
            rate = (funding[perp].shift().rolling(self.window, min_periods=self.window).mean() * YEAR).to_numpy()
            ready = (close[perp].notna() & close[spot].notna()).to_numpy()
            on, state = False, np.zeros(len(rate))
            for i, value in enumerate(rate):
                if not ready[i] or not np.isfinite(value):
                    on = False
                elif not on and value > self.enter:
                    on = True
                elif on and value < self.leave:
                    on = False
                state[i] = on
            size = self.gross / 2 / len(self.bases)
            out[spot], out[perp] = state * size, -state * size
            changed[1:] |= state[1:] != state[:-1]
        # Decide only when a pair switches; in between the hedged quantities are held.
        return out.where(pd.Series(changed, index=out.index), np.nan, axis=0)

    @property
    def pairs(self) -> tuple[tuple[str, str], ...]:
        return tuple((f"{b}USDT.S", f"{b}USDT") for b in self.bases)


def _long_short(score: pd.DataFrame, share: float) -> pd.DataFrame:
    """Equal-weight top and bottom shares; each side sums to one half."""
    count = score.notna().sum(axis=1)
    k = np.floor(count * share).clip(lower=1)
    high = score.rank(axis=1, ascending=False, method="first")
    low = score.rank(axis=1, ascending=True, method="first")
    enough = count >= 5
    long = high.le(k, axis=0) & enough.to_numpy()[:, None]
    short = low.le(k, axis=0) & enough.to_numpy()[:, None]
    return (long.astype(float) - short.astype(float)).div(2 * k.where(enough, np.nan), axis=0).fillna(0.0)
