# P27 · Spot paper accounts

Use Dashboard to compare four independent, persistent accounts. Trading shows positions, queued signals and the last 100 paper executions. Strategies assigns a rule to a venue and starting balance. A saved revision takes effect immediately on that paper account, with no reset of equity or drawdown. Portfolio shows allocation, limits and observed gaps. Research retains historical comparisons and the older independent studies. The previous overview is at #archive.

## Execution

Both public books are sampled every ten seconds. Bybit BTC/USDC and Hyperliquid UBTC/USDC are distinct instruments. Each account starts at 120 or 200 USDC and uses its own cash and position. Never sum their capital or assume shared liquidity. No fiat conversion, server cost, borrowing or perpetual funding applies. Model fees are 25 and 10 basis points per side respectively. These are assumptions, not account-specific rates.

The engine takes the last observed midpoint per UTC minute. After 16 closed samples, Trend compares five and fifteen minute means with a 10 bp band. Breakout compares the close to the prior fifteen highs or five lows of this sampled series. Each is a spot-only rule. Trend is the initial rule. Neither is a continuation of the historical wallet studies.

A decision waits for a later book observation. Model buys use the ask and sells use the bid, with size rounded down, full displayed depth required, and no price interpolation. A wide spread (>20 bp) prevents entry. The model omits queueing, additional market impact, network latency beyond the observation delay and actual exchange fills. A stale or crossed quote cannot execute. Gaps over 20 seconds invalidate queued signals and restart warmup. Equity marks use the bid. Default entry budget is 25% of free cash. A 10% observed drawdown permanently locks entries and requests a sale on the next eligible observation. Minimum size and liquidity can delay exits. Pausing an account only blocks entries.

SQLite commits quotes, account state, revisions and executions transactionally. A process lock and Recreate deployment enforce one writer on the pinned node. The server stores ticks continuously. Monitor disk usage. Include paper.sqlite in SQLite online backups. Keep this volume separate from archived studies.

## Read-only observations

Public prices need no credentials. An optional private Kubernetes Secret named paper-observers can supply key and secret for Bybit and address for Hyperliquid. Provision outside the repository. Never enter private keys or seed phrases. Use only a read-only, IP-restricted Bybit key. The connector checks readOnly before querying the unified USDC wallet. BYBIT_REGION defaults to EU. GLOBAL requires an explicit deployment setting. Confirm account eligibility and API availability with the venue. There is no regional fallback. Hyperliquid uses the public account address for spot balances. The dashboard displays these balances independently of simulated capital. There is no withdrawal or order endpoint.

## Release

Build gateway/ui with npm ci and npm run build. Stage gateway/app.py, reports.py, login.html, ui/dist and the p27 package together under a versioned read-only release directory. Run python3 p27/manifests.py BASE_GATEWAY_JSON ABSOLUTE_PAPER_DIRECTORY on the node. Use an unmodified base gateway manifest with a pinned Python runtime image. The data directory must belong to UID 10001. Apply engine.json first, check both venue timestamps, then apply gateway.json. Only gateway pods may reach the engine. Verify unauthenticated redirects, origin checks, revision persistence and existing worker identities. To roll back, restore the base gateway manifest and scale paper-engine to zero. Preserve the paper volume. Do not start a second writer.
