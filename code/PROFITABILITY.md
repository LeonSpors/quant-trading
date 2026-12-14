# Profitability protocol 1

Isolated prospective paper study. The SHA-256 lock covers this specification,
all profit modules, shared read-only book and public feed code. Start with a
fresh named volume. Each launch verifies the digest before data collection.
One checkpoint and one minute audit stream live in /data/profit.db. No order
routes, exchange credentials, shared data volumes or upstream experiment calls.

## Clock and comparisons

Three consecutive 30-day windows start on the first launch. Discovery,
blind confirmation and independent replication use fresh accounts, histories
and queues. The authenticated endpoint exposes discovery live. Later windows
return only previously released results until the entire window closes.
The seal is enforced by the application. Administrators with database access
must leave the study untouched. Closed windows are evaluated once, with no
promotion, refit, early stopping or automatic parameter change. Results
remain available after day 90. No further experiment starts automatically.

One common candidate per hour at minute 30 relative to launch. Exclude the
last hour for settlement. Use a fixed BTC, ETH, SOL, XRP, DOGE, ADA, LINK
and BNB USDT universe. Selection and survivor bias remain possible. Rank
absolute trailing 15-minute momentum using observed one-minute snapshots
with a maximum 20 bp spread and USD 100 two-sided depth. Ignore stale books. Synchronize the study clock using the shortest of three public exchange time requests. Pause sampling on loss of synchronization.
Enter on a subsequent book update after 250 ms, evaluated about once per
second. Limit passive entry to 15 seconds and sweep exits for the reference.
This replicates the passive entry convention with a common clock, without
copying phase seven fills. Expire unexecuted taker entries after 15 seconds. One simultaneous position per account. Cap the
budget at 50% of starting or available equity, whichever is smaller. Use
80% for paired baskets. Enforce lot steps and minimums. Skip entire baskets
if a leg fails or long and short notionals differ by more than 10% of the
larger side. No borrowing or leverage.

## Thirty arms, no parameter grid

1. Execution compares the reference, strict post-only on both sides with
   exit reposts every 45 seconds, maker both sides with a 45-second exit
   fallback, entry repriced every three seconds, 60-second patient entry
   and a minimum 2x move-to-cost ratio. A strictly passive exit can remain
   open. Measure unfilled size at 30 minutes, adverse moves ten seconds
   after entry, partial fills and taker fallbacks.
2. Selection uses the same reference. Compare all signals, top 50%, 25%,
   10% versus up to 1,440 prior minute scores (minimum ten) and 3x or 5x
   costs. Range proxy is one-minute volatility times square root of 30.
   Cost proxy uses spread, two taker fees and two bp slippage. Scale by
   ten-level depth and recent print volume versus queue. Penalize absolute
   liquidation imbalance and BTC correlation. Scores are prospective
   proxies, not calibrated expectations.
3. Independent entries test forced-flow exhaustion (USD 10k imbalance,
   three-minute move against liquidated side then reversal), fading
   funding rates of at least five bp, fading moves over 30 bp on a 0.3%
   OI drop, strongest versus weakest above 30 bp dispersion, breakout
   after five-minute volatility below 60% of the preceding nine minutes
   with a two-sigma and ten bp floor, and positive basis over 40 bp with
   equal spot long and perpetual short units. Hypotheses cover forced
   sellers, crowded positions, deleveraging, slow rebalancing, volatility
   expansion and convergence. Paired fills require observable depth on
   both sides. Atomic snapshots omit legging risk.
4. Exit arms share a taker entry. Fixed stop 50 bp and target 100 bp,
   volatility stop of one 15-minute sigma bounded to 20–150 bp and 2R
   target, 50 bp trailing, time only, momentum reversal with hard stop,
   and half at 50 bp with remaining fixed stop and target. All request
   exit after 30 minutes at the latest. MFE and MAE use sampled mids.
5. The neutral basket buys the two strongest and sells the two weakest
   with 40% long, 40% short and 20% reserve. Measure daily BTC beta and
   correlation instead of assuming neutrality.
6. Replay identical taker signals and fixed exits at USD 100, 250, 500,
   1,000 and 5,000. The primary size is USD 100.

## Accounting and evidence

Book sweeps include visible spread, depth and one additional bp. Passive
orders join behind visible size, ignore cancellations, and consume only
later opposite prints after 150 ms. Through prints clear the queue.
Linear fees are 2 bp maker and 5.5 bp taker. Spot costs ten bp per side
in quote equivalent. Funding is sampled at settlement from the last
observed rate. Each account incurs USD 12/year. Gross uses fill-time
mids. Execution shortfall can be negative for passive fills. Separate
realized cash change and mark-to-market NAV. Stress twins delay entry
and exit to at least 1.5 seconds, double fees and add four bp on sweeps.
The 6.18% target is a 30-day hurdle, never extrapolated.

Aggregate overlapping trades by day. Require 99% complete minute coverage,
no observation pause over one minute, at least 20 closed positions per
scenario and flat end books. Exhaustively sign-flip 15 paired two-day
blocks. Test absolute net profit and for execution, selection and exit
changes also paired improvement over the family control. Adjust the larger
one-sided p-value for 138 comparisons (48 prior candidates, 30 earlier
comparisons and 60 current ledgers). Require adjusted p below 0.05, positive
net in each half and positive stressed net. Report the target separately.
All three windows must pass for manual review. This is a conservative
screen under a block symmetry assumption. Dependence beyond two days and
earlier unrecorded research remain limitations.
