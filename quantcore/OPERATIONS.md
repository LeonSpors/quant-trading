# Isolated paper services

All workloads use the pinned gateway runtime with an overridden entry point and read-only release directory. No workload receives account credentials, verifier files or service account tokens. The existing gateway remains the session authority. The dashboard delegates a HEAD request to the protected gateway icon and accepts only HTTP 200. It forwards only the session cookie and configured host. The HTTPS proxy routes exactly /decisions to the internal paper-board service. Sign in at /login and open /decisions. Use the existing overview link to return to the historical studies.

## Checks

* Generate the deployment with the module for the intended service, the reviewed revision and the pinned image digest. Use quantcore.workload for paper-history, quantcore.paper for paper-sim, quantcore.research for paper-rules and quantcore.board for paper-board. Supply the existing private hostname to the board at runtime. Store manifests outside the checkout.
* Compare the normalized release file digest before starting. Keep the four writable directories distinct. Mount upstream observations read-only. Verify the journal cursor, all 14 streams, funding, orphan count, 100-source gateway readiness, unchanged P54 start and unchanged historical pod identities.
* Run the focused unittest modules test_history, test_execution, test_primary and test_board. Exercise recovery on a copy. Verify a missing or expired session redirects without rendering data. Never log the session or private payload.
* Restore the prior site configuration and check syntax before a graceful proxy reload if routing fails. For a first installation remove the exact new workload and its service only. For an update reapply its last verified manifest. Retain the data directories. Never restart the historical gateway to recover a separate workload.

## Evidence boundaries

The observer samples ten levels every ten seconds and retains 35 days of depth. Daily counts and the journal outlive the rolling book store. Historical fees are model assumptions from the instrument configuration. The first sampled executable quote can differ from an exchange's first tick. Historical rejected attempts without source records cannot be reconstructed. Open marks older than ten seconds invalidate a historical day boundary.

The execution ledger stores decision inputs for replay. Signed funding uses the last available pre-settlement midpoint as a proxy. Spread and waiting estimates are embedded in fills. Daily reconciliation uses the current closing state before the next day's first event. A day without execution events cannot establish replay accuracy.

The fixed primary register adds three hypotheses and two sensitivity runs for the daily proxy. The original research register retains its earlier trials. The daily proxy uses released Bybit USDC prices and assumes 20 basis points per turnover unit. It excludes funding, lot filters and actual book depth. Its validation slice overlaps the full development sample. The wallet screen uses anonymous groups and prior completed days. Carry needs two synchronous legs, a day of observed funding and sufficient collateral. Candidate observations do not constitute trades. There is no live path.

## Automatic paper handoff

The trusted validation job owns /srv/quant/live/paper-validation. Mount it read-only at /validation in research, execution and the dashboard. The validator publishes its completed primary study through quantcore.handoff.finish_validation(root, report). Use the same destination on unsuccessful reruns. This writes one atomic JSON report per scope, for example Bybit-180-A.json. Treat write access to this directory as permission to supply evidence. Keep it outside all worker write mounts.

Each report carries account, rule, version (handoff.VERSION captured at study start), scope (USDC-observed-books), dataset (64 lowercase hexadecimal digest), completed and expires (UTC milliseconds), and evidence for all three lifecycle stages. The output hook derives stage_reached unless already supplied. A passing report must reach PAPER. Legacy USDT studies, the daily proxy, test fixtures and sealed hold-outs cannot supply production evidence. Neither a status flag nor a target grants permission. Never copy a synthetic report to the server.

Research observes report changes automatically. Only subsequent decisions enter research.sqlite outbox in the same transaction as the decision. Paper checks the exact report digest again at execution. Each ledger event identifies one account, rule, stream and signal. The delivery cursor advances only over terminal outcomes. A restart can safely redeliver an event. Missing books time out after 15 seconds. Malformed rows are counted in invalid_delivery. Removing or expiring a report cancels pending entries and schedules a protective exit at subsequent executable depth. Carry opens and unwinds both legs atomically. No automatic transition beyond paper is available.

For rollout install research, then execution, then the dashboard. Check the outbox, delivery cursor, validation counts and ledger on read-only connections. If recovery is required with open positions, keep protection running and withdraw eligibility first. Never run a legacy consumer on a ledger containing paired events.

## Automatic validation reports

The private validation deployment runs quantcore.validator. Only this process has a writable report mount. Its source mounts are read-only and its separate checkpoint directory is /srv/quant/live/validation. It has no paper ledger or outbox write access. The service publishes twelve reports at startup and processes the prior UTC day after 00:15 UTC. The first complete observation day starts on 22 December 2026. Until it closes, reports show zero development days and fail the evidence checks. No previous proxy results count towards validation.

The registered study uses the actual decision log, independently recovered market identities and subsequent depth. The primary and four diagnostic paths in validation_plan.json share position accounting and protection. Two size or cost neighbours, doubled fees and one additional book of delay run separately for each scope. Across four accounts and three rules this gives 60 paths. The deflation calculation includes earlier registered base trials and the current primary and neighbour trials. Reported net returns include both execution sides and signed funding. Gross excludes fees and funding and retains realized execution prices.

Initial days without usable trend or carry inputs are excluded as warm-up. Once the sample begins, missing days and failed coverage checks remain visible. The final 30 percent of development days overlap the full sample. The fixed-rule forward statistic uses returns after the first 365 days. The sealed sample stays closed. The 40 percent symbol concentration gate remains binding even for rules limited to two assets.

The service commits all scopes, outstanding signals, positions and running totals for each day together. It retains daily evidence and the report history beyond book retention. Repeated publication of the same cutoff restores the same bytes. Failure withdraws all grants and a stopped worker cannot renew an expired report. A gap beyond 34 days requires recovery from preserved source observations. Never bridge missing days with simulated observations.

For rollback stop only the validation deployment and withdraw its reports. Keep checkpoints and prior reports for recovery. Restore the earlier board deployment manifest if needed. No gateway changes are required.
