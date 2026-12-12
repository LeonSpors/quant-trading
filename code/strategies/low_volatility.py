"""
Low-volatility anomaly (Ang, Hodrick, Xing & Zhang, 2006; Baker, Bradley & Wurgler, 2011).
Each month: hold the 30% of stocks with the lowest 1-year volatility, equal weight.
Compare risk-adjusted returns against the equal-weight universe.

Guide: strategies/equities/low-volatility.md
By @MAXdeg0 · https://x.com/MAXdeg0 · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from qtlib import base_args, load_prices, backtest, report, rebalance_monthly, rank_long_only, maybe_plot

UNIVERSE = ["AAPL", "MSFT", "AMZN", "JPM", "XOM", "JNJ", "PG", "KO", "PEP", "WMT", "HD", "BAC", "CVX", "PFE", "MRK", "INTC", "CSCO", "ORCL", "DIS", "MCD", "NKE", "T", "VZ", "MMM", "CAT", "BA", "GE", "IBM", "AMGN", "UNH"]

def main():
    p = base_args(__doc__.splitlines()[1], UNIVERSE)
    p.add_argument("--window", type=int, default=252)
    a = p.parse_args()
    px = load_prices(a.tickers, a.start, a.end, a.synthetic)
    vol = px.pct_change().rolling(a.window).std()
    w = rebalance_monthly(rank_long_only(-vol, 0.3))
    res = backtest(px, w, a.cost_bps)
    report(res, "low volatility", px.pct_change().mean(axis=1))
    maybe_plot(res, "low volatility", a.plot, px.pct_change().mean(axis=1))

if __name__ == "__main__":
    main()
