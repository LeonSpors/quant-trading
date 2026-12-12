<sub>🌐 [English](../../onchain/onchain-data.md) · **简体中文** · [日本語](../../ja/onchain/onchain-data.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../onchain/onchain-data.md)为准。

<sub>[链上量化](README.md)</sub>

# 🔎 链上数据

区块链是公开的数据库：每一笔转账、兑换和清算都有记录。这是一个独特的数据源，但网上看到的大多数「链上阿尔法」都是未经检验的故事。像对待其他信号一样对待它：假设 → 诚实的回测。

## 你能衡量什么

| 类别 | 例子 | 典型用途 |
|---|---|---|
| 资金流 | 交易所流入/流出、稳定币铸造、跨链桥流量 | 供需压力、风险偏好开启/关闭 |
| 持有者 | 巨鲸钱包余额、持有集中度、聪明钱钱包 | 仓位、拥挤度 |
| 衍生品 | 资金费率、持仓量、强平、基差 | 杠杆与拥挤；套息交易 |
| DeFi | TVL、DEX 成交量、借贷利用率、收益率 | 板块轮动、套息 |
| 供应 | 代币解锁、归属计划、排放 | 可预测的抛压 |
| 网络 | 活跃地址、手续费、交易数 | 长周期的估值故事（证据薄弱） |

## 证据检查

- **有一定证据 / 机制清晰：**资金费率与基差（套息）、强平连锁反应（短期）、代币解锁（供应事件）、稳定币流动（流动性）。
- **证据薄弱或不一致：**「活跃地址预测价格」、大多数链上「估值比率」、跟踪单个巨鲸。
- 一定要检查：数据在**当时**是否可得（没有修订）？标签（例如「交易所钱包」）是否是**事后**才加上的？

## 免费数据源

- DEX/池子数据：[DexPaprika MCP](https://quants.md/mcps/dexpaprika-mcp/)（无需密钥）
- 市场数据：[CoinGecko MCP](https://quants.md/mcps/coingecko-mcp/)（无需密钥）
- 跨链分析：[Bitquery MCP](https://quants.md/mcps/bitquery-mcp/)
- 永续合约历史：[0xArchive MCP](https://quants.md/mcps/0xarchive-mcp/)
- 原始合约状态：[onchain-mcp](https://quants.md/mcps/onchain-mcp/)
- 巨鲸与聪明钱追踪（含加密）：[hft.md/insider](https://hft.md/insider/)

更多见[数据源](../tools/data-sources.md#加密与链上)。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E5%B8%AE%E6%88%91%E8%AF%9A%E5%AE%9E%E5%9C%B0%E6%A3%80%E9%AA%8C%E4%B8%80%E4%B8%AA%E9%93%BE%E4%B8%8A%E4%BF%A1%E5%8F%B7%EF%BC%9A%E3%80%8C%E5%A4%A7%E9%87%8F%E7%A8%B3%E5%AE%9A%E5%B8%81%E6%B5%81%E5%85%A5%E4%BA%A4%E6%98%93%E6%89%80%E9%A2%84%E7%A4%BA%E7%9D%80%E6%9C%AA%E6%9D%A5%207%20%E5%A4%A9%20BTC%20%E6%94%B6%E7%9B%8A%E6%9B%B4%E9%AB%98%E3%80%8D%E3%80%82%E5%86%99%E5%87%BA%E7%A0%94%E7%A9%B6%E8%AE%A1%E5%88%92%EF%BC%88%E6%95%B0%E6%8D%AE%E6%9D%A5%E6%BA%90%E3%80%81%E5%A6%82%E4%BD%95%E9%81%BF%E5%85%8D%E9%92%B1%E5%8C%85%E6%A0%87%E7%AD%BE%E4%B8%AD%E7%9A%84%E6%9C%AA%E6%9D%A5%E5%87%BD%E6%95%B0%E3%80%81%E7%B2%BE%E7%A1%AE%E7%9A%84%E4%BF%A1%E5%8F%B7%E3%80%81%E6%A3%80%E9%AA%8C%E6%96%B9%E6%B3%95%E3%80%81%E5%9F%BA%E7%BA%BF%EF%BC%8C%E4%BB%A5%E5%8F%8A%E4%BB%80%E4%B9%88%E7%BB%93%E6%9E%9C%E4%BC%9A%E5%90%A6%E5%AE%9A%E5%AE%83%EF%BC%89%EF%BC%8C%E7%84%B6%E5%90%8E%E7%BB%99%E5%87%BA%20Python%20%E9%AA%A8%E6%9E%B6%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../onchain/onchain-data.md) · **简体中文** · [日本語](../../ja/onchain/onchain-data.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
