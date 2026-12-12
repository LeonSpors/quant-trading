<sub>🌐 [English](../../tools/brokers-and-apis.md) · **简体中文** · [日本語](../../ja/tools/brokers-and-apis.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../tools/brokers-and-apis.md)为准。

<sub>[工具](README.md)</sub>

# 🏦 面向系统化交易者的券商与 API

根据 **API**、**模拟交易**、**成本**和**你需要的市场**来选择券商。只有在装好[安全护栏](../astra/guardrails.md)之后，才把它连接到 GPT-6.3 Astra。

| 平台 | 市场 | 模拟交易 | GPT-6.3 Astra 工具 |
|---|---|---|---|
| **Alpaca** | 美股、ETF、期权、加密 | ✅ 免费 | [quants.md/brokers/alpaca](https://quants.md/brokers/alpaca/) |
| **Interactive Brokers（盈透）** | 全球股票、期货、期权、外汇、债券 | ✅ | [quants.md/brokers/interactive-brokers](https://quants.md/brokers/interactive-brokers/) |
| **tastytrade** | 美国期权、期货、股票 | 沙盒 | [quants.md/brokers/tastytrade](https://quants.md/brokers/tastytrade/) |
| **Charles Schwab（嘉信）** | 美股、期权 | 视情况而定 | [schwab-mcp](https://quants.md/mcps/schwab-mcp/) |
| **Public / Webull / Robinhood** | 美国多资产 | 视情况而定 | [Public](https://quants.md/brokers/public/) · [Webull](https://quants.md/brokers/webull/) · [Robinhood](https://quants.md/brokers/robinhood/) |
| **Zerodha（Kite）** | 印度 NSE/BSE、期货期权 | 通过第三方 | [quants.md/brokers/zerodha](https://quants.md/brokers/zerodha/) |
| **Trading 212** | 欧洲/英国股票和 ETF | 模拟账户 | [quants.md/brokers/trading212](https://quants.md/brokers/trading212/) |
| **MetaTrader 5** | 外汇、差价合约 | 模拟账户 | [quants.md/brokers/metatrader](https://quants.md/brokers/metatrader/) |
| **Binance / OKX / Kraken / Bitget / Coinbase** | 加密现货与衍生品 | 测试网 | [Binance](https://quants.md/brokers/binance/) · [OKX](https://quants.md/brokers/okx/) · [Kraken](https://quants.md/brokers/kraken/) · [Bitget](https://quants.md/brokers/bitget/) · [Coinbase](https://quants.md/brokers/coinbase/) |
| **CCXT**（100 多家交易所） | 加密 | 交易所测试网 | [quants.md/brokers/ccxt](https://quants.md/brokers/ccxt/) |
| **Hyperliquid** | 链上永续合约 | 测试网 | [quants.md/brokers/hyperliquid](https://quants.md/brokers/hyperliquid/) |
| **Polymarket / Kalshi** | 预测市场 | — | [Polymarket](https://quants.md/brokers/polymarket/) · [Kalshi](https://quants.md/brokers/kalshi/) |
| **QuantConnect** | 研究 + 通过多家券商实盘 | ✅ | [quants.md/brokers/quantconnect](https://quants.md/brokers/quantconnect/) |
| **TradingView** | 图表、Pine Script、提醒 | 模拟 | [quants.md/brokers/tradingview](https://quants.md/brokers/tradingview/) |

> 功能、费用和可用性会变化，也因国家而异。开户前请查看各平台官网。

## 选择前要检查什么

- [ ] API 是否文档齐全、稳定、限流友好？
- [ ] 是否有与实盘 API 相同的**模拟/沙盒**环境？
- [ ] API 密钥能否限制权限（禁止提现、IP 白名单、子账户）？
- [ ] 真实成本：佣金、价差、换汇、融券、资金费率、数据费
- [ ] 在你所在地区是否受监管？客户资产如何受保护？

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E4%BD%8F%E5%9C%A8%20%5B%E5%9B%BD%E5%AE%B6%5D%EF%BC%8C%E6%83%B3%E7%94%A8%20%5B%E8%A7%84%E6%A8%A1%5D%20%E7%9A%84%E8%B4%A6%E6%88%B7%E7%B3%BB%E7%BB%9F%E5%8C%96%E5%9C%B0%E4%BA%A4%E6%98%93%20%5B%E5%B8%82%E5%9C%BA%5D%E3%80%82%E4%BB%8E%20API%20%E8%B4%A8%E9%87%8F%E3%80%81%E6%A8%A1%E6%8B%9F%E4%BA%A4%E6%98%93%E3%80%81%E6%88%90%E6%9C%AC%E3%80%81%E7%9B%91%E7%AE%A1%E5%92%8C%20GPT-6.3%20Astra%2FMCP%20%E9%9B%86%E6%88%90%E5%87%A0%E4%B8%AA%E6%96%B9%E9%9D%A2%E6%AF%94%E8%BE%83%E5%90%88%E9%80%82%E7%9A%84%E5%88%B8%E5%95%86%EF%BC%8C%E5%B9%B6%E6%8E%A8%E8%8D%90%E4%B8%80%E4%B8%AA%E4%BB%8E%E6%A8%A1%E6%8B%9F%E7%9B%98%E5%BC%80%E5%A7%8B%E7%9A%84%E6%96%B9%E6%A1%88%E3%80%82%E6%8F%90%E9%86%92%E6%88%91%E5%88%B0%E5%AE%98%E7%BD%91%E6%A0%B8%E5%AE%9E%E6%9C%80%E6%96%B0%E7%9A%84%E8%B4%B9%E7%94%A8%E5%92%8C%E5%8F%AF%E7%94%A8%E6%80%A7%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

全部 24 个平台及其 MCP 服务器和技能：**[quants.md/brokers](https://quants.md/brokers/)**

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../tools/brokers-and-apis.md) · **简体中文** · [日本語](../../ja/tools/brokers-and-apis.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
