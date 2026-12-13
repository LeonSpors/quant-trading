# ETHUSDT perpetual research

Run from the repository root with Python 3.12. The reference run used NumPy
2.5.5 and pandas 3.1.2. No credentials or order endpoints are used.

```sh
python -m pip install numpy==2.5.5 pandas==3.1.2
python -m unittest discover -s code -p test_futures.py
python code/futures_research.py --monthly 1
```

The first run downloads public Bybit linear [candles](https://bybit-exchange.github.io/docs/v5/market/kline)
and [funding history](https://bybit-exchange.github.io/docs/v5/market/history-fund-rate)
to data/ethusdt. Repeat offline using the same cache. Use --data and --out to
isolate other runs. Replace the monthly budget with actual incremental operating
costs including any subscription share and hosting. USD and USDT are taken at par.

## Findings

Reject all 11 candidates for deployment against a 0.2% compounded daily target
and 25% maximum drawdown. The 1x reference was profitable but lost 58.06% from
its peak on hourly marks and failed the doubled execution cost test after overhead.
The 7x reference liquidated. All eight risk-sized rules lost money before overhead.
This is a fixed single-contract study. Earlier exploration already examined these
dates and 16 market, rule and leverage combinations. The control period is a
historical diagnostic. Independent validation requires future observations.

| Run from 100 | Before fees and funding | After trading | After overhead | Trading drawdown |
|---|---:|---:|---:|---:|
| Reference 1x, full | 218.32 | 192.85 | 146.49 | 58.06% |
| Reference 1x, control | 213.47 | 204.70 | 190.76 | 26.46% |
| Breakout 3x cap, full | 98.60 | 66.91 | 20.55 | 42.88% |
| Sequential selection | 94.20 | 66.97 | 32.62 | 41.76% |
| Sequential, doubled execution costs | 98.41 | 55.51 | 21.15 | 50.01% |

## Design

January 2023 warms up hourly data. Full comparisons cover 2023-02-01 through
2026-12-11 UTC. Control starts 2025-10-14 with fresh capital. Signals use
completed candles and trade at the next open. Four-hour closes are timestamped
at the right boundary. All positions are closed at each evaluation boundary.

- A 30 versus 120 four-hour moving average gap above 2% or below -2% defines
  direction. The adaptive rule follows aligned prices versus the slow average.
  In neutral conditions it buys below -1.5 standard deviations and exits at the mean.
  The three unrestricted sizing references use this rule at 1x, 3x and 7x.
- The eight risk-sized candidates use adaptive, hourly pullback, breakout or
  range entries at caps of 1x and 3x. Pullback and range use opposite sides of
  a one-standard-deviation excursion over 24 bars with a 0.2 neutral band.
  Pullbacks require alignment with the trend, range trades require a flat regime.
  Breakouts follow the latest close outside the prior 24 hourly highs or lows
  when aligned. Persistent signals may re-enter on the next eligible bar.
- Risk sizing targets 1% including estimated costs. Stops are two mean true
  ranges over 24 hours from entry and targets twice that distance. A gap
  executes at the open. The stop takes priority on ambiguous bars. Stops are
  checked hourly even for four-hour decisions. Signal exits may occur earlier.
- Each fill costs 5.5 basis points plus 2 for spread and slippage. Stress doubles
  both. Minimum 5 USDT and 0.01 ETH increments are static assumptions. Funding
  uses the actual eight-hour rate on opening notional before trading. Liquidation
  assumes 0.5% maintenance and loss of all equity. Hourly traded prices approximate
  mark prices. No depth, latency, changing tiers, tax or partial fills are modeled.
- Each selection trains on the preceding 365 days from 100. Rank by ending
  economic value plus signed drawdown percentage points. Always choose the
  highest score among the eight, even if all lose. No cash option. Carry the
  trading balance through seven 90-day or shorter tests starting 2024-02-01.
  Freeze the last selection for 424 days from the control boundary. Stress
  replays the same choices with new sizes. The drawdown limit is an evaluation
  criterion, not a forced shutdown.

## Output files in results/futures

- comparison.csv reports gross on actual sizes, execution charges including
  liquidation residual, signed funding paid, trading balance and economic value.
  External costs accrue linearly at 12 monthly budgets per 365 days, outside
  the trading account. Economic value can be negative and economic drawdown
  can exceed 100%. Daily targets use previous trading equity as denominator.
  The simple daily t statistic ignores serial dependence and multiple testing.
- walk.csv lists train scores and subsequent results per fold. Overhead is local
  to each fold. daily.csv shows cumulative costs in net. orders.csv records
  signed quantities and reference prices for the sequential run.
- costs.csv holds decisions fixed and compares alternative operating budgets.
  Each usage scenario assumes 0.036 USD per review, accrued uniformly.
- bootstrap.csv uses 10,000 circular seven-day block samples of daily trading
  returns for 365 days with seed 42. External costs accrue separately. Percentiles
  are ending values. Loss, 25% daily-mark drawdown and goal frequencies describe
  these resamples only. The method retains short dependence but cannot recreate
  unseen regimes, rerun position rounding or establish future probabilities.
