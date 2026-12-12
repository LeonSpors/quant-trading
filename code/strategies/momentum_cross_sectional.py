"""
Cross-sectional momentum (Jegadeesh & Titman, 1993).
Each month: rank assets by their 12-month return, skipping the latest month.
Go long the top 20%, short the bottom 20%. Hold one month.

Read the plain-English guide: strategies/equities/cross-sectional-momentum.md
Run:  python code/strategies/momentum_cross_sectional.py            (Yahoo data)
      python code/strategies/momentum_cross_sectional.py --synthetic (offline)
By @MAXdeg0 · https://x.com/MAXdeg0 · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from qtlib import base_args, load_prices, backtest, report, rebalance_monthly, rank_long_short, maybe_plot

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "IYR", "SMH", "XBI", "ITB", "KRE", "XME"]

def main():
    p = base_args(__doc__.splitlines()[1], SECTORS)
    p.add_argument("--lookback", type=int, default=252)
    p.add_argument("--skip", type=int, default=21)
    p.add_argument("--top", type=float, default=0.2)
    a = p.parse_args()
    px = load_prices(a.tickers, a.start, a.end, a.synthetic)
    score = px.shift(a.skip) / px.shift(a.lookback) - 1          # 12-1 momentum
    w = rebalance_monthly(rank_long_short(score, a.top))
    res = backtest(px, w, a.cost_bps)
    bench = px.pct_change().mean(axis=1)                         # equal-weight universe
    report(res, "XS momentum 12-1", bench)
    maybe_plot(res, "XS momentum", a.plot, bench)

if __name__ == "__main__":
    main()
