<sub>[GPT-6.3 Astra for trading](README.md)</sub>

# 🧩 MCP servers for trading

GPT-6.3 Astra reaches live data and brokers through **MCP servers**. This page is a short starter kit of data servers and venue pages, taken from the third-party **[quants.md](https://quants.md)** directory. They are independent projects: read each source before installing, and keep everything read-only or on paper first.

**Money tags:** 🟢 Read-only · 🟡 Paper first · 🔴 Can trade live

> [!IMPORTANT]
> Install [guardrails](guardrails.md) **before** anything tagged 🔴.

---

## 📡 Data (start here: all read-only)

| Tool | What you get | Tag |
|---|---|---|
| [Alpha Vantage MCP](https://quants.md/mcps/alpha-vantage-mcp/) | Stocks, options with Greeks, fundamentals, FX, crypto, indicators, macro; free key | 🟢 |
| [Financial Datasets MCP](https://quants.md/mcps/financial-datasets-mcp-server/) | Prices, statements and filings for 30k+ tickers | 🟢 |
| [Massive (ex-Polygon) MCP](https://quants.md/mcps/mcp-massive/) | Stocks, options, FX, crypto, futures, news | 🟢 |
| [yahoo-finance-mcp](https://quants.md/mcps/yahoo-finance-mcp/) | Free Yahoo data: prices, statements, options, news | 🟢 |
| [FRED MCP](https://quants.md/mcps/fred-mcp-server/) | 800k+ macro series for regime and rates research | 🟢 |
| [SEC EDGAR MCP](https://quants.md/mcps/sec-edgar-mcp/) | Filings, XBRL financials, insider transactions | 🟢 |
| [CoinGecko MCP](https://quants.md/mcps/coingecko-mcp/) | Keyless crypto prices and markets, the easiest crypto start | 🟢 |
| [DexPaprika MCP](https://quants.md/mcps/dexpaprika-mcp/) | DEX trades, pools, tokens across 30+ chains, no key | 🟢 |
| [Bitquery MCP](https://quants.md/mcps/bitquery-mcp/) | On-chain trading analytics incl. Hyperliquid & Polymarket flows | 🟢 |
| [0xArchive MCP](https://quants.md/mcps/0xarchive-mcp/) | Historical Hyperliquid/Lighter order books, trades and funding | 🟢 |
| [hedge-fund-tracker](https://quants.md/mcps/hedge-fund-tracker/) | 13F/13D filings with summaries | 🟢 |

## 🏦 Brokers & venues (paper first!)

| Venue | Page on quants.md | Notes |
|---|---|---|
| Alpaca (US) | [Alpaca tools](https://quants.md/brokers/alpaca/) | Free paper account: the best place to start |
| Interactive Brokers (global) | [IBKR tools](https://quants.md/brokers/interactive-brokers/) | Official connector + community servers |
| Zerodha (India) | [Zerodha tools](https://quants.md/brokers/zerodha/) | Kite MCP: holdings, orders, quotes |
| QuantConnect | [QuantConnect tools](https://quants.md/brokers/quantconnect/) | Run LEAN backtests from GPT-6.3 Astra |
| TradingView | [TradingView tools](https://quants.md/brokers/tradingview/) | Compile Pine Script, run indicators |
| CCXT (100+ crypto exchanges) | [CCXT tools](https://quants.md/brokers/ccxt/) | Keys stay local; live is opt-in with caps |
| Hyperliquid | [Hyperliquid tools](https://quants.md/brokers/hyperliquid/) | On-chain perps |
| Polymarket / Kalshi | [Polymarket](https://quants.md/brokers/polymarket/) · [Kalshi](https://quants.md/brokers/kalshi/) | Prediction markets |
| All brokers | [quants.md/brokers](https://quants.md/brokers/) | 24 venues |

## More

- 315 trading bots for Grok, for comparison: [hft.md/grok-bots](https://hft.md/grok-bots/)
- 1,569 AI trading prompts & skills from GitHub: [hft.md/prompts](https://hft.md/prompts/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=I%20want%20to%20set%20up%20GPT-6.3%20Astra%20for%20trading%20research.%20My%20market%20is%20%5BUS%20stocks%20%2F%20Indian%20stocks%20%2F%20crypto%20%2F%20prediction%20markets%5D%20and%20I%20want%20%5Bresearch%20only%20%2F%20paper%20trading%5D.%20Using%20the%20catalogue%20at%20https%3A%2F%2Fquants.md%2Fllms.txt%2C%20recommend%20a%20minimal%20stack%20of%20at%20most%206%20components%20%28MCP%20servers%2C%20skills%2C%20agents%2C%20hooks%29%2C%20explain%20what%20each%20does%2C%20its%20money-risk%20tag%2C%20and%20give%20me%20the%20install%20order%20with%20the%20guardrails%20first.)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/astra/mcp-skills-agents.md) · [日本語](../ja/astra/mcp-skills-agents.md)</sub>

</div>
