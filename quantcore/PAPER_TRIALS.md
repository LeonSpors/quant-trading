# Independent paper trials

These eleven exploratory accounts reuse comparison rules. They cannot enroll in official validation, change the primary studies, authorize orders or write to P54. No broker credentials or additional polling of wallets are required.

| Key | Rule | Initial USDC |
| --- | --- | ---: |
| Bybit/500/flat | BTC and ETH 30/90/180 vote, long or cash | 500 |
| Bybit/500/near | Same vote, both directions, 90% of normal target size | 500 |
| Bybit/500/flat-12h | Long or cash on 30/90/180 completed half days | 500 |
| Bybit/500/near-12h | Both directions on half days, 90% target | 500 |
| Hyperliquid/180/consensus-240 | Independent wallet consensus, four hours | 180 |
| Hyperliquid/500/consensus-240 | Independent wallet consensus, four hours | 500 |
| Bybit/500/M1O-12h | Trend strength and rising seven-day open interest | 500 |
| Bybit/500/M1C-12h | Matched M1 control without the open interest filter | 500 |
| Bybit/500/M7M-12h | Strength, low volatility, breadth, rising open interest and positive prior BTC month | 500 |
| Bybit/500/M7C-12h | Matched M7 control without open interest or month filter | 500 |
| Bybit/500/R3-12h | Positive prior BTC week and month, no OI filter | 500 |

## Start and recovery

Obtain explicit deployment approval first. Follow the project release checks. Render only the new worker with
`python -B -m quantcore.paper_trials --manifest REVISION PINNED_IMAGE`.
Provision its dedicated directory /srv/quant/live/paper-trials for UID 10001. Existing input mounts are read-only. Check all existing worker identities and restart counts before and after rollout. Roll back by stopping only paper-trials and preserving its directory. Never reset a ledger to clear a version mismatch.

Registration starts the experiment at the next UTC day boundary. Released pre-enrollment book midpoints may supply indicator closes only. No historical fills or balances are imported. The atomic trials.json checkpoint stores all eleven ledgers, pending actions, funding obligations, daily results and the next unread millisecond. Restart with the same version. Treat interrupted windows as diagnostic only.

The 12-hour trials decide at the first valid book after midnight and noon UTC. Each input must come from the final 30 seconds before a boundary. A gap blocks that instrument's new signal until 181 continuous closes exist. Existing risk exits remain active. At enrollment the history reader checks retained books from released dates only. Retention can shorten the available history. Noon resets decision flags while preserving the day's ledger and controls. The original six rules are unchanged. M7M and R3 use completed UTC periods. R3 compares the last two Sunday closes and last two month closes.

## Interpretation

Trend needs 181 consecutive released closes per instrument. With the 2026-12-19 lower bound the earliest possible daily decision is 2027-06-18 UTC. Inspect interval_hours, closes_available and ready. Never bridge the sealed interval. Wallet history uses the last available screen frozen at the UTC boundary. Require at least ten outcomes across three prior days and a mean net edge after removing the two best outcomes above estimated round-trip fees and spread. Inspect prior_edge, screen_stamp and rejected. The timed exit requires a later executable observation. Protective stops remain active throughout.

Use days for completed UTC results and current for operational checks only. Show warm-up, inactive and incomplete days separately. Report coverage, continuity, gaps, funding_due, halts, positions, equity, drawdown, fills, closures, fees, funding and spread. Compare net results with and without the two best closed wins. Spread is already reflected in execution prices. Exclude server costs. These are sampled-book paper simulations. Do not equate delayed catch-up with uninterrupted execution or count them toward official forward days.

## Matched OI experiments

The private worker samples public Bybit data after midnight UTC in a separate thread. It requires public Bybit HTTPS access. No key, broker or order interface is used. Store the first complete daily packet with its actual local receipt time. The five matched accounts wait for the same packet. No new signal precedes receipt. Failure or delay must leave protective exits operational. Report unavailable inputs and partial days separately. For recovery preserve the conditions files alongside trials.json.

M1 requires a 14-day rolling average of directional strength of at least 25 using simple means. M7 also requires a simple 14-day ATR at most 4% of the prior BTC close and at least three of BTC, ETH, BNB, SOL and XRP above their 50-day averages. OI compares each contract's UTC snapshots at D-2 and D-9. Month direction compares the last two completed UTC month closes using archived midpoints. Keep the 12-hour trend decision, risk rules and quantity rounding unchanged.

The five new arms are exploratory. Evaluate after at least 90 full observed days and report closures per instrument, matched control differences, fees, funding, spread, drawdown, stop events and dependence on the two best wins. Do not promote automatically.
