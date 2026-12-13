# Autonomous ETHUSDT paper account

This service only reads public exchange data. It simulates a single linear
perpetual account starting with 100 USDT. No keys, deposits or real orders.
Research only. The historical replay reached its emergency stop. See the
[strategy study](PHASE2_STUDY.md) before interpreting the dashboard.

## Run locally

Run from the repository root with Docker Compose. Only the simulator is included
in the image. Research scripts and caches stay on the host.

```sh
docker compose -f compose.paper.yaml up -d --build
docker compose -f compose.paper.yaml ps
docker compose -f compose.paper.yaml logs --tail 30
```

Open [the dashboard](http://127.0.0.1:8765/). The page polls every ten seconds.
It shows five-minute marks for the most recent week, daily marks before that,
and the latest 100 fills and alerts. Optional browser notifications work while
the tab is open after permission is granted. All events remain in SQLite.
The dashboard and /state are read-only and bound to host loopback.
Keep that binding private. There is no authentication.

The Docker volume retains the ledger across restarts. Sleep or shutdown interrupts
observation. The service resumes when Docker runs. To pause the process without
resetting the account and restart later, use these commands separately.

```sh
docker compose -f compose.paper.yaml stop
docker compose -f compose.paper.yaml start
```

For a **latched emergency stop** run the following command. At the next successful
quote the worker closes any simulated position and blocks further entries.
The halt survives restarts. Use a separate database for a new experiment.

```sh
docker compose -f compose.paper.yaml exec simulator python paper.py --db /data/account.db --halt
```

Alternatively use Python 3.12 from the repository root with a different
database and port. Use one worker per account. The operating budget is fixed
at account creation. The default 1 USD/month is a hypothetical external charge.
No paid service is contacted. Specify zero to model zero incremental cost.

```sh
python -m pip install websockets==16.1.1
python code/paper.py --db data/other.db --port 8766 --monthly 0
```

## Decision and risk rules

- A public [WebSocket](https://bybit-exchange.github.io/docs/v5/websocket/public/kline)
  wakes the worker on an hourly close. A roughly 60-second watchdog also triggers
  reconciliation during disconnects. REST confirms closed candles, the top of
  book and eight-hour [funding](https://bybit-exchange.github.io/docs/v5/market/history-fund-rate).
  Missing or stale data suspends updates until recovery. The health check flags
  missing updates after 180 seconds. Docker restarts an exited process.
- The worker considers entry once per UTC hour within five minutes of the close.
  It never invents missed entries. Every update commits positions, fees, funding,
  decision timestamp and events in one transaction. Reconnection replays complete
  missed candles for protective exits and funding. The opening candle after a
  partial-hour entry uses sampled quotes only. Prices between samples can be missed.
- A gap above 2% in magnitude between the 30 and 120 four-hour means selects
  trend following. Enter on a 24-hour breakout in that direction. Otherwise
  fade moves beyond two standard deviations from the 24-hour mean. Stand aside
  if hourly mean true range is under 0.1% or above 2.5% of price, or entry
  spread exceeds 0.1%. Close on incompatible regimes or opposing signals.
- Entry risk aims at 1% with a 3x exposure cap. Stop distance is twice the
  24-hour mean true range with a 0.5% price floor. Trail in trends and take
  profit at twice the initial distance. The stop takes precedence if both
  thresholds occur in the same recovered candle. Sizes round down to 0.01 ETH
  and require 5 USDT. Fills use bid or ask with 2 basis points slippage and
  5.5 basis points fees. Recovered stops approximate prices from candles.
  No depth, mark-price liquidation, taxes or margin tiers are modeled.
- UTC daily and Monday-based weekly losses of 3% and 7% trigger a pause for
  the remaining period. A 15% economic drawdown pauses for 24 hours once per
  crossing. At 25% the account halts permanently. Thresholds use observed
  values and can be exceeded. Net includes the assumed external budget even
  when trading is halted. The 0.2% daily curve is a comparison target.
- For tests install NumPy and pandas in addition to the runtime dependency.
  Run `python -m unittest discover -s code` and follow the study guide to
  reproduce the independent 15-minute trials and hourly account replay.
