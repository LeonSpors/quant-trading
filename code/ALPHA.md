# Prospective event study, protocol 1

Run the alpha service alongside the existing containers. The observer
has its own volume. It reads two HTTP snapshots and public market feeds.
It cannot submit orders, change rules or access either trading database.
The private gateway exposes /alpha.html and /alpha after authentication.
To update the observer independently use the deployment's Compose files
with `up -d --no-deps --build alpha gateway`.

## Fixed design

The clock begins with an empty ledger. Seven days are allocated to training,
with no new research events in the last 30 minutes. The following 23 days
are held back. The UI releases their aggregate results only after day 30
plus a 30-minute completion buffer. Later data is reported separately.
A restart recovers pending observations and the original start time.
Each restart reconstructs fitted filters from the same frozen training rows.
The embargo is enforced by the application, not encryption against an
administrator with disk access. Changing the protocol requires a new version.

There are six primary hypotheses. Events are separated by 15 minutes within
each symbol and hypothesis. Use the first eligible second. Require at least
55 recent samples, a spread of at most 20 bp and turnover of 500 USDT in the
last ten completed seconds. Price changes use ten seconds unless noted.

| Hypothesis | Frozen direction rule |
|---|---|
| Liquidation | Reverse forced selling or buying above the greater of 1,000 USDT and 2.5% of turnover |
| Stalled buying | Short if aggressive imbalance exceeds 65% with under 2.5 bp absolute movement |
| Rising open interest | Short if interest rises by 5 bp over roughly one minute as price falls by 5 bp |
| BTC lag | Follow a 7 bp BTC move when the other market has moved less than half as far |
| External confirmation | Follow a majority of at least two fresh external moves of 5 bp when the contract lags by at least half |
| Absorption | Reverse liquidations when opposite top-level pressure exceeds 25%, aggressive flow confirms forced activity and price moves under 5 bp |

BTC spot observations come from Binance and OKX in USDT and Coinbase and
Kraken in USD. Use local receipt order, compare relative moves, and exclude
stale prints. The exchange-to-receipt difference includes clock error.
Bybit perpetual quotes, turnover, liquidations, funding times and open
interest come from independent public subscriptions. The symbol set follows
the market service plus the original lab contracts. Four directional picks
from the market service are also studied separately. Their snapshot can be
up to ten seconds old. Two-sided and spread signals are not directional.

## Comparison

For each event the primary measurement is directional return at five minutes.
Measurements at 5, 30, 60 and 900 seconds, alternative exits and time groups
are descriptive. The control enters the same symbol in the same direction
with a deterministic uniform-like 60–300 second delay keyed to the event.
It tests timing against a nearby random entry, not against all possible
trading times. Incomplete pairs are excluded from paired estimates.
Overlapping exposures, shared assets and serial dependence limit inference.
Daily mean differences use a normal approximation after 20 observed prior
UTC dates with a Bonferroni correction across the six primary hypotheses.
No statistic authorizes promotion. Price paths are sampled once per second.

Gross return uses midpoint movement. Simulated entry waits at least one
second and requires a newer quote. Entry and exit cross the spread with
at least 100 USDT of displayed size per side. Fees are 5.5 bp per side
plus 2 bp slippage. Stress doubles fees and slippage. Missing data, thin
quotes or crossing a funding boundary can censor observations. Time exits
allow up to three seconds for a usable quote. Alternative exits compare
a 30 bp target and 20 bp stop or a 20 bp trailing stop against five minutes.
Signal returns are per notional. They cannot be compounded into account
returns. Only observed account marks include operating overhead. The 6.18%
target is measured against the actual net mark 30 days earlier without
extrapolation. Untouched accounts remain on their existing schedules.

Three local probability filters use the same event-time features and fixed
settings. Require at least 300 resolved five-minute examples and 30 examples
in each class, capped at the first 50,000 eligible training observations.
The target is positive five-minute return after direct costs. The threshold
is 55%. Rejected observations contribute zero. Brier scores include all
scored outcomes. Insufficient training data leaves filters inactive.
There is no automated tuning or feedback to either account service.

## Coverage

The fill audit begins with new positions only. It samples available
midpoints between fills, reports long and short excursions per leg, time
to peak, realized gross movement and the five-minute post-exit move.
Mixed-size fills and incomplete paths are flagged and omitted. Ring
overruns cannot be reconstructed. The view retains 2,000 completed legs.
External venue snapshots are kept for 30 days, account marks for 31 days,
training rows indefinitely and subsequent event rows for 60 days.
Keep the ledger private. The application stores no exchange credentials.
