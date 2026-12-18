# P28 · Wallet following

The two green dashboard cards compare separate paper accounts. Choose 120 or 200 USDC and one rule. The selector changes the view. All 36 perpetual books run concurrently, independently of the four existing spot books. The authenticated endpoint /api/follow is read-only. Only the existing spot engine can mount optional private account credentials.

## Source and confirmation

The watchlist is frozen for a 30-day observation. Run bootstrap.py offline on historical input tables only. It reads scores and sizes for the 30 complete UTC days ending just before 2026-12-15. It never uses a checkpoint or a forward result. Compare both independent outputs before installing the private watchlist. Rank by realized P&L after fees divided by the square root of fill count, requiring five days, 20 fills and positive score. From the first 50, prefer wallets with median daily holding duration of at least four hours, then fill up to 24 by rank. The narrow cohort contains two wallets. Selection bias and a stale cohort are material risks.

Poll public Hyperliquid fills for completed minutes starting after launch. A failed or truncated response from any wallet holds the cursor. Gaps beyond the bounded recovery window are counted. The public API can omit old history. No reconstruction of missing data is assumed. Require an opening or reversal, cancel on a close or inconsistent direction, and confirm using six complete, nonempty one-minute candles from the signal through minute +5. Expire late confirmations. Inspect only a subsequent fresh book for execution. Compare this decision offline with python -m p28.check_signals using the P23 input directory and code on PYTHONPATH. This checks direction and timing on shared complete candles, not trading performance.

## Comparison

Wallet, Wallet-Limit, DD-Bremse, both modules combined, long-only, short-only and the wider 24-wallet pool use the common BTC, ETH, SOL, XRP, DOGE, LINK and BNB universe. BTC trend and breakout serve as two additional technical controls. Wallet-Limit halves a repeat entry within 30 days. The brake halves size at 10% drawdown and quarters it at 15%. A 19% observed drawdown blocks entries and requests an exit. The fixed pool stops receiving new signals after 30 days. Existing positions retain risk management. The technical controls continue separately.

Each book models one position with at most half the smaller of initial and current capital. Opens use rounded quantity, instrument minimums, a 20 bp spread cap, and displayed depth. Bybit USDC and Hyperliquid use model taker fees of 5.5 and 4.5 bp per side. The trade price is the observed side of the book. Mark to midpoint. Use published funding rates with a sampled settlement midpoint. An unavailable rate delays closing and leaves P&L provisional. No server costs. Trailing stop at 5%, maximum holding time seven days, exit on a subsequent eligible quote. Gaps, latency, depth changes, liquidation and price impact can make real results differ substantially. No real orders or keys.

## Release

Stage gateway, p27 and p28 with the built UI in a versioned release directory. From there run python -B -m p28.manifests BASE_GATEWAY_JSON ABSOLUTE_LEDGER_DIRECTORY ABSOLUTE_WATCH_DIRECTORY. Use the original gateway template, a dedicated writable directory for UID 10001, and a read-only watch directory containing only watch.json. Apply wallet.json, verify both feeds and full scan progress, then apply gateway.json. Preserve existing spot and research deployments. Restore the prior gateway manifest and scale wallet-paper to zero if necessary. Keep the ledger and the fixed watchlist for recovery.
