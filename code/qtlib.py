"""
qtlib: a tiny, honest backtesting helper for awesome-astra-trading.

One file, three jobs:
  1. load_prices()  -> daily prices from Yahoo Finance (or synthetic data offline)
  2. backtest()     -> turn target weights into returns, with next-bar execution and costs
  3. report()       -> the numbers that matter: CAGR, vol, Sharpe, max drawdown, turnover

Rules this file enforces so your backtest does not lie to you:
  * Signals computed on day t are traded at the close of day t+1 (no look-ahead).
  * Every change in weight pays a cost (default 10 bps per unit of turnover).
  * Results are printed for the full sample AND the last 30% (a hold-out you did not tune on).

Made by @MAXdeg0  ->  https://x.com/MAXdeg0
Learn the maths      ->  https://hft.md
Educational only. Not investment advice.
"""
from __future__ import annotations

import argparse
import math

import numpy as np
import pandas as pd

TRADING_DAYS = 252

# --------------------------------------------------------------------------- data
def synthetic_prices(tickers, start="2005-01-01", end="2025-12-31", seed=7,
                     with_open=False):
    """Correlated random-walk prices with a little momentum, for offline testing.

    The numbers mean nothing about real markets. They exist so every script runs
    without internet and so you can see what a strategy does on pure noise
    (a good strategy should NOT look brilliant here).
    """
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start, end)
    n, k = len(dates), len(tickers)
    common = rng.normal(0, 0.008, size=(n, 1))
    idio = rng.normal(0, 0.012, size=(n, k))
    drift = rng.uniform(0.0000, 0.0005, size=k)
    rets = common + idio + drift
    # mild persistence so trend rules have something to find
    for t in range(1, n):
        rets[t] += 0.03 * rets[t - 1]
    close = pd.DataFrame(100 * np.exp(np.cumsum(rets, axis=0)), index=dates, columns=list(tickers))
    if not with_open:
        return close
    gap = rng.normal(0, 0.004, size=(n, k))
    open_ = close.shift(1).fillna(close.iloc[0]) * np.exp(gap)
    return close, open_

def load_prices(tickers, start="2005-01-01", end=None, synthetic=False, with_open=False):
    """Adjusted daily close prices (and optionally opens) as a DataFrame [date x ticker]."""
    tickers = list(tickers)
    if synthetic:
        return synthetic_prices(tickers, start=start, end=end or "2025-12-31", with_open=with_open)
    try:
        import yfinance as yf
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("pip install yfinance   (or run with --synthetic)") from exc
    data = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    if data.empty:
        raise SystemExit("No data downloaded. Check tickers/internet, or run with --synthetic.")
    close = data["Close"] if isinstance(data.columns, pd.MultiIndex) else data[["Close"]].rename(columns={"Close": tickers[0]})
    close = close.dropna(how="all")
    if not with_open:
        return close
    open_ = data["Open"] if isinstance(data.columns, pd.MultiIndex) else data[["Open"]].rename(columns={"Open": tickers[0]})
    return close, open_.reindex(close.index)

# --------------------------------------------------------------------------- engine
def backtest(prices: pd.DataFrame, weights: pd.DataFrame, cost_bps: float = 10.0,
             lag: int = 1) -> pd.DataFrame:
    """Daily portfolio returns from target weights.

    weights[t] is decided with information up to the close of day t.
    It is applied from day t+lag onward, so the first return it earns is t+lag -> t+lag+1.
    cost_bps is charged on turnover (sum of absolute weight changes).
    """
    prices = prices.sort_index()
    weights = weights.reindex(prices.index).ffill().fillna(0.0)
    held = weights.shift(lag).fillna(0.0)
    asset_rets = prices.pct_change().fillna(0.0)
    gross = (held * asset_rets).sum(axis=1)
    turnover = held.diff().abs().sum(axis=1).fillna(held.abs().sum(axis=1))
    costs = turnover * cost_bps / 10_000
    out = pd.DataFrame({"gross": gross, "cost": costs, "net": gross - costs, "turnover": turnover})
    first = held.abs().sum(axis=1).gt(0).idxmax() if held.abs().sum().sum() > 0 else prices.index[0]
    return out.loc[first:]

# --------------------------------------------------------------------------- stats
def stats(rets: pd.Series) -> dict:
    rets = rets.dropna()
    if len(rets) < 20:
        return {}
    equity = (1 + rets).cumprod()
    years = len(rets) / TRADING_DAYS
    cagr = equity.iloc[-1] ** (1 / years) - 1 if equity.iloc[-1] > 0 else -1.0
    vol = rets.std() * math.sqrt(TRADING_DAYS)
    sharpe = rets.mean() / rets.std() * math.sqrt(TRADING_DAYS) if rets.std() > 0 else 0.0
    dd = equity / equity.cummax() - 1
    t_stat = sharpe * math.sqrt(years)
    return {
        "years": round(years, 1),
        "CAGR %": round(100 * cagr, 2),
        "Vol %": round(100 * vol, 2),
        "Sharpe": round(sharpe, 2),
        "t-stat": round(t_stat, 2),
        "MaxDD %": round(100 * dd.min(), 2),
        "Hit rate %": round(100 * (rets > 0).mean(), 1),
    }

def report(result: pd.DataFrame, name: str = "strategy", benchmark: pd.Series | None = None,
           holdout: float = 0.30) -> pd.DataFrame:
    """Print full-sample and hold-out stats side by side."""
    split = result.index[int(len(result) * (1 - holdout))]
    rows = {
        f"{name} (net, full)": stats(result["net"]),
        f"{name} (net, last {int(holdout*100)}%)": stats(result["net"].loc[split:]),
        f"{name} (gross, full)": stats(result["gross"]),
    }
    if benchmark is not None:
        b = benchmark.reindex(result.index).fillna(0.0)
        rows["benchmark (full)"] = stats(b)
        rows[f"benchmark (last {int(holdout*100)}%)"] = stats(b.loc[split:])
    table = pd.DataFrame(rows).T
    avg_turn = result["turnover"].mean() * TRADING_DAYS
    pd.set_option("display.width", 160)
    print("\n" + "=" * 78)
    print(f" {name}   |   avg annual turnover: {avg_turn:.1f}x   |   hold-out starts {split.date()}")
    print("=" * 78)
    print(table.to_string())
    print("-" * 78)
    print(" Sharpe needs roughly (2 / Sharpe)^2 years to be trusted. t-stat > 2 is the bare minimum.")
    print(" Ask GPT-6.3 Astra to stress-test this: https://github.com/maxdeg0/awesome-astra-trading/blob/main/backtesting/README.md")
    print(" More free quant tools: https://hft.md  ·  follow https://x.com/MAXdeg0")
    return table

# --------------------------------------------------------------------------- helpers
def month_ends(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    s = pd.Series(index, index=index)
    return pd.DatetimeIndex(s.groupby([index.year, index.month]).last().values)

def rebalance_monthly(weights: pd.DataFrame) -> pd.DataFrame:
    """Keep only month-end weights, hold them until the next month-end."""
    me = month_ends(weights.index)
    mask = weights.index.isin(me)
    return weights.loc[mask].reindex(weights.index).ffill().fillna(0.0)

def rank_long_short(score: pd.DataFrame, top: float = 0.2) -> pd.DataFrame:
    """Long the top quantile, short the bottom quantile, dollar neutral, gross = 2."""
    r = score.rank(axis=1, pct=True)
    n = score.notna().sum(axis=1).replace(0, np.nan)
    long = (r > 1 - top).astype(float)
    short = (r <= top).astype(float)
    long = long.div(long.sum(axis=1).replace(0, np.nan), axis=0)
    short = short.div(short.sum(axis=1).replace(0, np.nan), axis=0)
    w = (long - short).where(n.notna(), 0.0)
    return w.fillna(0.0)

def rank_long_only(score: pd.DataFrame, top: float = 0.2) -> pd.DataFrame:
    r = score.rank(axis=1, pct=True)
    long = (r > 1 - top).astype(float)
    return long.div(long.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)

def base_args(description: str, default_tickers: list[str], start: str = "2005-01-01"):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--tickers", nargs="+", default=default_tickers)
    p.add_argument("--start", default=start)
    p.add_argument("--end", default=None)
    p.add_argument("--cost-bps", type=float, default=10.0, help="cost per unit of turnover, in basis points")
    p.add_argument("--synthetic", action="store_true", help="run offline on random data")
    p.add_argument("--plot", action="store_true", help="save an equity curve PNG")
    return p

def maybe_plot(result: pd.DataFrame, name: str, enabled: bool, benchmark: pd.Series | None = None):
    if not enabled:
        return
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 4.5))
    (1 + result["net"]).cumprod().plot(ax=ax, label=f"{name} (net)", lw=1.6)
    if benchmark is not None:
        (1 + benchmark.reindex(result.index).fillna(0)).cumprod().plot(ax=ax, label="benchmark", lw=1, alpha=.7)
    ax.set_yscale("log"); ax.set_title(f"{name}  ·  awesome-astra-trading  ·  @MAXdeg0"); ax.legend()
    path = f"{name.replace(' ', '_').lower()}.png"
    fig.tight_layout(); fig.savefig(path, dpi=130)
    print(f" saved {path}")
