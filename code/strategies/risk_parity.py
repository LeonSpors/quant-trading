"""
Naive risk parity (inverse-volatility weights), as discussed in Asness, Frazzini & Pedersen (2012).
Each month: weight every asset by 1 / its 6-month volatility, so each contributes
roughly the same risk. Compared with a 60/40 stock/bond portfolio.

Guide: strategies/multi-asset/risk-parity.md
By @MAXdeg0 · https://x.com/MAXdeg0 · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from qtlib import base_args, load_prices, backtest, report, rebalance_monthly, maybe_plot

def main():
    p = base_args(__doc__.splitlines()[1], ["SPY", "TLT", "IEF", "GLD", "DBC"], start="2007-01-01")
    p.add_argument("--window", type=int, default=126)
    a = p.parse_args()
    px = load_prices(a.tickers, a.start, a.end, a.synthetic)
    r = px.pct_change()
    inv = 1 / r.rolling(a.window).std()
    w = rebalance_monthly(inv.div(inv.sum(axis=1), axis=0).fillna(0))
    res = backtest(px, w, a.cost_bps)
    bench = 0.6 * r[a.tickers[0]] + 0.4 * r[a.tickers[2]]
    report(res, "inverse-vol risk parity", bench)
    maybe_plot(res, "risk parity", a.plot, bench)

if __name__ == "__main__":
    main()
