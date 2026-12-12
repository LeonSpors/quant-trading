"""
Tactical asset allocation with a 10-month moving-average filter (Faber, 2007).
Five asset classes, 20% each. At month end, hold an asset only if its price is above
its 10-month (≈210-day) moving average; otherwise that 20% sits in cash.

Guide: strategies/multi-asset/trend-filter-asset-allocation.md
By @MAXdeg0 · https://x.com/MAXdeg0 · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from qtlib import base_args, load_prices, backtest, report, rebalance_monthly, maybe_plot

ASSETS = ["SPY", "EFA", "IEF", "VNQ", "DBC"]

def main():
    p = base_args(__doc__.splitlines()[1], ASSETS, start="2007-01-01")
    p.add_argument("--ma", type=int, default=210)
    a = p.parse_args()
    px = load_prices(a.tickers, a.start, a.end, a.synthetic)
    above = (px > px.rolling(a.ma).mean()).astype(float)
    w = rebalance_monthly(above / px.shape[1])
    res = backtest(px, w, a.cost_bps)
    buy_hold = px.pct_change().mean(axis=1)
    report(res, "GTAA 10-month filter", buy_hold)
    maybe_plot(res, "GTAA filter", a.plot, buy_hold)

if __name__ == "__main__":
    main()
