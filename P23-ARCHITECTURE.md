# P23 · Paper trading and research architecture

The gateway authenticates browser requests and serves the dashboard. P21 and P22 keep separate databases, programs, schedules, checkpoints and sealed forward studies. The [local engine](p23/README.md) processes the archive offline after the initial download. Browser actions cannot launch a replay or submit an order.

## Navigation

| Area | Purpose | Routes |
| --- | --- | --- |
| Overview | Equity, daily returns, risk and data quality | `#overview`, `#lab` |
| Trading | Paper portfolios, fills and order history | `#portfolios`, `#execution` |
| Strategies | Profiles, rules, entries and exits | `#profiles`, `#strategies`, `#selection`, `#trailing` |
| Research | Export comparison, studies, market regimes and candidates | `#comparison`, `#backtesting`, `#copy-replay`, `#regime`, `#research`, `#profitability`, `#intelligence` |
| Data | Markets and wallet activity | `#markets`, `#discovery`, `#smart-money` |
| Risk | Portfolio and position exposure | `#risk`, `#risk-lab` |
| System | Service status and configuration | `#system`, `#settings` |

Press Ctrl+K or Cmd+K to search. Existing deep links remain available. Overview, profiles and comparison work without a live stream.

## Data flow

```mermaid
flowchart LR
  A[P21] -->|data and export| G[Gateway]
  B[P22] -->|data and export| G
  C[P23 offline engine] -->|verify| D[Aggregate report]
  D -->|read only| G
  G --> S[Protocol and account checks]
  S --> H[Overview]
  G --> V[On-demand comparison]
  P[Draft profile] --> R[Local revisions]
  R --> J[Private JSON file]
  J -->|validate schema and hash chain| R
```

- [Platform adapter](gateway/ui/platform.ts) validates the protocol and equity series for each study independently. The export timestamp and last historical UTC day have different meanings. A failed study leaves the other available.
- Daily returns use consecutive closing balances including costs and open positions. The chart groups 20 days per row. Column height scales to the largest absolute daily return in the current view. Compare numerical values across views.
- [Comparison](gateway/ui/comparison.ts) checks pinned plan and code hashes, UTC days, source hashes, funding, wallet groups and fill counts. Both reference curves start at USD 100. Their daily values must agree within USD 0.000001. The drawdown brake is a separate P22 rule.
- Keep the archive year and separately funded extension distinct. Monthly estimates require 30 days. Reference minute drawdowns require matching periods and agreement within 0.0000001. The brake requires an exact P22 window. Report daily drawdown separately and leave incomplete minute results unknown.
- Walk-forward and sealed forward studies stay separate. Matching controls demonstrate reproducibility. Shared execution logic limits independent validation.

## Profiles and revisions

A draft records the P22 protocol, rule, EUR capital, paper mode, costs, targets and revision reason. Each subsequent revision includes the previous SHA-256 identifier. This detects accidental changes but cannot establish authorship.

The EUR 200 and EUR 180 scenarios include fees, funding and slippage with zero server costs. The USD 100 controls retain USD 12 in annual operating costs. Minimum sizes and wallet limits require separate simulations at each capital level.

Drafts live in tab memory. Export the history before reloading. Local import requires an empty history, the original schema, a matching protocol and a complete revision chain. Keep credentials, journals and wallet details out of revision notes.

## Service boundaries

| Services | State and dependencies |
| --- | --- |
| gateway | Sessions, authenticated reads, exports and UI. A restart ends active sessions. |
| simulator, lab, market, profit | Separate accounts, source-specific fills, costs and time resolution. |
| alpha, mission | Both read lab and market. Mission also reads alpha. Keep capital bases separate. |
| intelligence, discovery, smart | Research and wallet analysis. Smart reads discovery. Private research inputs remain isolated. |
| backtest, mirror, risklab | Mirror reads the backtest volume read-only. Risk Lab reads mirror. |
| trailing, selection, regime | Independent controls, historical references for P21 and separate forward state. |
| p21, p22 | Independent checks, checkpoints and sealing. P22 reads the P21 export. |

## Validation and rollback

1. Record run ID, version, UTC window, capital, currency, markets, execution time, costs, study type, variant count, source digest, code hash and quality issues. Treat missing fields as unknown.
2. Validate the pinned source revision, manifest, fills and funding before committing a day. Rank wallets using completed prior days. Preserve gaps and version corrections separately.
3. Record the source time and earliest eligible execution time. Reconcile fees, slippage, funding and operations separately. Document exchange rates, minimum sizes and precision.
4. Compare cohorts, candidate order, timing, costs, positions, equity and drawdown. Investigate multi-day holds and rejected first candidates. Unexplained differences block migration.
5. Migrate one service at a time after study completion, a verified export and a tested rollback. Measure CPU, peak memory, I/O and disk growth before and after each change.

Run `python -B check_p23.py --images` to validate source fingerprints, Compose, gateway tests, navigation, revision chains, the UI build and isolated images. Add `--exports FILE21 FILE22` for offline audits. In the browser, switch studies, check the brake, compare sources and round-trip a draft history.

Configure `P23_REPORT_DIR` to enable authenticated reads at `/p23/data`. Removing that setting hides the optional report. Keep the previous gateway image available for rollback. Leave worker images and volumes intact. Line endings affect protocol hashes, so verify the intended image against its export before release.
