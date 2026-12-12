<sub>🌐 [English](../../astra/mcp-skills-agents.md) · **简体中文** · [日本語](../../ja/astra/mcp-skills-agents.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../astra/mcp-skills-agents.md)为准。

<sub>[用 GPT-6.3 Astra 做交易](README.md)</sub>

# 🧩 交易用的 MCP 服务器

GPT-6.3 Astra 通过 **MCP 服务器**连接实时数据和券商。本页是一个精简的入门套件，数据服务器和平台页面取自第三方目录 **[quants.md](https://quants.md)**。它们都是独立项目：安装前请阅读源码，并保持只读或先在模拟盘使用。

**资金标签：**🟢 只读 · 🟡 先模拟 · 🔴 可实盘交易

> [!IMPORTANT]
> 在安装任何标为 🔴 的工具**之前**，先装好[安全护栏](guardrails.md)。

---

## 📡 数据（从这里开始：全部只读）

| 工具 | 你能得到 | 标签 |
|---|---|---|
| [Alpha Vantage MCP](https://quants.md/mcps/alpha-vantage-mcp/) | 股票、带希腊字母的期权、基本面、外汇、加密、指标、宏观；免费密钥 | 🟢 |
| [Financial Datasets MCP](https://quants.md/mcps/financial-datasets-mcp-server/) | 3 万多个代码的价格、财报和文件 | 🟢 |
| [Massive（原 Polygon）MCP](https://quants.md/mcps/mcp-massive/) | 股票、期权、外汇、加密、期货、新闻 | 🟢 |
| [yahoo-finance-mcp](https://quants.md/mcps/yahoo-finance-mcp/) | 免费的 Yahoo 数据：价格、财报、期权、新闻 | 🟢 |
| [FRED MCP](https://quants.md/mcps/fred-mcp-server/) | 80 万多个宏观序列，用于市场体制和利率研究 | 🟢 |
| [SEC EDGAR MCP](https://quants.md/mcps/sec-edgar-mcp/) | 申报文件、XBRL 财务数据、内部人交易 | 🟢 |
| [CoinGecko MCP](https://quants.md/mcps/coingecko-mcp/) | 无需密钥的加密价格和市场数据，最简单的加密入门 | 🟢 |
| [DexPaprika MCP](https://quants.md/mcps/dexpaprika-mcp/) | 30 多条链上的 DEX 交易、池子、代币，无需密钥 | 🟢 |
| [Bitquery MCP](https://quants.md/mcps/bitquery-mcp/) | 链上交易分析，包括 Hyperliquid 和 Polymarket 资金流 | 🟢 |
| [0xArchive MCP](https://quants.md/mcps/0xarchive-mcp/) | Hyperliquid/Lighter 历史订单簿、成交和资金费率 | 🟢 |
| [hedge-fund-tracker](https://quants.md/mcps/hedge-fund-tracker/) | 带摘要的 13F/13D 申报 | 🟢 |

## 🏦 券商与交易平台（先模拟！）

| 平台 | quants.md 页面 | 说明 |
|---|---|---|
| Alpaca（美国） | [Alpaca 工具](https://quants.md/brokers/alpaca/) | 免费模拟账户：最好的起点 |
| Interactive Brokers（全球） | [IBKR 工具](https://quants.md/brokers/interactive-brokers/) | 官方连接器 + 社区服务器 |
| Zerodha（印度） | [Zerodha 工具](https://quants.md/brokers/zerodha/) | Kite MCP：持仓、订单、行情 |
| QuantConnect | [QuantConnect 工具](https://quants.md/brokers/quantconnect/) | 从 GPT-6.3 Astra 运行 LEAN 回测 |
| TradingView | [TradingView 工具](https://quants.md/brokers/tradingview/) | 编译 Pine Script、运行指标 |
| CCXT（100 多家加密交易所） | [CCXT 工具](https://quants.md/brokers/ccxt/) | 密钥保存在本地；实盘需主动开启并设上限 |
| Hyperliquid | [Hyperliquid 工具](https://quants.md/brokers/hyperliquid/) | 链上永续合约 |
| Polymarket / Kalshi | [Polymarket](https://quants.md/brokers/polymarket/) · [Kalshi](https://quants.md/brokers/kalshi/) | 预测市场 |
| 所有券商 | [quants.md/brokers](https://quants.md/brokers/) | 24 个平台 |

## 更多

- 作为对比，315 个 Grok 交易机器人：[hft.md/grok-bots](https://hft.md/grok-bots/)
- GitHub 上的 1,569 个 AI 交易提示词和技能：[hft.md/prompts](https://hft.md/prompts/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E6%83%B3%E4%B8%BA%E4%BA%A4%E6%98%93%E7%A0%94%E7%A9%B6%E9%85%8D%E7%BD%AE%20GPT-6.3%20Astra%E3%80%82%E6%88%91%E7%9A%84%E5%B8%82%E5%9C%BA%E6%98%AF%20%5B%E7%BE%8E%E8%82%A1%20%2F%20%E5%8D%B0%E5%BA%A6%E8%82%A1%E7%A5%A8%20%2F%20%E5%8A%A0%E5%AF%86%20%2F%20%E9%A2%84%E6%B5%8B%E5%B8%82%E5%9C%BA%5D%EF%BC%8C%E6%88%91%E6%83%B3%E8%A6%81%20%5B%E5%8F%AA%E5%81%9A%E7%A0%94%E7%A9%B6%20%2F%20%E6%A8%A1%E6%8B%9F%E4%BA%A4%E6%98%93%5D%E3%80%82%E5%8F%82%E8%80%83%20https%3A%2F%2Fquants.md%2Fllms.txt%20%E4%B8%8A%E7%9A%84%E7%9B%AE%E5%BD%95%EF%BC%8C%E6%8E%A8%E8%8D%90%E4%B8%80%E4%B8%AA%E6%9C%80%E5%A4%9A%206%20%E4%B8%AA%E7%BB%84%E4%BB%B6%EF%BC%88MCP%20%E6%9C%8D%E5%8A%A1%E5%99%A8%E3%80%81%E6%8A%80%E8%83%BD%E3%80%81%E6%99%BA%E8%83%BD%E4%BD%93%E3%80%81%E9%92%A9%E5%AD%90%EF%BC%89%E7%9A%84%E6%9C%80%E5%B0%8F%E7%BB%84%E5%90%88%EF%BC%8C%E8%A7%A3%E9%87%8A%E6%AF%8F%E4%B8%AA%E7%9A%84%E4%BD%9C%E7%94%A8%E5%92%8C%E8%B5%84%E9%87%91%E9%A3%8E%E9%99%A9%E6%A0%87%E7%AD%BE%EF%BC%8C%E5%B9%B6%E7%BB%99%E5%87%BA%E5%85%88%E8%A3%85%E6%8A%A4%E6%A0%8F%E7%9A%84%E5%AE%89%E8%A3%85%E9%A1%BA%E5%BA%8F%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../astra/mcp-skills-agents.md) · **简体中文** · [日本語](../../ja/astra/mcp-skills-agents.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
