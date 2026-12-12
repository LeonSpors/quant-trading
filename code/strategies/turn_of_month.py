"""
Turn-of-the-month effect (Ariel, 1987; Lakonishok & Smidt, 1988).
Hold the index only from the last trading day of a month through the 3rd trading day
of the next month. Sit in cash otherwise.

Guide: strategies/equities/turn-of-the-month.md
By @MAXdeg0 · https://x.com/MAXdeg0 · maths at https://hft.md
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd
from qtlib import base_args, load_prices, backtest, report, maybe_plot

def main():
    p = base_args(__doc__.splitlines()[1], ["SPY"], start="1995-01-01")
    p.add_argument("--days-after", type=int, default=3)
    a = p.parse_args()
    px = load_prices(a.tickers[:1], a.start, a.end, a.synthetic)
    idx = px.index
    ym = pd.Series(idx.year * 100 + idx.month, index=idx)
    day_no = ym.groupby(ym).cumcount() + 1                 # 1 = first trading day of month
    days_in = ym.map(ym.value_counts())
    # weight decided at close of day t is held from t+1 -> t+2. We want to OWN the
    # returns earned on the last day of the month and days 1..N of the next month.
    own_next = (day_no == days_in - 1) | (day_no == days_in) | (day_no < a.days_after)
    w = pd.DataFrame({a.tickers[0]: own_next.astype(float)}, index=idx)
    res = backtest(px, w, a.cost_bps)
    report(res, "turn of month", px.iloc[:, 0].pct_change())
    maybe_plot(res, "turn of month", a.plot, px.iloc[:, 0].pct_change())

if __name__ == "__main__":
    main()
