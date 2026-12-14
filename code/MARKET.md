# Forward market research

The market service runs independently of the ten-account lab. Open the
[local radar](http://127.0.0.1:8767/market.html) or use /market.html on
the private gateway. Always combine both Compose files on the server.
The private override removes host port bindings from the research service.
No exchange credentials or real funds are used.

## Data

Every six hours the service refreshes a set of 30 USDT perpetuals from
the public contract list (first 1,000 instruments) and ticker snapshot.
BTC, ETH and held symbols stay in the set. Other contracts must meet
turnover, minimum order and spread filters. Ranking uses turnover, visible
liquidity, spread, minimum size, absolute daily change, past execution
rate and realized results. Selection from current listings has survivorship
bias. Prices, depth and fills are specific to this venue.

The public linear socket supplies 50 levels, public prints, liquidations
and ticker updates for open interest and funding. Off-book and duplicate
prints are excluded. Liquidations use bankruptcy price times reported size
and the sign of the liquidated position. Book pressure uses ten levels.
Thirty-second trade flow uses completed seconds. Five-second midpoint
samples give up to five minutes of returns for correlation. Missing or
stale books suppress entries. A reconnect drops pending orders and warms
the features again. Gaps can hide fills or stops.

SQLite stores compressed event batches with restart checkpoints, minute
observations for 30 days and a persistent paper ledger. The rolling 4 GiB
limit applies to compressed event payloads, excluding SQLite overhead,
minute observations and the ledger. Duration varies with market activity.
Below 8 GiB free space raw recording pauses. The running service continues
to update the ledger. The earliest replay timestamp is approximate.

Check the latest recorded segment against the ledger with the following
command, using the same build that recorded it.

```sh
docker compose exec -T market python market.py --replay
```

Pass --checkpoint ID to replay a specific segment from an anchor row in
the chunks table. Replay ends at the next checkpoint. It reconstructs
forward decisions and is not an independent profit estimate.

## Six accounts and one portfolio

Each account starts at 100 USDT. The rules evaluate in parallel on a
shared feed and trade no earlier than the next one-second pulse.

| Experiment | Entry hypothesis |
|---|---|
| Microstructure | Aligned order book and aggressive turnover imbalances |
| Liquidity sweep | Break of a recent extreme followed by re-entry with reversing flow |
| Liquidation reversal | Price recovery after a large imbalance of liquidated positions |
| BTC lead-lag | Correlated altcoin lagging a 30-second BTC impulse |
| Pair trading | Opposing near-equal notionals on an extreme log price ratio to ETH, subject to correlation |
| Market making | Passive quotes on both sides in quiet conditions, cancelling the other side on the first fill |

The seventh account uses a separate balance. It chooses the strongest
eligible live signal by regime and scales its budget by the normalized
positive score. Unused capital stays in cash. Eligibility requires 20
closed trades over three or more UTC dates in the last 30 calendar days.
The score subtracts two standard errors and allocated overhead from mean
trade P&L after fees and funding. Evidence excludes the portfolio's own
trades. Overlapping signals, shared prices and multiple comparisons limit
the interpretation of confidence intervals.

## Execution and risk

Passive entries expire after 15 seconds. Profit orders use volatility-based
offsets and refresh after 45 seconds. Estimates consume the visible queue
with subsequent opposite prints after 150 ms. Unknown depth requires a
trade through the limit. The first partial fill cancels the remainder.
A partially filled exit uses a depth sweep for the residual. Pair trades
simulate simultaneous depth sweeps for both legs and skip incomplete
depth. Real execution can produce leg risk. Depth is shared across
independent simulations and is not consumed globally.

Maker and taker costs are 2 and 5.5 basis points per side. Taker slippage
is embedded in the fill price. The ledger deducts 12 USDT per 365 days
per account as assumed overhead. Open positions use midpoint marks.
The strategy avoids funding boundaries. Across outages it estimates missed
funding using the latest ticker rate and midpoint. Taxes are excluded.

The entry budget is capped at 90% of net equity with a 0.4% risk budget
before costs. Stops use midpoint changes and simulated taker exits. Positions
time out after 15 minutes. A 3% daily loss pauses entries for the UTC day.
A 12% drawdown latches a halt. To halt all seven accounts, create
/data/market.halt in the market container. The next pulse blocks entries
and attempts exits when fresh depth is available. The ten-account lab has
its own independent halt. No return or fill rate is guaranteed.
