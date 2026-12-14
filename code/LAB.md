# Live paper comparison

Run from the root with Docker Compose.

```sh
docker compose -f compose.paper.yaml up -d --build --wait
docker compose -f compose.paper.yaml ps
docker compose -f compose.paper.yaml logs --tail 30 lab
```

[Compare ten accounts](http://127.0.0.1:8766/) or open the
[separate original account](http://127.0.0.1:8765/). Both services bind
only to host loopback. Keep the read-only dashboards private. There is no
authentication. The lab volume is independent of the original account.
The simulator uses no exchange credentials or paid inference.

Select a pair to inspect the two net curves, pending quantity and estimated
queue, positions, fees and stops. The table shows all ten net balances,
intraday performance and maximum economic drawdowns. Each experiment starts
at 100 USDT. Net includes a hypothetical external 1 USD monthly charge
per account prorated at 12/365 per day. USD and USDT are assumed at par.
Maker minus taker is a difference in USDT. The 0.2% daily curve is a target.
It is not a forecast. Intraday return resets at UTC midnight.

The browser polls /state every three seconds. The chart keeps minute marks
for 24 hours and hourly marks before that. [Download the full event
journal](http://127.0.0.1:8766/journal) as newline-delimited JSON.
The on-screen journal shows the last 200 events. Opening fills include the
signed quantity. Maker fills also include the public print, limit timestamps,
book update ID and estimated initial quantity ahead. Different accounts
can share one triggering trade. Count distinct trade IDs when evaluating
independent evidence. A separate 0.01 ETH probe alternates sides once a
minute, expires after 30 seconds and has no effect on any account.

## Paired decisions

Both accounts in a pair receive the same signal and risk rules. Timing,
filled quantity, fees, account equity and subsequent stops can differ.
The first decision uses the latest completed data after startup. Further
decisions follow the UTC boundaries below. Each account holds at most one
position. Positions normally trail until a signal change or exit. A daily exit gene can instead close and re-enter at a decision.

| Pair | Cadence | Selection |
|---|---|---|
| 1 | Daily | Evolved candidate, initially four-coin momentum until handover |
| 2 | Four hours | Control using liquidity and momentum |
| 3 | Four hours | Control using BTC trend alignment |
| 4 | Daily | Second evolved candidate, initially rolling momentum |
| 5 | 15 minutes | Order book and aggressive trade experiment, initially mean reversion |

Handover preserves balances, stops and journal history. A proposal suppresses
fresh entries while an existing position exits under its original rule.
Both accounts must be running, flat and free of pending orders to switch.
Only today's proposal may be installed. The previous day's drain flag can
block entries for the first 15 minutes while a new study is pending.

Pair 5 compares the top ten bid and ask quantities with buy and sell volume
from up to 60 completed seconds. It requires 30 prints in at least ten
seconds and a recent print. Aligned imbalances indicate pressure. Opposing
imbalances with less than 5 bp price movement are an absorption proxy.
After seven complete days below target on average, the threshold alternates
between 25% and 40%. This is forward-only. Candles cannot reproduce the book.

## Execution

The public linear [depth stream](https://bybit-exchange.github.io/docs/v5/websocket/public/orderbook)
supplies 50 levels per side using snapshots and deltas. Takers consume the
visible levels for a volume-weighted fill. Insufficient visible depth blocks
the fill. Maker entries join the current best same-side price behind displayed
quantity. Only subsequent opposite [aggressor trades](https://bybit-exchange.github.io/docs/v5/websocket/public/trade)
after a 150 ms delay advance the queue. Same-price prints reduce quantity
ahead before filling lots. A trade through the price clears the queue and
can fill up to the traded size. Cancellations do not advance priority.
Block trades, flagged retail price improvement trades and duplicate prints
are excluded. Queue position, latency, hidden depth and price impact remain
uncertain. Accounts are independent counterfactuals and never interact.

Maker orders expire after at most 15 minutes, at the next signal or funding
boundary, or on disconnection. New snapshots invalidate pending estimates.
Partial fills leave a position. The remainder is cancelled on exit.
Maker fees are 2 bp and taker fees 5.5 bp. All exits use taker pricing.
Funding uses published rates and observed midpoint notional at reconciliation.
After outages the current midpoint approximates past settlements. Disconnected
intervals cannot reproduce missed fills or stops. Stale data blocks decisions.

## Risk and operation

Entry sizing targets 0.75% equity risk for evolved rules and 1% otherwise, halved after 8% economic drawdown,
with an exposure ceiling of 3x. Trailing distance is bounded at 0.75% and 6%. Stops use executable quotes, evaluated
approximately four times per second while connected. Account rules pause
after 3% daily loss, 7% weekly loss or for 24 hours on a 15% drawdown
crossing. At 25% drawdown the account latches a halt. Gaps can exceed limits.
No mark-price liquidation engine, tax or real exchange orders are included.

For an emergency halt across the ten accounts, run the following command.
The next healthy update closes positions when depth permits. Halted accounts
stay halted across restarts.

```sh
docker compose -f compose.paper.yaml exec lab python -c "from pathlib import Path; Path('/data/ledger.halt').touch()"
```

To stop the process while preserving the database, use
`docker compose -f compose.paper.yaml stop lab`. Restart with
`docker compose -f compose.paper.yaml start lab`. A restart cancels pending
estimates and retains filled positions and decision timestamps. Continuous
monitoring requires the machine, Docker and network to stay available.

For tests use Python 3.12 with websockets 16.1.1 and run
`python -m unittest discover -s code -p test_lab.py`.

## Daily research

Open [research and daily reports](http://127.0.0.1:8766/research.html)
or read the JSON at /research. The lab records each UTC day in its own SQLite
volume and shows the latest 30 reports. Each report ranks all ten accounts
by change in net liquidation estimate, including open positions, fees,
funding and the assumed monthly overhead. The first partial day starts at
100. Without a prior close, later partial days use the first available mark.
The drawdown uses minute samples. A missing prior close, missing minutes
or stale marks disqualify the day. Maker minus taker includes missed fills.
Fee savings are reported separately.

Keep Docker running continuously. The worker recovers missed reports on
restart. From 00:05 UTC it runs one search per UTC date, retrying failures
every minute. It skips missed historical searches. Reports and successful
studies survive restarts. A stale study cannot trigger a switch.

Daily evolution starts with 24 combinations of four lookbacks and six
families. Trend, breakout, relative strength, reversal, prior funding
reversal and adaptive switching use completed data. Adaptive switching
uses BTC volatility over 4.5% for turbulent markets, otherwise an absolute
30 versus 120 bar moving average gap over 2% for trend, else range.
Up to two prior training leaders are retested. Two generations of up to
12 children each recombine the top eight rules and mutate one gene.
The UTC day seeds the search. Genes cover family, lookback, threshold,
regime filter, stop multiplier and exit. Training ranks candidates with
at least 15 entries first, then by net return minus maximum drawdown.

Each replay starts with 100 USDT. The 90-day training sample and following
45-day test use separate balances. The continuous 135-day run also carries
positions and risk state across the split. Daily signals use completed 4h
bars and trade at the following open. Replay uses taker fees of 5.5 bp
and 2 bp slippage per side, or 9.5 bp slippage under stress, historical
funding rates at approximate prices and current contract limits. Stops
check the adverse extreme before trailing at the close. Actual intrabar
paths, depth and queue position are unknown. Gross adds costs back to
the same fills. The eight present-day contracts introduce selection and
survivorship bias. Repeated overlapping windows and multiple comparisons
can inflate apparent performance.

Positive training and 15 entries are required. The selection score starts
with geometric daily training return minus drawdown divided by 90.
With three or more complete pair-days for the same family and regime
in the last 30 reports, their average net return gets 75% of the weight.
Selection favors a different family for the second pair. The holdout can
veto the designated candidate. It never picks the next best test return.

Initial paper probes require a profitable continuous run, eight test
entries and less than 15% drawdown in every window. Negative test or
stress results are flagged. After seven consecutive complete paper days
below the compounded target in aggregate, the weaker pair is considered
first. A replacement must also be profitable under stress, beat the current
rule in testing and reach 0.2% geometric daily net in the test. Only one
evolved replacement per day is allowed. No rule is authorized for real funds.

Optional Telegram summaries are disabled by default. To opt in, set
LAB_TELEGRAM=1, TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in the process
environment before starting the lab. Delivery is best effort once per
latest completed report. Keep credentials outside the repository.
