# Paper research delivery and acceptance

## Release contract

Keep P54 and its study clock running unchanged. Defer P55. Run separate workloads in quant with no broker credentials or order routes. Read existing databases through read-only connections with query_only. Never expose source identities, observations, secrets or sealed findings. Preserve the scheduled December review.

Use the same 100 sources and four independent virtual accounts per comparison (Bybit Global and Hyperliquid, each with 180 and 500 USDC). Track infrastructure expenses separately. Test the hypothesis of 6.18% geometric net monthly growth with peak drawdown strictly below 20%. Use marked equity and complete UTC days. Suppress monthly equivalents until 30 complete, consecutive, flow-free days.

For each phase in order, create a dedicated features/ branch, implement, run deterministic tests, review the diff for correctness and privacy, fix defects and repeat verification before opening a PR. Verify repository, account, commit authorship, tree, checks and publication metadata. Merge only the reviewed revision. Record the previous manifest, service health, ledger watermark and all 19 worker UIDs and restart counts. Exercise recovery on a copy, compare build hashes and deploy the isolated service. Require readiness, advancing observations where expected, unchanged workers, gateway continuity and a recovery path before starting the next branch. Restore the previous isolated release on regression, retaining journals. Stop on unexplained drift.

Distinguish verified software from observed study acceptance. Report unavailable inputs and incomplete windows as pending or failed. Missing evidence blocks promotion. Never infer historical coverage from a deployment smoke test.

## 1. Data quality and accounting

Integrate the local research core after checking its publication contents. Build an append-only history for point-in-time selection independent of the 200-close display buffer. Recover only verifiable prior events. Record provenance and both event and knowledge time. Screen on ten closes across three prior UTC dates, compare split periods and remove the two best wins. Retain exclusions.

* Link every decision to a stable signal and account, including rejection reason and occupied capacity. Preserve event, receipt, confirmation, quote, fill and ledger clocks independently. Represent unknowns explicitly.
* Capture timestamped bid and ask depth for BTC, ETH, SOL, XRP, DOGE, LINK and BNB at both venues. Version funding, contract rules and fees. Verify instrument, settlement and product type. Keep spot distinct and reject substitutes. Compress and bound book storage, retaining decision evidence.
* Register experiments and all variants before evaluation. Reconcile daily ending equity to opening equity plus realized gains, change in open marks, signed funding and flows less fees. Require absolute residual below 0.01 USDC per account per day and zero orphan fills.
* Require at least 99% coverage per expected stream and decision set. Count missed intervals during outages. Empty samples cannot pass. Test future-data truncation, duplicate delivery, history beyond 200, gaps and interrupted restart.

## 2. Shared execution and risk

Share planning, inventory, costs, risk checks and ledger between replay and isolated paper execution. Use only the first eligible observed book strictly after confirmation. Round to venue increments, enforce minimum size and value, consume cumulative depth and reject invalid, stale or insufficient quotes. Charge turnover on each side. Attribute waiting and spread embedded in execution once.

* Enforce strategy and combined limits on actual trading accounts. Evaluate protection immediately even during entry pauses. Persist outstanding exits across gaps. Reconcile positions before resuming.
* Replay each complete UTC day with the recorded inputs. Compare gross, fees, funding, open marks, execution attribution and net equity. Require absolute tracking error at most five basis points of opening equity per account per day.
* Test delayed and missing books, partial reductions, protective exits, simultaneous requests, duplicate fills and recovery from an isolated checkpoint.

## 3. Registered hypotheses

Freeze three primary rules, their parameters, eligible universe, cash baseline, costs, delay tests and variant count before evaluation. Use released observations only. Keep the sealed hold-out closed. Report gross and net for full development and chronological validation samples, concentration, drawdown, uncertainty and failed gates. Check for selection bias and overfitting. Treat negative results as evidence against the tested rule and missing evidence separately.

* A tests persistence from slow adjustment in BTC and ETH. Use completed daily bars, lagged long, short or flat targets, volatility scaling and bounded exposure.
* B tests whether independent wallet groups reveal direction before slower participants. Cluster correlated sources across the fixed roster, suppress repeated small additions, require expected edge after costs and maintain immediate protection.
* C tests compensation from leveraged demand in BTC and ETH. Account separately for spot and perpetual fills, basis, funding, collateral, available capital, liquidity, fees and unwind risk on both legs.
* Verify timing, costs, stress and missing-leg cases. Apply every lifecycle check in sequence. Deploy rules independently of eligibility. Only validated rules may enter paper. Require observed forward evidence over at least 90 days and retain the manual barrier. Live access remains disabled.

## 4. Private decision dashboard

Expose an authenticated, read-only strategy comparison with backtest, validation, paper and locked live review. Use consistent definitions for gross and net returns, marked drawdown, coverage, trade count, costs and elapsed days by account and stage. Show reasons for rejection, stale inputs, missing windows and gate status. Preserve existing studies and private account boundaries.

Test unauthorized access, expiry, ownership, redaction, stale and empty states, metric parity and the production build. Verify deployed access and health without exposing private data.

## Final review

Trace decisions through execution, replay and display. Recheck all four merged trees against running builds, rollback artifacts, continuity, access boundaries and lifecycle locks. Summarize tests, UTC windows, sample sizes, gaps, unpassed thresholds and operational risks separately from strategy performance.
