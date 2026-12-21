"""Performance metrics and tests against luck, selection and overfitting.

Returns are daily and crypto trades every day, so a year has 365 periods.
The monthly figure is the 30-day geometric equivalent and is withheld below
30 complete days. All tests describe the sample; none proves a future edge.
"""

from __future__ import annotations

import math
from itertools import combinations
from statistics import NormalDist

import numpy as np
import pandas as pd

YEAR = 365
NORMAL = NormalDist()
EULER = 0.5772156649015329


def drawdown(equity: np.ndarray) -> tuple[float, int]:
    """Largest peak-to-trough loss and the longest stretch below a prior peak in days."""
    equity = np.asarray(equity, dtype=float)
    peak = np.maximum.accumulate(equity)
    under = equity < peak
    longest = run = 0
    for flag in under:
        run = run + 1 if flag else 0
        longest = max(longest, run)
    with np.errstate(invalid="ignore", divide="ignore"):
        depth = np.where(peak > 0, equity / peak - 1, -1.0)
    return float(depth.min()) if len(depth) else 0.0, int(longest)


def sharpe(returns) -> float:
    r = np.asarray(returns, dtype=float)
    spread = r.std(ddof=1) if len(r) > 1 else 0.0
    return float(r.mean() / spread * math.sqrt(YEAR)) if spread > 0 else 0.0


def sharpe_error(returns) -> float:
    """Standard error of the annual Sharpe ratio allowing skew and fat tails (Mertens)."""
    r = np.asarray(returns, dtype=float)
    if len(r) < 3 or r.std(ddof=1) == 0:
        return float("nan")
    s = r.mean() / r.std(ddof=1)
    z = (r - r.mean()) / r.std(ddof=0)
    skew, kurt = float((z**3).mean()), float((z**4).mean())
    return math.sqrt(max(1 - skew * s + (kurt - 1) / 4 * s * s, 0.0) / (len(r) - 1)) * math.sqrt(YEAR)


def probabilistic_sharpe(returns, benchmark: float = 0.0) -> float:
    """Probability that the true annual Sharpe exceeds `benchmark` (Bailey, Lopez de Prado)."""
    error = sharpe_error(returns)
    if not error or math.isnan(error):
        return float("nan")
    return NORMAL.cdf((sharpe(returns) - benchmark) / error)


def deflated_sharpe(returns, trial_sharpes) -> dict:
    """Probabilistic Sharpe against the best ratio expected from the tried variants by luck."""
    trials = np.asarray(list(trial_sharpes), dtype=float)
    n = len(trials)
    if n < 2:
        return dict(trials=n, hurdle=0.0, probability=probabilistic_sharpe(returns))
    spread = trials.std(ddof=1)
    hurdle = spread * ((1 - EULER) * NORMAL.inv_cdf(1 - 1 / n) + EULER * NORMAL.inv_cdf(1 - 1 / (n * math.e)))
    return dict(trials=n, hurdle=float(hurdle), probability=probabilistic_sharpe(returns, hurdle))


def summary(daily: pd.DataFrame, episodes: pd.DataFrame | None = None, capital: float | None = None) -> dict:
    """Every headline number for one simulated or observed daily ledger."""
    net, n = daily["net"].to_numpy(dtype=float), len(daily)
    if n < 2:
        return dict(days=n)
    equity = np.cumprod(1 + net)
    total = float(equity[-1] - 1)
    depth, under = drawdown(np.concatenate([[1.0], equity]))
    years = n / YEAR
    growth = float(equity[-1] ** (1 / years) - 1) if equity[-1] > 0 else -1.0
    downside = math.sqrt(float((np.minimum(net, 0) ** 2).mean())) * math.sqrt(YEAR)
    wins, losses = net[net > 0].sum(), -net[net < 0].sum()
    tail = np.sort(net)[: max(1, int(0.05 * n))]
    monthly = pd.Series(net, index=daily.index).add(1).groupby(pd.Grouper(freq="MS")).prod() - 1
    gross_total = float(np.prod(1 + daily["gross"].to_numpy(dtype=float)) - 1)
    base = float(capital) if capital else 1.0
    cost = {k: float(daily[k].sum()) / base for k in ("fee", "slip", "funding")}
    price = float(daily["price"].sum()) / base
    out = dict(
        days=n,
        total_net=total,
        total_gross=gross_total,
        cagr=growth,
        monthly_geometric=float(equity[-1] ** (30 / n) - 1) if n >= 30 and equity[-1] > 0 else None,
        volatility=float(net.std(ddof=1) * math.sqrt(YEAR)),
        sharpe=sharpe(net),
        sharpe_error=sharpe_error(net),
        sharpe_gross=sharpe(daily["gross"]),
        prob_sharpe_positive=probabilistic_sharpe(net),
        sortino=float(net.mean() * YEAR / downside) if downside > 0 else 0.0,
        max_drawdown=depth,
        calmar=float(growth / -depth) if depth < 0 else 0.0,
        drawdown_days=under,
        hit_rate_days=float((net > 0).sum() / max(1, (net != 0).sum())),
        profit_factor_days=float(wins / losses) if losses > 0 else float("inf"),
        skew=float(pd.Series(net).skew()),
        kurtosis=float(pd.Series(net).kurt()),
        var_95=float(np.quantile(net, 0.05)),
        expected_shortfall_95=float(tail.mean()),
        worst_day=float(net.min()),
        worst_month=float(monthly.min()),
        positive_months=float((monthly > 0).mean()),
        turnover_per_year=float(daily["turnover"].mean() * YEAR),
        exposure_mean=float(daily["gross_exposure"].mean()),
        days_invested=float((daily["positions"] > 0).mean()),
        price_pnl=price,
        fees=cost["fee"],
        slippage=cost["slip"],
        funding_paid=cost["funding"],
        cost_share_of_price_pnl=float((cost["fee"] + cost["slip"]) / abs(price)) if price else None,
    )
    if episodes is not None and len(episodes):
        pnl = episodes["pnl"].to_numpy(dtype=float)
        won, lost = pnl[pnl > 0], pnl[pnl <= 0]
        days_held = (episodes["closed"] - episodes["opened"]).dt.days
        out.update(
            trades=len(pnl),
            trades_per_year=float(len(pnl) / years),
            trade_win_rate=float(len(won) / len(pnl)),
            trade_expectancy=float(pnl.mean()),
            trade_average_win=float(won.mean()) if len(won) else 0.0,
            trade_average_loss=float(lost.mean()) if len(lost) else 0.0,
            trade_profit_factor=float(won.sum() / -lost.sum()) if lost.sum() < 0 else float("inf"),
            trade_days_median=float(days_held.median()),
            top2_share_of_profit=float(np.sort(won)[-2:].sum() / won.sum()) if len(won) else None,
            pnl_without_top2=float(pnl.sum() - np.sort(pnl)[-2:].sum()),
        )
    else:
        out.update(trades=0)
    return out


def bootstrap(returns, target_monthly: float = 0.0618, limit_drawdown: float = 0.20, samples: int = 2000, block: int = 20, seed: int = 42) -> dict:
    """Stationary block bootstrap (Politis and Romano) of the daily net returns.

    Blocks keep short-range dependence. The resamples cannot contain regimes
    that the sample lacks, and they do not rerun sizing or exchange rules.
    """
    r = np.asarray(returns, dtype=float)
    n = len(r)
    rng = np.random.default_rng(seed)
    ratios, months, depths = np.empty(samples), np.empty(samples), np.empty(samples)
    for k in range(samples):
        jump = rng.random(n) < 1 / block
        jump[0] = True
        starts = rng.integers(0, n, size=n)
        offset = np.arange(n) - np.maximum.accumulate(np.where(jump, np.arange(n), 0))
        origin = np.maximum.accumulate(np.where(jump, np.arange(n), 0))
        path = r[(starts[origin] + offset) % n]
        equity = np.cumprod(1 + path)
        ratios[k] = sharpe(path)
        months[k] = equity[-1] ** (30 / n) - 1 if equity[-1] > 0 else -1.0
        depths[k] = drawdown(np.concatenate([[1.0], equity]))[0]
    band = lambda x: [float(v) for v in np.quantile(x, [0.05, 0.5, 0.95])]  # noqa: E731
    return dict(
        samples=samples,
        block=block,
        sharpe=band(ratios),
        monthly_geometric=band(months),
        max_drawdown=band(depths),
        prob_loss=float((months < 0).mean()),
        prob_target_monthly=float((months >= target_monthly).mean()),
        prob_drawdown_within_limit=float((depths > -limit_drawdown).mean()),
        prob_target_and_limit=float(((months >= target_monthly) & (depths > -limit_drawdown)).mean()),
    )


def overfit_probability(matrix: pd.DataFrame, blocks: int = 16) -> dict:
    """Probability of backtest overfitting by combinatorially symmetric cross-validation.

    For every split of the blocks into two halves the best variant of one
    half is ranked in the other. The result is the share of splits where it
    lands in the worse half of all variants (Bailey, Borwein, Lopez de Prado, Zhu).
    """
    data = matrix.dropna().to_numpy(dtype=float)
    rows, variants = data.shape
    if variants < 2 or rows < blocks * 5:
        return dict(variants=variants, probability=None)
    edges = np.linspace(0, rows, blocks + 1).astype(int)
    count = np.diff(edges).astype(float)
    total = np.array([data[a:b].sum(axis=0) for a, b in zip(edges[:-1], edges[1:])])
    square = np.array([(data[a:b] ** 2).sum(axis=0) for a, b in zip(edges[:-1], edges[1:])])

    def ratio(pick):
        m = count[pick].sum()
        mean = total[pick].sum(axis=0) / m
        var = square[pick].sum(axis=0) / m - mean**2
        return np.where(var > 0, mean / np.sqrt(np.maximum(var, 1e-300)), 0.0)

    every, logits, degrade = set(range(blocks)), [], []
    for inside in combinations(range(blocks), blocks // 2):
        outside = sorted(every - set(inside))
        train, test = ratio(list(inside)), ratio(outside)
        best = int(train.argmax())
        rank = (test <= test[best]).sum() / (variants + 1)
        logits.append(math.log(rank / (1 - rank)))
        degrade.append((train[best], test[best]))
    logits, degrade = np.array(logits), np.array(degrade)
    return dict(
        variants=variants,
        splits=len(logits),
        probability=float((logits <= 0).mean()),
        best_in_sample_sharpe=float(degrade[:, 0].mean() * math.sqrt(YEAR)),
        same_variant_out_of_sample_sharpe=float(degrade[:, 1].mean() * math.sqrt(YEAR)),
        out_of_sample_loss_rate=float((degrade[:, 1] < 0).mean()),
    )


def walk_forward(matrix: pd.DataFrame, train: int = 365, test: int = 90) -> pd.DataFrame:
    """Pick the best trailing-Sharpe variant per fold and record the next unseen window."""
    data = matrix.fillna(0.0)
    rows = []
    for begin in range(train, len(data) - 1, test):
        past, ahead = data.iloc[begin - train : begin], data.iloc[begin : begin + test]
        scores = past.apply(sharpe)
        pick = scores.idxmax()
        rows.append(dict(start=ahead.index[0], end=ahead.index[-1], pick=pick, train_sharpe=float(scores[pick]), chosen=ahead[pick]))
    path = pd.concat([r.pop("chosen") for r in rows]) if rows else pd.Series(dtype=float)
    folds = pd.DataFrame(rows)
    folds.attrs["returns"] = path
    return folds


def by_year(daily: pd.DataFrame) -> dict:
    out = {}
    for year, part in daily.groupby(daily.index.year):
        net = part["net"].to_numpy(dtype=float)
        equity = np.cumprod(1 + net)
        out[str(year)] = dict(
            days=len(part), net=float(equity[-1] - 1), gross=float(np.prod(1 + part["gross"]) - 1),
            sharpe=sharpe(net), max_drawdown=drawdown(np.concatenate([[1.0], equity]))[0],
        )
    return out


def by_regime(daily: pd.DataFrame, market: pd.Series, window: int = 90, edge: float = 0.20) -> dict:
    """Split days by the market's trailing return known the day before (descriptive)."""
    trail = (market / market.shift(window) - 1).shift().reindex(daily.index)
    label = pd.Series(np.where(trail > edge, "bull", np.where(trail < -edge, "bear", "range")), index=daily.index)
    out = {}
    for name, part in daily.groupby(label):
        out[name] = dict(days=len(part), net=float(np.prod(1 + part["net"]) - 1), sharpe=sharpe(part["net"]))
    return out


def beta(returns: pd.Series, market: pd.Series) -> dict:
    pair = pd.DataFrame({"s": returns, "m": market.reindex(returns.index)}).dropna()
    if len(pair) < 30 or pair["m"].var() == 0:
        return dict(beta=None, correlation=None)
    slope = float(pair["s"].cov(pair["m"]) / pair["m"].var())
    return dict(beta=slope, correlation=float(pair["s"].corr(pair["m"])), alpha_annual=float((pair["s"].mean() - slope * pair["m"].mean()) * YEAR))
