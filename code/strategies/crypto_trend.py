"""
Crypto trend following (in the spirit of Liu & Tsyvinski, 2021, who document strong
time-series momentum in crypto). Hold BTC/ETH only when price is above its N-day
moving average, sized by inverse volatility. Crypto trades 7 days a week: Yahoo has it.

Guide: strategies/crypto/crypto-trend-following.md
By @MAXdeg0 · https://x.com/MAXdeg0 · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from qtlib import base_args, load_prices, backtest, report, maybe_plot

def main():
    p = base_args(__doc__.splitlines()[1], ["BTC-USD", "ETH-USD"], start="2017-01-01")
    p.add_argument("--ma", type=int, default=50)
    p.add_argument("--target-vol", type=float, default=0.40)
    a = p.parse_args()
    a.cost_bps = a.cost_bps if a.cost_bps != 10.0 else 20.0     # crypto: wider default cost
    px = load_prices(a.tickers, a.start, a.end, a.synthetic)
    r = px.pct_change()
    on = (px > px.rolling(a.ma).mean()).astype(float)
    vol = r.ewm(span=30).std() * np.sqrt(365)
    w = (on * a.target_vol / vol).clip(upper=1.0) / px.shape[1]
    res = backtest(px, w.fillna(0), a.cost_bps)
    report(res, "crypto trend", r.mean(axis=1))
    maybe_plot(res, "crypto trend", a.plot, r.mean(axis=1))

if __name__ == "__main__":
    main()
