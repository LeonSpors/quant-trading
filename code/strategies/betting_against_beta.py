"""
Betting against beta (Frazzini & Pedersen, 2014), simplified.
Rank stocks by 1-year beta to the market. Long low-beta, short high-beta,
each leg scaled so the portfolio's beta is ~0.

Guide: strategies/equities/betting-against-beta.md
By @MAXdeg0 · https://x.com/MAXdeg0 · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from qtlib import base_args, load_prices, backtest, report, rebalance_monthly, maybe_plot

UNIVERSE = ["SPY", "AAPL", "MSFT", "AMZN", "JPM", "XOM", "JNJ", "PG", "KO", "PEP", "WMT", "HD", "BAC", "CVX", "PFE", "MRK", "INTC", "CSCO", "ORCL", "DIS", "MCD", "NKE", "T", "VZ", "CAT", "BA", "GE", "IBM", "AMGN", "UNH", "NVDA"]

def main():
    p = base_args(__doc__.splitlines()[1], UNIVERSE)
    p.add_argument("--window", type=int, default=252)
    a = p.parse_args()
    mkt = a.tickers[0]
    px = load_prices(a.tickers, a.start, a.end, a.synthetic)
    r = px.pct_change()
    stocks = [t for t in px.columns if t != mkt]
    beta = r[stocks].rolling(a.window).cov(r[mkt]).div(r[mkt].rolling(a.window).var(), axis=0)
    rk = beta.rank(axis=1, pct=True)
    low, high = (rk <= 0.3).astype(float), (rk > 0.7).astype(float)
    low = low.div(low.sum(axis=1), axis=0); high = high.div(high.sum(axis=1), axis=0)
    b_low = (low * beta).sum(axis=1); b_high = (high * beta).sum(axis=1)
    w = low.div(b_low, axis=0) - high.div(b_high, axis=0)          # each leg has beta 1
    w = w.replace([np.inf, -np.inf], 0).fillna(0)
    w = w.div(w.abs().sum(axis=1).replace(0, np.nan), axis=0).fillna(0) * 2   # gross 2
    w = rebalance_monthly(w)
    w[mkt] = 0.0
    res = backtest(px, w[px.columns], a.cost_bps)
    report(res, "betting against beta", r[mkt])
    maybe_plot(res, "BAB", a.plot)

if __name__ == "__main__":
    main()
