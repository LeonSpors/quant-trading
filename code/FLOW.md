# ETHUSDT confirmation study

Run from the repository root with NumPy and pandas.

```sh
python code/flow_study.py --monthly 1
python -m unittest discover -s code -p test_flow_study.py
```

This separate attribution test uses only ETHUSDT, a surviving perpetual
contract. It reproduces the earlier ETH trend benchmark at 1x, then tests
three entry confirmations. It does not simulate maker queue dynamics.
The trade venue for each run is Bybit. See the [open interest API](https://bybit-exchange.github.io/docs/v5/market/open-interest)
and [Binance public data](https://github.com/binance/binance-public-data#usd-m-futures).
The latter supplies cross-venue USD-M futures taker volume. Binance prints may
differ from Bybit. Order-book depth and cancellations are outside the study.
Public monthly and daily archives reconstruct the live signal retrospectively.
A production implementation would need a timely feed and historical revisions
could introduce discrepancies.

## Rules and accounting

The idea is to wait for aggressive demand in the direction of a trend or
evidence of increased market participation before entering. Every four hours,
the baseline follows the sign of a 30 versus 120 close moving-average gap
beyond 2% in magnitude. Otherwise it holds cash. Trades execute at the next
open. All four variants exit on trend loss or reversal. Confirmation gates
only new entries, including reversals. Recheck every four hours when flat.

- flow requires the trend to agree with the 24-hour sum of twice taker
  buy volume less total volume in ETH. The last included candle starts
  eight hours before execution, leaving four hours after it closes.
- rising requires positive 24-hour growth in Bybit open interest as of
  eight hours before execution.
- both requires the two conditions together.

Use current static quantity and minimum filters, historic funding on prior
positions at opening notional and 7.5 basis points per side for fees and
execution friction. The stress case doubles that charge. Exit the last
position at the closing price with costs. No order latency, partial fills,
tax or historical rule changes are modeled. Costs outside the trading
balance accrue at 12 monthly budgets per 365 days. Dollars and USDT are
assumed equivalent. Target days use economic gain over prior trading equity.
Drawdown uses economic daily closes. The daily t statistic is unadjusted for
serial correlation or multiple trials.

## Historical evidence

Start with 100 on 2023-02-01 UTC after January warm-up. End at the close of
2026-12-11. The previously examined control starts fresh on 2025-10-14.
The default output results/flow/flow.csv includes both samples and stresses.

| Entry gate | Full before external costs | Full after costs | Control after costs |
|---|---:|---:|---:|
| Trend only | 94.77 | 48.42 | 195.95 |
| Flow | 95.22 | 48.86 | 187.17 |
| Rising open interest | 93.47 | 47.11 | 178.71 |
| Both | 121.08 | 74.73 | 177.87 |

Both together improved the full sample but trailed the benchmark in the
control. At 1 USD monthly the combined variant hit the target on 391 of
1,410 days, compounded at -0.0207% per day and lost 84.11% from peak to
trough. No candidate reached 0.2% daily compounded in either sample.
