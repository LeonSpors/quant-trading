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

Each pair receives the same completed-bar selection and risk rules. Timing,
filled quantity, fees, account equity and subsequent stops can differ.
The first decision uses the latest completed data after startup. Further
decisions follow the UTC boundaries below. Each account holds at most one
position. If a valid position is already held, it is retained without resizing.

| Pair | Cadence | Selection |
|---|---|---|
| 1 | Daily | BTC, ETH, SOL or XRP with the strongest aligned seven-day momentum divided by volatility |
| 2 | Four hours | Rank eight contracts by seven-day turnover divided by volatility, then apply momentum to the top four |
| 3 | Four hours | Momentum among the eight only in the direction of the BTC trend |
| 4 | Daily | Choose a two- or seven-day momentum horizon on recent data, otherwise hold cash |
| 5 | 15 minutes | In a neutral trend, fade the largest absolute deviation above two standard deviations from the last 24 quarter-hour closes |

The additional USDT perpetuals are DOGE, ADA, LINK and BNB. Direction uses
the 30 versus 120 four-hour moving average gap outside +/-2%. Daily risk
uses 42 four-hour returns scaled by sqrt(6), floored at 1%. Pair 4 ranks
absolute momentum scaled by relative price dispersion. Its rolling score
uses 89 completed one-day returns from a 90-day window, one four-hour delay,
and 15 basis points friction per day. The score is a selection heuristic
without funding, intraday stops or actual fills. The account itself uses
the same execution and funding rules as the other pairs. A score at or below
one keeps the pair flat. These forward experiments differ from the earlier
historical simulations.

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

Entry sizing targets 1% equity risk, halved after 8% economic drawdown,
with an exposure ceiling of 3x. Trailing distance is 60% of estimated daily
volatility, bounded at 0.75% and 6%. Stops use executable quotes, evaluated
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
