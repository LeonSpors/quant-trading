<sub>🌐 [English](../../onchain/prediction-markets.md) · **简体中文** · [日本語](../../ja/onchain/prediction-markets.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../onchain/prediction-markets.md)为准。

<sub>[链上量化](README.md)</sub>

# 🎲 预测市场

一份「事件发生就支付 1 美元」的合约，价格在 0 到 1 美元之间。它的价格就是群体隐含的概率。Polymarket（基于加密）和 Kalshi（受美国监管）是最大的两个平台。

## 唯一重要的问题

> 我的概率估计是否比市场**校准得更好**，并且差距超过手续费 + 价差？

当你认为概率为 p、以价格 q 买入一份 1 美元合约时，每份的期望值：**EV = p − q**（未计手续费）。

## 一套有纪律的流程

1. 在看价格**之前先写下你的概率**（避免锚定）。
2. 从**基准率**出发（这类事件通常多久发生一次？），再用证据更新。这就是[贝叶斯](../foundations/probability.md#贝叶斯定理)。
3. 只有当 |p − q| 超过成本加安全边际时才交易。
4. 用**分数凯利**确定仓位：买入「是」时，二元合约的 f\* = (p − q) / (1 − q)。使用其中的四分之一到一半。见[凯利](../risk/kelly.md)。
5. **跟踪校准度**：在你判断为 70% 的所有事件中，是否大约 70% 发生了？没有这个，你就不知道自己是否有能力。
6. 阅读**结算规则**；很多亏损源于误解了什么才算数。

## 已知规律

- **热门–冷门偏差：**在博彩式市场中，冷门往往被高估。
- 薄弱市场在新闻发布后**更新缓慢**。
- 同一事件的**跨平台价差**（如果结算规则完全一致，就是纯套利）。

📘 [第 01 课 · 贝叶斯](https://hft.md/learn/bayes/) · [第 02 课 · 期望值](https://hft.md/learn/expectation/) · [第 20 课 · 凯利](https://hft.md/learn/kelly/)

## GPT-6.3 Astra 工具

[Polymarket 工具](https://quants.md/brokers/polymarket/) · [Kalshi 工具](https://quants.md/brokers/kalshi/) · kalshi-ai-trading-bot（先衡量优势是否真实）· [prediction-market-mcp](https://quants.md/mcps/prediction-market-mcp/)（多个平台的赔率）· [DepthFeed MCP](https://quants.md/mcps/depthfeed-mcp/)（订单簿深度）

策略页面：[预测市场错误定价](../strategies/market-microstructure/prediction-market-mispricing.md)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E5%81%9A%E6%88%91%E7%9A%84%E9%A2%84%E6%B5%8B%E5%B8%82%E5%9C%BA%E9%A2%84%E6%B5%8B%E6%95%99%E7%BB%83%E3%80%82%E7%BB%99%E6%88%91%E4%B8%80%E5%BC%A0%E9%A2%84%E6%B5%8B%E5%B7%A5%E4%BD%9C%E8%A1%A8%EF%BC%9A%E5%9F%BA%E5%87%86%E7%8E%87%E3%80%81%E6%94%AF%E6%8C%81%E4%B8%8E%E5%8F%8D%E5%AF%B9%E7%9A%84%E5%85%B3%E9%94%AE%E8%AF%81%E6%8D%AE%E3%80%81%E6%88%91%E7%9A%84%E6%A6%82%E7%8E%87%E3%80%81%E5%B8%82%E5%9C%BA%E4%BB%B7%E6%A0%BC%E3%80%81%E6%89%A3%E9%99%A4%202%25%20%E6%89%8B%E7%BB%AD%E8%B4%B9%E5%90%8E%E7%9A%84%E4%BC%98%E5%8A%BF%EF%BC%8C%E4%BB%A5%E5%8F%8A%201%2C000%20%E7%BE%8E%E5%85%83%E6%9C%AC%E9%87%91%E4%B8%8B%E5%9B%9B%E5%88%86%E4%B9%8B%E4%B8%80%E5%87%AF%E5%88%A9%E7%9A%84%E4%BB%93%E4%BD%8D%E3%80%82%E7%84%B6%E5%90%8E%E7%94%A8%E4%B8%80%E4%B8%AA%E4%BD%A0%E9%80%89%E7%9A%84%E5%81%87%E8%AE%BE%E4%BA%8B%E4%BB%B6%E5%B8%A6%E6%88%91%E8%B5%B0%E4%B8%80%E9%81%8D%EF%BC%8C%E5%B9%B6%E7%94%A8%205%20%E9%81%93%E7%BB%83%E4%B9%A0%E9%A2%98%E7%BB%99%E6%88%91%E7%9A%84%E6%A0%A1%E5%87%86%E5%BA%A6%E6%89%93%E5%88%86%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!CAUTION]
> 请确认预测市场在你所在地区是合法的。永远不要利用你无权使用的信息进行交易。

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../onchain/prediction-markets.md) · **简体中文** · [日本語](../../ja/onchain/prediction-markets.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
