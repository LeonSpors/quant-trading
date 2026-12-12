"""
Time-series momentum / trend following (Moskowitz, Ooi & Pedersen, 2012).
For each asset on its own: if the past 12-month return is positive go long, else go short.
Each position is scaled to 10% annual volatility (inverse-vol sizing), then averaged.

Guide: strategies/multi-asset/time-series-momentum.md
By @MAXdeg0 · https://x.com/MAXdeg0 · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from qtlib import base_args, load_prices, backtest, report, rebalance_monthly, maybe_plot

ASSETS = ["SPY", "EFA", "EEM", "TLT", "IEF", "GLD", "DBC", "UUP", "VNQ", "HYG"]

def main():
    p = base_args(__doc__.splitlines()[1], ASSETS, start="2008-01-01")
    p.add_argument("--lookback", type=int, default=252)
    p.add_argument("--target-vol", type=float, default=0.10)
    p.add_argument("--long-only", action="store_true", help="go to cash instead of short")
    a = p.parse_args()
    px = load_prices(a.tickers, a.start, a.end, a.synthetic)
    rets = px.pct_change()
    signal = np.sign(px / px.shift(a.lookback) - 1)
    if a.long_only:
        signal = signal.clip(lower=0)
    vol = rets.ewm(span=60).std() * np.sqrt(252)
    w = (signal * a.target_vol / vol) / px.shape[1]
    w = rebalance_monthly(w.clip(-1, 1).fillna(0))
    res = backtest(px, w, a.cost_bps)
    report(res, "time-series momentum", rets.mean(axis=1))
    maybe_plot(res, "time-series momentum", a.plot, rets.mean(axis=1))

if __name__ == "__main__":
    main()
