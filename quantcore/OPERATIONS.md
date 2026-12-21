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

The fixed primary register adds three hypotheses and two sensitivity runs for the daily proxy. The original research register retains its earlier trials. The daily proxy uses released Bybit USDC prices and assumes 20 basis points per turnover unit. It excludes funding, lot filters and actual book depth. Its validation slice overlaps the full development sample. The wallet screen uses anonymous groups and prior completed days. Carry needs two synchronous legs, a day of observed funding and sufficient collateral. Candidate observations do not constitute trades. This release publishes no paper targets. An eligible execution adapter would need to consume validated evidence and preserve paired-leg controls. There is no live path.
