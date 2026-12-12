"""
Dual momentum (Antonacci, 2014): relative + absolute momentum.
Monthly: pick whichever of US stocks / international stocks had the higher 12-month return.
If that winner's 12-month return is below T-bills, hold bonds instead.

Guide: strategies/multi-asset/dual-momentum.md
By @MAXdeg0 · https://x.com/MAXdeg0 · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd
from qtlib import base_args, load_prices, backtest, report, rebalance_monthly, maybe_plot

def main():
    p = base_args(__doc__.splitlines()[1], ["SPY", "EFA", "AGG", "BIL"], start="2008-01-01")
    a = p.parse_args()
    us, intl, bonds, bills = a.tickers[:4]
    px = load_prices(a.tickers, a.start, a.end, a.synthetic)
    mom = px / px.shift(252) - 1
    w = pd.DataFrame(0.0, index=px.index, columns=px.columns)
    pick = mom[us].ge(mom[intl]).map({True: us, False: intl})
    for t in px.index:
        if pd.isna(mom.at[t, us]) or pd.isna(mom.at[t, intl]):
            continue
        winner = pick.at[t]
        target = winner if mom.at[t, winner] > mom.at[t, bills] else bonds
        w.at[t, target] = 1.0
    w = rebalance_monthly(w)
    res = backtest(px, w, a.cost_bps)
    report(res, "dual momentum", px[us].pct_change())
    maybe_plot(res, "dual momentum", a.plot, px[us].pct_change())

if __name__ == "__main__":
    main()
