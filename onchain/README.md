# 🪙 On-chain & crypto quant

Crypto markets run 24/7, publish their order books and transactions openly, and have instruments that don't exist elsewhere (perpetual swaps, AMMs, on-chain prediction markets). That makes them the best playground for a new quant, and the easiest place to blow up.

| Page | What's inside |
|---|---|
| [🔄 DeFi & AMMs](defi-and-amms.md) | How automated market makers price trades, impermanent loss, LPing as short volatility, MEV |
| [🔎 On-chain data](onchain-data.md) | What you can measure on-chain, free sources, which signals have any evidence |
| [🎲 Prediction markets](prediction-markets.md) | Polymarket & Kalshi: prices as probabilities, calibration, sizing |

## Crypto strategies in the library

- [Crypto trend following](../strategies/crypto/crypto-trend-following.md) (with [runnable code](../code/strategies/crypto_trend.py))
- [Crypto factors: size & momentum](../strategies/crypto/crypto-cross-sectional-factors.md)
- [Funding-rate carry / cash-and-carry basis](../strategies/crypto/funding-rate-basis.md)
- [Market making](../strategies/market-microstructure/market-making.md) · [Order-book imbalance](../strategies/market-microstructure/order-book-imbalance.md) · [Prediction-market mispricing](../strategies/market-microstructure/prediction-market-mispricing.md)

## How crypto is different (read before trading)

| Difference | What it means for you |
|---|---|
| 24/7 markets | Annualise with 365 days; gaps happen on weekends too; you need automation or limits |
| Volatility 3–5× stocks | Position sizes must be much smaller for the same risk |
| Perpetual swaps + funding | Leverage is easy and liquidation is automatic, so your stop may be the exchange's liquidation engine |
| Exchange / counterparty risk | Mt. Gox, FTX: your edge means nothing if the venue fails. Spread across venues, withdraw profits |
| Survivorship bias is extreme | Thousands of dead coins vanish from today's lists |
| Smart-contract risk | DeFi code can be exploited; audits reduce but don't remove risk |
| Data quality varies | Wash trading and fake volume on some venues: use reputable exchanges' data |

## GPT-6.3 Astra tools for crypto

- Data: [CoinGecko MCP](https://quants.md/mcps/coingecko-mcp/) (keyless) · [DexPaprika MCP](https://quants.md/mcps/dexpaprika-mcp/) · [Bitquery MCP](https://quants.md/mcps/bitquery-mcp/) · [0xArchive MCP](https://quants.md/mcps/0xarchive-mcp/) (Hyperliquid/Lighter history)
- Venues: [CCXT](https://quants.md/brokers/ccxt/) · [Hyperliquid](https://quants.md/brokers/hyperliquid/) · [OKX](https://quants.md/brokers/okx/) · [Binance](https://quants.md/brokers/binance/) · [Kraken](https://quants.md/brokers/kraken/) · [Coinbase AgentKit](https://quants.md/brokers/coinbase/)
- Track whales and smart money for free: [hft.md/insider](https://hft.md/insider/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=I%27m%20a%20crypto%20trader%20who%20wants%20to%20become%20systematic.%20Give%20me%20a%204-week%20plan%20to%20learn%20crypto%20quant%3A%20week%201%20data%20and%20returns%2C%20week%202%20trend%20and%20volatility%20sizing%2C%20week%203%20funding%20and%20basis%20trades%2C%20week%204%20risk%20and%20exchange%20safety.%20For%20each%20week%20list%20concepts%2C%20a%20Python%20mini-project%20using%20ccxt%20or%20free%20data%2C%20and%20one%20common%20mistake%20to%20avoid.)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/onchain/README.md) · [日本語](../ja/onchain/README.md)</sub>

</div>
