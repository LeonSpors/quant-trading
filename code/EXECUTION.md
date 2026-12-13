# Passive entries and contract selection

Research only. No account access. The earlier strategy remains unchanged.
No full-period run meets 0.2% compounded per calendar day after costs.
The 4-contract taker run reproduces the prior daily rotation to cents.
The maker advantage reverses over the recent control period.

## Reproduce

Run from the repository root with Python 3.12. Dependencies in the reference
run were NumPy 2.5.5 and pandas 3.1.2.

```sh
python -m pip install numpy==2.5.5 pandas==3.1.2
python -m unittest discover -s code
python code/execution_study.py --monthly 1 --out results/execution
python code/flow_study.py --monthly 1 --out results/execution
```

The first run downloads public candles, contract filters and funding from Bybit.
It reuses 15-minute pages in data/phase2study and writes four-hour inputs in
data/expanded. Retain the cache for exact reproduction. The [flow comparison](FLOW.md)
uses an additional data source. No private routes or external inference calls.

## Results in USDT

Start with 100 on 2023-02-01 after a January warm-up. End 2026-12-11 UTC.
Control runs start again with 100 on 2025-10-14. These previously examined
dates offer no independent forward validation. Overhead is an assumed external
USD 1 per month, prorated at 12/365 per day, with USD and USDT at par.

| Entry and rule | Trading end | Net end | Net control | Full net drawdown |
|---|---:|---:|---:|---:|
| Taker 4 | 193.49 | 147.13 | 102.72 | 48.51% |
| Maker 4 | 283.21 | 236.86 | 89.86 | 46.05% |
| Stricter maker 4 | 320.01 | 273.65 | 91.23 | 49.42% |
| Taker 16 | 44.82 | -1.54 | 148.79 | 115.29% |
| Maker 16 | 33.99 | -12.36 | 95.11 | 117.78% |

Negative values and drawdowns above 100% include bills paid outside the
trading account. Daily economic losses can occur even while flat. Trading
results are before tax. Only direct trading fees, assumed friction, historical
funding and the stated monthly budget are included.

## Execution

- Validate continuous [15-minute and four-hour candles](https://bybit-exchange.github.io/docs/v5/market/kline)
  and all [eight-hour funding](https://bybit-exchange.github.io/docs/v5/market/history-fund-rate)
  events. Apply funding at the open to the prior position before any trade.
  Use current size, tick and notional limits throughout. Approximate maintenance
  at 0.5% and abort on a breach. Mark prices and margin tiers are unavailable.
- Use [base perpetual fees](https://www.bybit.com/en/help-center/article/Trading-Fee-Structure)
  of 5.5 bp taker plus 2 bp friction or 2 bp maker. All exits use taker pricing.
  Stress doubles both charges. Frictionless rows retain funding and overhead.
- Submit one passive entry two basis points away from the first print at
  00 UTC, rounded away to a tick. Cancel unfilled quantity after 15 minutes.
  In the maker scenario require at least one tick of penetration. Half fills
  below the greater of two ticks and 5 bp, full beyond that. The queue stress
  requires at least one tick and 5 bp, full at two ticks and 10 bp. Both cap
  size by 0.1% of observed bar volume rounded down to the lot increment.
  An unfilled lot counts as a miss. Reject undersized initial orders separately.
  No retry that day. A stop may trigger on the entry bar, while a passive
  entry cannot trail until a later bar. There is no historical order book.
  These are hypothetical queue and partial-fill scenarios. Better results
  with stricter thresholds may simply reflect which trades were skipped.
- A trailing stop uses a fixed entry distance of 1.5 times daily volatility,
  bounded at 1.5% and 10%. Move it after the observed bar. Gaps exit at
  the open. Close remaining holdings at sample end.

## Rules and checks

Rank the same four contracts (BTC, ETH, SOL, XRP) or also BNB, DOGE, ADA,
LINK, LTC, AVAX, BCH, DOT, UNI, AAVE, NEAR and ATOM. The fixed list contains
survivors selected retrospectively. Each day select the highest absolute
seven-day return divided by volatility, conditional on agreement with a
30 versus 120 four-hour moving average gap beyond 2%. Check trend exits every
four hours. Signals use completed bars. Estimate daily volatility with seven
days of 15-minute returns scaled by sqrt(96), floored at 1% for ranking and
sizing. Target 3% divided by that estimate for up to 3x initial exposure.

The local ridge filter can veto the 16-contract pick. Train on up to 365
prior days with one day embargo and at least 90 eligible samples. Otherwise
pass the original pick. Fixed features are directional daily and weekly returns,
volatility, directional market median weekly return and trailing funding.
Require the forecast signed one-day return after funding to exceed 15 bp.
The training label approximates a one-day holding and excludes execution costs.

Combined uses three separate equal initial balances, no transfers and one
shared overhead charge. Run rotation, contrarian trading in neutral trends
when absolute weekly momentum exceeds twice daily volatility, and a position
opposite the strongest trailing 24-hour funding rate above 5 bp in magnitude.
The last two rank daily and use the same sizing and stops. Independent ledgers
charge both sides even when signals offset. Small lots often block entries.

There are four selection rules across three execution scenarios, each with
two fee levels and two samples, plus four zero-friction diagnostics. The
separate ETH study adds four confirmation rules under two cost assumptions
and two samples. The t statistic is unadjusted for serial dependence and
multiple comparisons. Neither the 1.25 maker statistic for four nor the
1.44 stricter statistic indicates robust evidence.

execution.csv reports gross on actual sizes and trading and net balances.
daily_net.csv records daily economic marks with normal charges. Target days
use economic gain over prior trading equity. Daily compound growth is undefined
for nonpositive final net values. year_windows.csv uses overlapping 365-day
windows on the same trading path with the year's external costs charged against
the starting trading balance. Windows with nonpositive economic proceeds are
floored at -100% for rate summaries. Only the stricter four-contract scenario
reached the target in five windows. All ended in May 2024. The overlap prevents
interpreting the counts as independent success probabilities.
