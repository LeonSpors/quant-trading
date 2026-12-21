"""Pre-declared studies: one primary rule and its neighbours per strategy class.

The variants below were fixed before the first run on market data and every
one of them is recorded in the registry, whether it worked or not. Studies
only ever see development bars; the final year stays sealed.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import lifecycle, registry, stats
from .data import Panel
from .engine import Costs, Limits, causal, run
from .strategies import CashCarry, CrossMomentum, FundingCarry, Trend

FAMILIES = {
    # Time-series momentum. Primary: 30 and 90 day sign, ten most liquid, long and short.
    "trend": [Trend()]
    + [Trend(lookbacks=look, short=short) for look in ((14,), (30,), (90,), (180,)) for short in (True, False)]
    + [Trend(short=False)]
    + [Trend(top=top, short=short) for top in (5, 20) for short in (True, False)],
    # Cross-sectional momentum. Primary: 30 day winners minus losers, weekly.
    "cross": [CrossMomentum()]
    + [CrossMomentum(lookback=look, sign=sign) for look in (7, 14, 90) for sign in (1, -1)]
    + [CrossMomentum(sign=-1)]
    + [CrossMomentum(top=20, sign=sign) for sign in (1, -1)],
    # Cross-sectional funding. Primary: seven day funding, weekly.
    "funding": [FundingCarry()]
    + [FundingCarry(window=w, every=e) for w in (3, 7, 30) for e in (1, 7) if (w, e) != (7, 7)],
    # Cash and carry. Primary: BTC and ETH, 14 day funding above 10% a year, unlevered.
    "carry": [CashCarry()]
    + [CashCarry(window=w, enter=e) for w in (7, 14, 30) for e in (0.05, 0.10, 0.20) if (w, e) != (14, 0.10)]
    + [CashCarry(enter=-1.0, leave=-2.0), CashCarry(gross=1.8)],
}
HYPOTHESES = {
    "trend": "Trends in liquid perpetuals persist over weeks; the trend follower is paid by late deleveraging and slow information diffusion.",
    "cross": "Relative winners keep outperforming relative losers for weeks; the counterparty is the investor who rebalances into laggards.",
    "funding": "Contracts with crowded, expensive longs underperform; the book is paid funding by leveraged longs.",
    "carry": "Leveraged longs pay shorts for balance sheet; a hedged holder earns funding and bears basis and venue risk.",
}
STRESS = {
    "double_costs": dict(costs=Costs().scaled(2)),
    "delayed": dict(delay=2),
    "double_costs_delayed": dict(costs=Costs().scaled(2), delay=2),
    "triple_costs": dict(costs=Costs().scaled(3)),
}


def label(strategy) -> str:
    body = registry.describe(strategy)
    return body.pop("kind") + "(" + ", ".join(f"{k}={v}" for k, v in body.items()) + ")"


def simulate(panel: Panel, strategy, capital=500.0, costs=Costs(), limits=Limits(), delay=1, end=None):
    return run(panel, strategy.weights(panel), capital, costs, limits, start=registry.START, end=end, delay=delay, pairs=getattr(strategy, "pairs", ()))


def control(strategy) -> bool:
    """Mirrors, always-on and levered variants test other hypotheses than the primary."""
    return getattr(strategy, "sign", 1) < 0 or getattr(strategy, "enter", 0) < 0 or getattr(strategy, "gross", 1.0) != 1.0


def trades(episodes: pd.DataFrame) -> pd.DataFrame:
    """One row per underlying and entry day, so a hedged pair counts as one trade."""
    if not len(episodes):
        return episodes
    legs = episodes.assign(symbol=episodes["symbol"].str.removesuffix(".S"))
    return legs.groupby(["symbol", "opened"], as_index=False).agg(closed=("closed", "max"), side=("side", "first"), pnl=("pnl", "sum"))


def study(panel: Panel, family: str, capital: float = 500.0, out: Path | None = None, registry_path: Path = registry.REGISTRY, log=print) -> dict:
    """Run one family on development bars and return its evidence and gate reviews."""
    variants = FAMILIES[family]
    primary = variants[0]
    stamp = dict(dataset=panel.dataset, code=registry.code_hash(), start=str(registry.START.date()), end=str(panel.index[-1].date()), capital=capital)
    market = panel.frame("close")["BTCUSDT"]
    market_returns = market.pct_change(fill_method=None)

    results, matrix = {}, {}
    for variant in variants:
        result = simulate(panel, variant, capital)
        name = label(variant)
        results[name] = result
        matrix[name] = result.net
        numbers = stats.summary(result.daily, trades(result.episodes), capital)
        registry.append(dict(
            event="variant", family=family, role="base", strategy=registry.describe(variant),
            costs=registry.describe(Costs()), limits=registry.describe(Limits()), delay=1, **stamp,
            metrics={k: numbers.get(k) for k in ("sharpe", "total_net", "total_gross", "max_drawdown", "trades", "turnover_per_year")},
        ), registry_path)
        log(f"  {name}: Sharpe {numbers['sharpe']:.2f}, net {numbers['total_net']:+.1%}, gross {numbers['total_gross']:+.1%}, drawdown {numbers['max_drawdown']:.1%}")
    matrix = pd.DataFrame(matrix)
    name = label(primary)
    base = results[name]
    numbers = stats.summary(base.daily, trades(base.episodes), capital)

    stress = {}
    for key, change in STRESS.items():
        result = simulate(panel, primary, capital, **change)
        stress[key] = stats.summary(result.daily, result.episodes, capital)
        registry.append(dict(
            event="variant", family=family, role=key, strategy=registry.describe(primary),
            costs=registry.describe(change.get("costs", Costs())), limits=registry.describe(Limits()), delay=change.get("delay", 1), **stamp,
            metrics={k: stress[key].get(k) for k in ("sharpe", "total_net", "max_drawdown")},
        ), registry_path)
    small = simulate(panel, primary, 180.0)
    small_numbers = stats.summary(small.daily, small.episodes, 180.0)
    registry.append(dict(
        event="variant", family=family, role="capital_180", strategy=registry.describe(primary), costs=registry.describe(Costs()),
        limits=registry.describe(Limits()), delay=1, **{**stamp, "capital": 180.0},
        metrics={k: small_numbers.get(k) for k in ("sharpe", "total_net", "max_drawdown")},
    ), registry_path)

    try:
        causal(primary, panel)
        is_causal = True
    except AssertionError:
        is_causal = False
    ratios = {k: stats.sharpe(v) for k, v in matrix.items()}
    everything = [r["metrics"]["sharpe"] for r in registry.trials(path=registry_path) if r["code"] == stamp["code"] and r["dataset"] == stamp["dataset"]]
    neighbours = [ratios[label(v)] for v in variants[1:] if not control(v)]
    delayed_base = min(numbers["sharpe"], stress["delayed"]["sharpe"])
    deflated = stats.deflated_sharpe(base.net, ratios.values())
    deflated_all = stats.deflated_sharpe(base.net, everything)
    overfit = stats.overfit_probability(matrix)
    folds = stats.walk_forward(matrix)
    forward = folds.attrs["returns"]
    resampled = stats.bootstrap(base.net)
    years = stats.by_year(base.daily)
    by_symbol = trades(base.episodes).groupby("symbol")["pnl"].sum() if len(base.episodes) else pd.Series(dtype=float)
    profit = by_symbol[by_symbol > 0]
    best_days = np.sort(base.net.to_numpy())[::-1][:5]
    without_best = float(np.prod(1 + base.net.to_numpy()) / np.prod(1 + best_days) - 1)

    evidence = dict(
        hypothesis_written=True, variants_declared=len(variants), data_verified=panel.dataset != "unverified", causal=is_causal,
        days=numbers["days"], trades=numbers["trades"], sharpe=delayed_base, trials_counted=len(everything), max_drawdown=numbers["max_drawdown"], total_net=numbers["total_net"],
        deflated_sharpe_probability=deflated_all["probability"], overfit_probability=overfit["probability"],
        neighbours_positive=float(np.mean([v > 0 for v in neighbours])),
        sharpe_double_costs=stress["double_costs"]["sharpe"], sharpe_delayed=stress["delayed"]["sharpe"],
        walk_forward_sharpe=stats.sharpe(forward) if len(forward) else None,
        positive_years=float(np.mean([y["net"] > 0 for y in years.values()])),
        pnl_without_top2=numbers.get("pnl_without_top2"),
        largest_symbol_share=float(profit.max() / profit.sum()) if len(profit) else None,
        prob_drawdown_within_limit=resampled["prob_drawdown_within_limit"],
    )
    stage, reviews = "RESEARCH", {}
    while stage in ("RESEARCH", "BACKTEST", "VALIDATION"):
        reviews[stage] = lifecycle.review(stage, evidence)
        following = lifecycle.advance(stage, evidence)
        if following == stage:
            break
        stage = following
    report = dict(
        family=family, hypothesis=HYPOTHESES[family], primary=name, stamp=stamp, stage_reached=stage,
        metrics=numbers, capital_180=small_numbers, stress=stress, bootstrap=resampled,
        deflated_sharpe_family=deflated, deflated_sharpe_all_recorded=deflated_all, overfitting=overfit,
        walk_forward=dict(
            folds=len(folds), sharpe=stats.sharpe(forward) if len(forward) else None,
            net=float(np.prod(1 + forward) - 1) if len(forward) else None,
            picks=folds["pick"].value_counts().to_dict() if len(folds) else {},
        ),
        years=years, regimes=stats.by_regime(base.daily, market), market=stats.beta(base.net, market_returns),
        without_five_best_days=without_best,
        symbols=dict(profit_by_symbol=by_symbol.sort_values(ascending=False).round(2).head(10).to_dict(), loss_by_symbol=by_symbol.sort_values().round(2).head(5).to_dict()),
        events=base.events["kind"].value_counts().to_dict() if len(base.events) else {},
        filled=dict(mean_positions=float(base.daily["positions"].mean()), mean_gross=float(base.daily["gross_exposure"].mean())),
        variants={k: dict(sharpe=v, net=float(np.prod(1 + matrix[k]) - 1), max_drawdown=stats.drawdown(np.concatenate([[1.0], np.cumprod(1 + matrix[k].to_numpy())]))[0]) for k, v in ratios.items()},
        evidence=evidence, reviews=reviews,
    )
    if out is not None:
        out = Path(out)
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{family}.json").write_text(json.dumps(report, indent=1, default=str))
        matrix.to_csv(out / f"{family}_daily_net.csv")
        base.daily.to_csv(out / f"{family}_primary_daily.csv")
        base.fills.to_csv(out / f"{family}_primary_fills.csv", index=False)
    return report


def combine(reports_dir: Path, families=tuple(FAMILIES)) -> dict:
    """Correlations of the primary rules and an equal-risk blend of their daily returns.

    A blend of return streams, not a joint simulation: shared margin, netting
    of opposite orders and lot effects at the smaller sleeve sizes are ignored.
    """
    series = {}
    for family in families:
        path = Path(reports_dir) / f"{family}_primary_daily.csv"
        if path.exists():
            series[family] = pd.read_csv(path, index_col=0, parse_dates=True)["net"]
    frame = pd.DataFrame(series).dropna()
    risk = frame.std()
    weights = (1 / risk) / (1 / risk).sum()
    blend = (frame * weights).sum(axis=1)
    equity = np.cumprod(1 + blend.to_numpy())
    return dict(
        days=len(frame), correlation=frame.corr().round(3).to_dict(), weights=weights.round(3).to_dict(),
        sharpe={k: stats.sharpe(v) for k, v in frame.items()}, blend_sharpe=stats.sharpe(blend),
        blend_net=float(equity[-1] - 1), blend_monthly_geometric=float(equity[-1] ** (30 / len(frame)) - 1),
        blend_max_drawdown=stats.drawdown(np.concatenate([[1.0], equity]))[0],
        note="In-sample inverse-volatility weights; descriptive only.",
    )
