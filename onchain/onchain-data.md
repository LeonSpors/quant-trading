<sub>[On-chain quant](README.md)</sub>

# 🔎 On-chain data

Blockchains are public databases: every transfer, swap and liquidation is recorded. That's a unique data source, but most “on-chain alpha” you see online is untested storytelling. Treat it like any other signal: hypothesis → honest backtest.

## What you can measure

| Category | Examples | Typical use |
|---|---|---|
| Flows | Exchange inflows/outflows, stablecoin minting, bridge flows | Supply/demand pressure, risk-on/risk-off |
| Holders | Whale wallet balances, holder concentration, smart-money wallets | Positioning, crowding |
| Derivatives | Funding rates, open interest, liquidations, basis | Leverage and crowding; carry trades |
| DeFi | TVL, DEX volume, lending utilisation, yields | Sector rotation, carry |
| Supply | Token unlocks, vesting schedules, emissions | Predictable sell pressure |
| Network | Active addresses, fees, transactions | Long-horizon valuation stories (weak evidence) |

## Evidence check

- **Some evidence / clear mechanism:** funding & basis (carry), liquidation cascades (short-term), token unlocks (supply events), stablecoin flows (liquidity).
- **Weak or mixed:** “active addresses predict price”, most on-chain “valuation ratios”, single-whale tracking.
- Always check: is the data available **at the time** (no revisions)? Are labels (e.g. “exchange wallet”) assigned **after** the fact?

## Free sources

- DEX/pool data: [DexPaprika MCP](https://quants.md/mcps/dexpaprika-mcp/) (no key)
- Market data: [CoinGecko MCP](https://quants.md/mcps/coingecko-mcp/) (keyless)
- Cross-chain analytics: [Bitquery MCP](https://quants.md/mcps/bitquery-mcp/)
- Perp history: [0xArchive MCP](https://quants.md/mcps/0xarchive-mcp/)
- Raw contract state: [onchain-mcp](https://quants.md/mcps/onchain-mcp/)
- Whale & smart-money trackers, crypto included: [hft.md/insider](https://hft.md/insider/)

More in [data sources](../tools/data-sources.md#crypto--on-chain).

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Help%20me%20test%20one%20on-chain%20signal%20honestly%3A%20%22large%20stablecoin%20inflows%20to%20exchanges%20predict%20higher%20BTC%20returns%20over%20the%20next%207%20days%22.%20Write%20the%20research%20plan%20%28data%20source%2C%20how%20to%20avoid%20look-ahead%20in%20wallet%20labels%2C%20the%20exact%20signal%2C%20the%20test%2C%20the%20baseline%2C%20and%20what%20result%20would%20reject%20it%29%2C%20then%20the%20Python%20skeleton.)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/onchain/onchain-data.md) · [日本語](../ja/onchain/onchain-data.md)</sub>

</div>
