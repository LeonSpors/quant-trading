# Mission Control

Phase nine is a read-only paper observer. Run the paper stack with
`docker compose -f compose.paper.yaml up -d --build` for a new installation.
For an existing private stack use `docker compose up -d --build --no-deps mission gateway`.
The private override removes the host port. Use the existing login and
`/mission.html`. The JSON route is `/mission`. No keys or order endpoints.

## Frozen protocol

* Each alternative starts with USD 100. The target is a 6.18% net
  return over 30 consecutive completed UTC days. No extrapolation.
  All seven portfolios and six leverage comparisons are reported. The
  1x comparison duplicates equal weighting as a consistency control.
* Poll phase six and seven about every three seconds. Ten paired accounts
  and six individual strategies provide positions. Their active universe
  can change and carries selection bias. Only timing, coverage and phase
  metadata from phase eight are retained. The observer never mounts a
  previous volume or changes a signal.
* Rebalance on position, regime or hour changes at the next fresh book.
  Net by contract within each account. Reserve 3% for friction, round down
  to lot steps and skip undersized allocations, including incomplete pairs.
  An additional minimum check applies to increases after netting. Skips
  count allocations on rebalance, including repeated signals.
* Equal weights, equal risk contributions, inverse volatility, inverse
  absolute correlation sums, half exposure during impulses, 50% reserve
  using even-indexed sleeves, and quarter Kelly capped at 20% per sleeve.
  Statistical weights use 48 to 168 past hourly returns. Idle sleeves
  retain cash. Compare equal weights at 1, 1.5, 2, 3, 5 and 7 times.
* Gross change uses marks. Charge 5.5 bp taker, quoted spread relative
  to mark, an extra 1 bp, sampled funding at the last known rate and
  USD 12/year per standalone account by default. Set MISSION_MONTHLY_USD
  to the attributable cost for 30 days before starting a fresh study.
  There is no billing integration. A changed assumption requires a new
  volume to avoid mixing experiments. Liquidation uses sampled cross
  equity, first-tier maintenance and closing fees. Intraperiod extremes
  and missed funding during outages can be lost.
* Compare observed fills with public depth (eight levels, sampled at
  40 ms or slower) and aggressor prints. Reference, feed delay,
  250/500 ms additional delay, and one-second stress. Queue multipliers
  1.1/1.25/1.5/2. Stress drops timestamps divisible by five, keeps 25%
  of prints and 10% of taker depth. Extra taker slippage 2 bp at 500 ms,
  10 bp under stress. Replay ends at the original maker fill. This
  conditional sample misses unfilled orders and events outside upstream
  buffers. Feed delay approximates latency. Replay costs are separate
  from portfolio accounting.
* Collect context every 15 minutes. Display retrieval age and failures.
  Stablecoin supply change is a proxy. Exchange flows are unavailable.
  Six fixed Coinbase BTC spot months compare holding and 18/20/22-day
  simple trend filters at next open, 15 bp each side including exit and
  operating overhead. Report gross and net, full month and trailing 30%.
  The surviving benchmark cannot reconstruct historic derivative fills.
* SQLite retains 90 days of minute samples, a checkpoint and up to 365
  daily returns. Gaps longer than one minute interrupt the current series.
  Bootstrap only contiguous five-day blocks after 90 valid days, at
  least 18 candidate blocks and 30 active days. Sample six blocks per
  path with replacement and common seed 901. Half loss checks every day.
  Ten losses repeat the mean losing day. Dependence and selection remain
  possible even with 100,000 paths.
* Exploratory safeguards cover 13 books and 17 upstream comparisons.
  Deflated Sharpe uses a conservative dispersion floor. CSCV uses all
  four-of-eight splits on the books. Four expanding checks purge five days.
  Require three positive train/test pairs, positive final fifth,
  positive mean rolling sums at 18/20/22 days, a 4,096-draw block sign
  test with Bonferroni p below 0.05, DSR above 0.95 and PBO below 0.2.
  Robust status needs 180 days. These checks do not correct the entire
  upstream search or repeated daily looks. No automatic promotion.
