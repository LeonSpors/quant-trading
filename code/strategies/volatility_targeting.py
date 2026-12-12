"""
Volatility targeting (Moreira & Muir, 2017).
Hold one asset, but scale exposure each day so its expected volatility is ~15% a year:
exposure = target_vol / recent_vol, capped at a maximum leverage.

Guide: strategies/multi-asset/volatility-targeting.md
By @MAXdeg0 · https://x.com/MAXdeg0 · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from qtlib import base_args, load_prices, backtest, report, maybe_plot

def main():
    p = base_args(__doc__.splitlines()[1], ["SPY"])
    p.add_argument("--target-vol", type=float, default=0.15)
    p.add_argument("--max-lev", type=float, default=1.5)
    a = p.parse_args()
    px = load_prices(a.tickers[:1], a.start, a.end, a.synthetic)
    r = px.pct_change()
    vol = r.ewm(span=20).std() * np.sqrt(252)
    w = (a.target_vol / vol).clip(upper=a.max_lev).fillna(0)
    res = backtest(px, w, a.cost_bps)
    report(res, "vol-targeted", r.iloc[:, 0])
    maybe_plot(res, "vol targeted", a.plot, r.iloc[:, 0])

if __name__ == "__main__":
    main()
