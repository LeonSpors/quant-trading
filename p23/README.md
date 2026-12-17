# P23 archive processing and paper execution

Run these commands from the repository root in an isolated Python 3.11 environment. Reserve about 4 GB for nine UTC days or 10 GB for 30 days, plus temporary storage for verification. Keep the dedicated archive directory, database, reports and wallet aliases outside Git.

```powershell
python -m pip install -r p23/requirements.txt
$env:P23_INPUTS = Join-Path $env:LOCALAPPDATA 'quant-p23/archive-v1'
python -B -m p23 fetch --root $env:P23_INPUTS --days 9
python -B -m p23 ingest --root $env:P23_INPUTS --days 9
python -B -m p23 replay --root $env:P23_INPUTS --days 9
python -B -m p23 verify --root $env:P23_INPUTS --days 9
python -B -m unittest -v p23.test_archive
```

Only `fetch` requires network access after installation. The day count always starts on 18 November 2025. Rerun an interrupted command to check existing files and resume. The manifest pins each Parquet hash. Funding checks cover market membership, hourly coverage and finite values. Compare funding hashes with approved exports to verify provenance. Use a fresh directory for a different revision.

## Processing and execution

- `ingest` selects wallets before processing the current day. Yesterday's wallets remain visible only to cancel pending confirmations. One DuckDB transaction commits each day's market minutes, funding, events, gaps, source evidence and updated rankings.
- `replay` reads the daily packages. One signal stream feeds three independent USD 100 controls. Day 366 resets capital and retains market history. Shorter runs keep open positions.
- Signals confirm at the close of minute +5. The earliest entry is the open of +6. The journal uses UTC epoch minutes and records occupied accounts. Day timestamps use milliseconds. The flexible and drawdown brake rules inherit P22's first-candidate leverage convention even if a later candidate fills. Changing this requires a new revision.
- Net USD profit equals gross profit including open positions less fees, slippage, signed funding and operations. Controls retain USD 12 per year in operating costs. Missing prices during an open position leave `minuteDD` null. The `observedDD` and `dailyDD` fractions describe observed and closing drawdown respectively.
- `verify` rebuilds reference books from raw files in a temporary database. A mismatch stops the report. P21 checks two controls and P22 checks all three. Shared signal and execution code can hide common model errors.

## Regression coverage

The nine-day test checks the source fingerprint against both approved exports from 17 December 2026. The first nine days contain 23,403,296 fill rows, 22 signals and 14 confirmations. Each account closed one trade and retained one open position. The brake remained inactive.

The 30-day check covers 18 November through 17 December 2025 with 61,023,688 fill rows, 78 signals and 37 confirmations. It compares source hashes and all 31 equity points including opening capital against exports rounded to four decimals. On 29 November all eight markets lacked prices at 08:48 and 08:49 UTC during an open BTC position. The complete minute drawdown is unknown. The daily curve remains available.

Further checks must cover the first actual brake activation, competing entries where the first candidate is rejected and the capital reset after day 365. The existing workers retain control blocks, walk-forward tests and forward state.

## EUR comparison and dashboard

```powershell
python -B -m p23 fetch --root $env:P23_INPUTS --days 30
python -B -m p23 ingest --root $env:P23_INPUTS --days 30
python -B -m p23 paper --root $env:P23_INPUTS --days 30
python -B -m p23 dashboard --root $env:P23_INPUTS --days 30
$env:P23_REPORT_DIR = Join-Path $env:P23_INPUTS 'reports'
node test_engine.mjs (Join-Path $env:P23_REPORT_DIR 'dashboard.json')
python -B -m unittest -v p23.test_archive
```

The paper comparison runs the flexible, wallet limit and drawdown brake rules at EUR 180 and EUR 200. All six accounts share one signal stream. Changes to browser drafts cannot trigger a run.

The [ECB rate for 17 November 2025](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ:C_202505659) values initial capital once at USD 1.1593 per EUR. The model omits currency trades, conversion charges and subsequent EUR revaluation. Server costs are zero. Fees, slippage, funding and the USD 10 minimum follow the archive model. Quantities round down to the [lot sizes](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size) observed through Hyperliquid `info/meta` on 17 December 2026. Historical precision changes are unknown.

Run commands sequentially. Ingestion requires exclusive access. The dashboard command verifies the controls before atomically replacing `reports/dashboard.json`. A failed run leaves the previous report intact. Check its end date. Reports cover the first 1 to 365 days and exclude the separately funded extension.

Give the [gateway](../gateway/README.md) read-only access to the report directory. Its authenticated route reads only the fixed file in `P23_REPORT_DIR`. The checksum detects corruption. Restrict write permissions to trusted producers. Reports exclude wallet aliases, individual orders, raw data and drafts. An unset directory hides the report. A corrupt file raises a warning. Refreshing rereads the file without starting a background job.

## P25 shared replay and 120-day comparison

The dashboard command now processes all three USD controls and six EUR scenarios on the same UTC minute batches. The two independent reference implementations still rebuild the controls from raw inputs. Keep the operating charge in the controls. All six EUR accounts have zero server cost.

Use a separate private archive with enough space for about 34 GB of raw data plus the database and temporary verification files. Keep the existing worker volumes and production reports outside this path. A different input fingerprint requires a fresh ingest. The local data module uses LF to preserve its original source fingerprint.

```powershell
python -B -m p23 fetch --root $env:P23_INPUTS --days 120
python -B -m p23 ingest --root $env:P23_INPUTS --days 120
python -B -m p23 dashboard --root $env:P23_INPUTS --days 120
$env:P25_REPORT = Join-Path $env:P23_INPUTS 'reports/dashboard.json'
python -B -m unittest -v p23.test_archive gateway.test_gateway
node test_engine.mjs $env:P25_REPORT
```

For reports longer than 30 days the dashboard shows both the entire period and a second view beginning on day 31. The second view uses equity at the close of day 30 as its starting value and initial high-water mark. Wallet history, open positions, pending confirmations and risk state continue across the boundary. Fees, slippage, signed funding and marked gross profit are differences between ledger snapshots. Closed trades count exits within the selected period. The open count is measured at its end. Data gaps during exposure leave minute drawdown unresolved.

From day 61 onward a third view starts at the close of day 60. With 120 days this isolates the latest 60 days without reinitializing any accounts. All three views are historical. The full-period diagnostics use each closed trade's net result after fees, slippage and signed funding. Top-two and wallet shares use the sum of positive closed results as their denominator. Subtracting the two best positive trades from total net (including open P&L) is an arithmetic sensitivity check. It cannot simulate how later position sizes would change.

Gap runs count consecutive minutes of missing or zero-volume prices during an open position. Observed drawdown uses available marks only. The brake scales new entries from the pre-entry drawdown, by half at 10% and by a quarter at 15%. Only filled entries count. Wallet-based reductions are tracked separately.

The additional days belong to the historical archive and may already have informed strategy selection. Keep the independently funded 27-day extension and forward observations separate. The updated gateway also reads earlier compact reports. Deploy compatible readers before promoting a detailed report.

## P26 paper stream and 180-day comparison

The first 120 days are the previous research window. Days 121 through 180 use the actual opening equity, positions, risk state and wallet limits carried over from day 120. The additional days are historical observations and may have influenced earlier research. All six EUR profiles exclude server costs. Each row includes the net results and count of closed shorts. Long results are the remaining closed trades. The open mark is included only in total equity. A large share of positive P&L in two trades or one wallet indicates sensitivity to those trades. Removing their contributions arithmetically cannot reproduce a different execution path.

Allow about 50 GB for the 180 raw days plus space for verification. Run sequentially in the same private input directory.

```powershell
python -B -m p23 fetch --root $env:P23_INPUTS --days 180
python -B -m p23 ingest --root $env:P23_INPUTS --days 180
python -B -m p23 dashboard --root $env:P23_INPUTS --days 180
$env:P25_REPORT = Join-Path $env:P23_INPUTS 'reports/dashboard.json'
python -B -m unittest p23.test_archive gateway.test_gateway
node test_engine.mjs $env:P25_REPORT
```

The dashboard verifier also feeds one closed minute at a time into a separate in-memory book. Every UTC day must match the batch replay for the pending confirmations, signals, marks and full account state. The stream and batch share strategy and execution code. The comparison tests sequencing and state, while the independent P21 and P22 raw controls still check the reference accounts. The verified minute count is historical coverage, never a count of live observations.

### Standalone paper runtime

Build from the repository root. Supply only a trusted, private producer of closed UTC minutes on standard input. No producer is connected by deployment. Do not mount study volumes, broker credentials or forward reports.

```sh
docker build -f p23/Paper.Dockerfile -t quant-stream:paper .
docker run --rm -i --network none --read-only --cap-drop ALL --security-opt no-new-privileges --cpus 0.5 --memory 384m --pids-limit 32 -v "$CONTROL:/control:ro" quant-stream:paper
```

Use a dedicated control directory. The process emits an initial paper status, then a summary per accepted minute. A missing feed never generates fills. There is no order transport, account connection or live-order mode.

- Each line contains a JSON object with a consecutive integer UTC epoch minute in `minute`, observed `bars` by symbol (open, high, low, close, USD volume), hourly `funding` by symbol (empty outside the hour), and the ordered wallet `events` from the existing event schema. Omit unobserved bars. Never interpolate.
- Start at UTC midnight. The first minute of each day additionally carries the frozen eligible wallet IDs in `people` and the preceding minute in `rankCutoff`. The producer must prove source completeness and prior-day ranking before submission. The consumer checks the cutoff and structure. It cannot authenticate the producer from the packet alone.
- The process accepts each minute for 60 seconds after its close. Confirmations use the five completed minutes after a signal. A simulated entry can use the next minute's observed open only after that minute is available. This is delayed paper accounting and cannot establish actual fillability.
- A manual `STOP` file, a missing or zero-volume mark on an exposed market, or 20% observed drawdown in any account locks new entries in all six accounts. Existing positions continue normal paper exit and funding processing while valid data arrives. This operational interlock is separate from the historical comparison and its 10% and 15% brake tiers.
- Duplicates, missing packets, stale data and invalid inputs terminate the session. State is in memory. Do not restart into an existing session without reconstructing the trusted sequence and reconciling balances. Durable recovery, a validated real-time producer, and fresh currency conversion for a new forward start remain outstanding. Historical EUR balances retain the original fixed conversion.
