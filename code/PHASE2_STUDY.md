# Fifteen-minute strategy study and paper replay

**Decision: keep all candidates in simulation.** None achieved the 0.2% daily
compound goal with economic drawdown below 25%. A high number of days gaining
0.2% did not imply a positive compounded return.

Run from the repository root with Python 3.12, NumPy and pandas.

```sh
python code/phase2_study.py --monthly 1
python code/paper_replay.py
python -m unittest discover -s code -p test_phase2_study.py
```

Public Bybit linear [candles](https://bybit-exchange.github.io/docs/v5/market/kline)
and [funding](https://bybit-exchange.github.io/docs/v5/market/history-fund-rate)
use the cache in data/phase2study. Both commands accept --data and --out.
The default output directory is results/phase2study.

## Evidence

Start at 100 USDT on 2023-02-01 UTC after a month of warm-up. Finish at the
close of 2026-12-11. Control starts fresh on 2025-10-14. The dates were
already explored previously. These are historical diagnostics subject to
selection bias. Current BTC, ETH, SOL and XRP perpetual contracts against USDT
form a fixed survivor universe.

| Rule | Trading balance | After overhead | Control after overhead | Full entries/day |
|---|---:|---:|---:|---:|
| ETH trend | 94.77 | 48.42 | 195.95 | 0.05 |
| ETH trailing stop | 51.68 | 5.32 | 126.67 | 0.28 |
| ETH volatility sizing | 40.27 | -6.08 | 143.04 | 0.24 |
| Rotation | 193.49 | 147.13 | 102.72 | 0.48 |
| Pullback | 135.49 | 89.14 | 98.94 | 0.43 |
| Breakout | 162.96 | 116.60 | 128.78 | 0.31 |
| Pullback with four-hour limit | 7.28 | -39.08 | 23.83 | 1.61 |

Rotation compounded 0.0274% daily after overhead, gained at least 0.2% on 501
of 1,410 days and lost 48.51% peak to trough on daily economic marks. Doubling
execution costs cut the economic end value to 46.11. Its simple daily t statistic
was only 0.74 even before correcting for multiple trials or serial dependence.

## Seven active variants, one cash reference and one rolling selector

The first six rules use completed four-hour closes. A 30 versus 120 moving
average gap beyond +/-2% specifies long or short. Otherwise hold cash. ETH
trend holds 1x until regime exit. Trailing adds a stop at 1.5 times daily
volatility, clipped to 1.5% through 10%. Daily volatility uses seven days
of quarter-hour returns. A stop trails only after the observed bar and gaps
execute at open. Volatility sizing replaces 1x with 3% divided by daily
volatility capped at 3x on entry. ETH entries occur on four-hour boundaries.

The other rules use the same sizing and trailing logic for one contract at
a time. Rank eligible contracts by absolute seven-day momentum divided by
volatility with a 1% denominator floor. Momentum must agree with the trend.
Rotation picks daily. Pullback and breakout pick every 15 minutes while flat.
Pullback requires a move against trend greater than 1.5 standard deviations
from the 16-close mean. Breakout requires closing through the preceding day's
closing-price range. All positions exit on regime loss. A seventh exploratory
variant added after the initial comparison limits pullback holding to four hours.

The selector ranks the first six every 90 days using only the preceding 180
days. Reject ending values at or below 100 or drawdowns beyond 25%. Select the
highest eligible economic end value plus signed drawdown percentage points,
otherwise cash. Close at fold boundaries and carry trading capital forward.
Freeze selection for the last 424 days. The selector chose cash in five of ten
windows and ended at 64.63 before external costs and 24.20 after 1,230 days
including costs. Stress holds choices fixed.

Entries and signal exits use next opens. Static ETH, BTC, SOL and XRP quantity
steps are 0.01, 0.001, 0.1 and 0.1 with 5 USDT minimum. Each fill costs 5.5
basis points plus 2 for execution. Funding applies at opening notional before
orders. Abort if the modeled 0.5% maintenance check fails. No exchange mark
prices, order book, latency, tax or partial fills are simulated.

## Actual paper account

paper_replay.py separately calls the bot's own ETH signal and risk controls.
Hourly decisions use 500 completed hourly candles. Each quarter hour the prior
range checks stops and targets before the new quote. Ambiguous hits favor the
stop. The open proxies both bid and ask, with standard broker slippage and
fees. Live tick timing, spread and outages can change results.

With zero overhead the full replay halted on 2023-12-09 at 74.69. At 1 USD
monthly the drawdown guard halted earlier on 2023-10-18 with 83.46 trading
balance. Continued external charges through sample end left 37.11. The fresh
control ended at 79.77 and 66.85 respectively. There is no automatic reset
after an emergency stop.

## Output conventions

strategies.csv and paper_replay.csv reconcile gross equity on actual sizes with
costs, funding and net values. windows.csv lists training values and choices.
daily.csv and paper_daily.csv show sequential and account results respectively.
External charges accrue at 12 monthly budgets per 365 days even when flat,
assuming USD parity. Economic equity can turn negative and drawdown exceed 100%.
Geometric daily returns are blank when ending value is nonpositive. Target days
use daily economic gain divided by prior trading equity. All results are simulated.

## Rotation exposure sensitivity

After comparing the seven active rules, three additional sizing trials scale
the original rotation weight by 0.5, 2 and 3 before applying the same 3x cap.
They are recorded alongside the original in exposure.csv. With 1 USD monthly
overhead the full-period economic values were 125.65, 123.69 and 93.08 versus
147.13 originally. These exploratory trials do not participate in selection.
