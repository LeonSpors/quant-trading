<sub>🌐 [English](../../onchain/README.md) · **简体中文** · [日本語](../../ja/onchain/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../onchain/README.md)为准。

# 🪙 链上与加密量化

加密市场全天候运行，公开订单簿和交易记录，还有其他市场没有的工具（永续合约、AMM、链上预测市场）。这使它成为新手量化最好的练习场，也是最容易爆仓的地方。

| 页面 | 内容 |
|---|---|
| [🔄 DeFi 与 AMM](defi-and-amms.md) | 自动做市商如何定价、无常损失、做 LP 等于卖出波动率、MEV |
| [🔎 链上数据](onchain-data.md) | 链上可以衡量什么、免费数据源、哪些信号有证据 |
| [🎲 预测市场](prediction-markets.md) | Polymarket 与 Kalshi：价格即概率、校准、仓位 |

## 策略库中的加密策略

- [加密货币趋势跟踪](../strategies/crypto/crypto-trend-following.md)（附[可运行代码](../../code/strategies/crypto_trend.py)）
- [加密因子：规模与动量](../strategies/crypto/crypto-cross-sectional-factors.md)
- [资金费率套息 / 期现基差](../strategies/crypto/funding-rate-basis.md)
- [做市](../strategies/market-microstructure/market-making.md) · [订单簿失衡](../strategies/market-microstructure/order-book-imbalance.md) · [预测市场错误定价](../strategies/market-microstructure/prediction-market-mispricing.md)

## 加密有何不同（交易前必读）

| 差异 | 对你意味着什么 |
|---|---|
| 全天候市场 | 年化用 365 天；周末也会跳空；你需要自动化或限制 |
| 波动率是股票的 3–5 倍 | 同样的风险下仓位必须小得多 |
| 永续合约 + 资金费率 | 加杠杆很容易，强平是自动的，所以你的止损可能就是交易所的强平引擎 |
| 交易所 / 对手方风险 | Mt. Gox、FTX：平台倒了，你的优势毫无意义。分散到多个平台，及时提取利润 |
| 幸存者偏差极其严重 | 成千上万的死币从今天的列表中消失了 |
| 智能合约风险 | DeFi 代码可能被攻击；审计能降低但无法消除风险 |
| 数据质量参差不齐 | 部分平台存在刷量和虚假成交量：使用信誉好的交易所的数据 |

## 加密相关的 GPT-6.3 Astra 工具

- 数据：[CoinGecko MCP](https://quants.md/mcps/coingecko-mcp/)（无需密钥）· [DexPaprika MCP](https://quants.md/mcps/dexpaprika-mcp/) · [Bitquery MCP](https://quants.md/mcps/bitquery-mcp/) · [0xArchive MCP](https://quants.md/mcps/0xarchive-mcp/)（Hyperliquid/Lighter 历史数据）
- 交易平台：[CCXT](https://quants.md/brokers/ccxt/) · [Hyperliquid](https://quants.md/brokers/hyperliquid/) · [OKX](https://quants.md/brokers/okx/) · [Binance](https://quants.md/brokers/binance/) · [Kraken](https://quants.md/brokers/kraken/) · [Coinbase AgentKit](https://quants.md/brokers/coinbase/)
- 免费追踪巨鲸和聪明钱：[hft.md/insider](https://hft.md/insider/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E6%98%AF%E4%B8%80%E5%90%8D%E6%83%B3%E8%A6%81%E7%B3%BB%E7%BB%9F%E5%8C%96%E7%9A%84%E5%8A%A0%E5%AF%86%E4%BA%A4%E6%98%93%E8%80%85%E3%80%82%E7%BB%99%E6%88%91%E4%B8%80%E4%B8%AA%204%20%E5%91%A8%E7%9A%84%E5%8A%A0%E5%AF%86%E9%87%8F%E5%8C%96%E5%AD%A6%E4%B9%A0%E8%AE%A1%E5%88%92%EF%BC%9A%E7%AC%AC%201%20%E5%91%A8%E6%95%B0%E6%8D%AE%E4%B8%8E%E6%94%B6%E7%9B%8A%EF%BC%8C%E7%AC%AC%202%20%E5%91%A8%E8%B6%8B%E5%8A%BF%E4%B8%8E%E6%B3%A2%E5%8A%A8%E7%8E%87%E4%BB%93%E4%BD%8D%EF%BC%8C%E7%AC%AC%203%20%E5%91%A8%E8%B5%84%E9%87%91%E8%B4%B9%E7%8E%87%E4%B8%8E%E5%9F%BA%E5%B7%AE%E4%BA%A4%E6%98%93%EF%BC%8C%E7%AC%AC%204%20%E5%91%A8%E9%A3%8E%E9%99%A9%E4%B8%8E%E4%BA%A4%E6%98%93%E6%89%80%E5%AE%89%E5%85%A8%E3%80%82%E6%AF%8F%E5%91%A8%E5%88%97%E5%87%BA%E6%A6%82%E5%BF%B5%E3%80%81%E4%B8%80%E4%B8%AA%E4%BD%BF%E7%94%A8%20ccxt%20%E6%88%96%E5%85%8D%E8%B4%B9%E6%95%B0%E6%8D%AE%E7%9A%84%20Python%20%E5%B0%8F%E9%A1%B9%E7%9B%AE%EF%BC%8C%E4%BB%A5%E5%8F%8A%E4%B8%80%E4%B8%AA%E8%A6%81%E9%81%BF%E5%85%8D%E7%9A%84%E5%B8%B8%E8%A7%81%E9%94%99%E8%AF%AF%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../onchain/README.md) · **简体中文** · [日本語](../../ja/onchain/README.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
