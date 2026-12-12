<sub>🌐 [English](../../foundations/options-math.md) · **简体中文** · [日本語](../../ja/foundations/options-math.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../foundations/options-math.md)为准。

<sub>[基础知识](README.md)</sub>

# 🎢 交易者的期权数学

期权让你交易波动率，而不只是方向。你只需要几个关键概念，不需要完整的随机微积分。

---

## 收益结构

- **看涨期权：**以行权价 K 买入的权利 → 收益 max(S − K, 0)
- **看跌期权：**以 K 卖出的权利 → 收益 max(K − S, 0)
- 买方亏损有限（权利金）；卖方收益有限，潜在亏损可能很大。

📘 [收益图（3D）](https://hft.md/formulas/options/payoff/)

## 看涨–看跌平价

C − P = S − K·e^(−rT)（欧式期权，无分红）。如果它被打破，就存在套利。这也意味着看涨期权等于看跌期权加股票再减去一份债券。

📘 [看涨–看跌平价](https://hft.md/formulas/options/put-call-parity/) · [远期价格](https://hft.md/formulas/options/forward-price/)

## 一段话讲清 Black–Scholes

假设股票服从波动率恒定的几何布朗运动。那么可以通过连续交易股票来完美对冲期权，所以期权价格不依赖于预期收益，只依赖于 S、K、T、r 和 σ。唯一无法直接观察的输入是 **σ**。

📘 [几何布朗运动](https://hft.md/formulas/options/geometric-brownian-motion/) · [Black–Scholes 看涨](https://hft.md/formulas/options/black-scholes-call/) · [看跌](https://hft.md/formulas/options/black-scholes-put/) · [二叉树](https://hft.md/formulas/options/binomial-tree/)

## 隐含波动率

把市场价格代入 Black–Scholes 反解出 σ：这就是隐含波动率（IV），即市场对未来波动率的预测加上风险溢价。比较 IV 与实际波动率，就是[波动率风险溢价](../strategies/options-volatility/volatility-risk-premium.md)的基础。

📘 [隐含波动率](https://hft.md/formulas/options/implied-volatility/)

## 希腊字母

| 希腊字母 | 敏感于 | 交易者的含义 |
|---|---|---|
| [Delta](https://hft.md/formulas/options/delta/) | 标的价格 | 等效持股数；对冲比率 |
| [Gamma](https://hft.md/formulas/options/gamma/) | Delta 的变化 | 你的对冲失效得有多快；多头 gamma 喜欢大波动 |
| [Vega](https://hft.md/formulas/options/vega/) | 隐含波动率 | 你对波动率的押注 |
| [Theta](https://hft.md/formulas/options/theta/) | 时间流逝 | 期权买方每天付给卖方的「租金」 |
| [Rho](https://hft.md/formulas/options/rho/) | 利率 | 对短期期权通常影响很小 |

**Gamma 与 Theta** 是核心权衡：做多期权 = 多头 gamma、支付 theta；做空期权 = 收取 theta、空头 gamma。[Gamma 剥头皮](https://hft.md/formulas/options/gamma-scalping/)展示了 delta 对冲如何把实际波动率转化为盈亏。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E7%94%A8%E4%B8%80%E4%B8%AA%E8%B4%AF%E7%A9%BF%E5%A7%8B%E7%BB%88%E7%9A%84%E4%BE%8B%E5%AD%90%E7%BB%99%E6%88%91%E8%AE%B2%E6%9C%9F%E6%9D%83%E5%B8%8C%E8%85%8A%E5%AD%97%E6%AF%8D%EF%BC%9A%E4%B8%80%E5%8F%AA%20100%20%E7%BE%8E%E5%85%83%E8%82%A1%E7%A5%A8%E7%9A%84%2030%20%E5%A4%A9%E5%B9%B3%E5%80%BC%E7%9C%8B%E6%B6%A8%E6%9C%9F%E6%9D%83%EF%BC%8C%E9%9A%90%E5%90%AB%E6%B3%A2%E5%8A%A8%E7%8E%87%2020%25%E3%80%82%E7%BB%99%E5%87%BA%E8%BF%91%E4%BC%BC%E7%9A%84%20delta%E3%80%81gamma%E3%80%81vega%20%E5%92%8C%20theta%EF%BC%8C%E5%A6%82%E6%9E%9C%E6%98%8E%E5%A4%A9%E8%82%A1%E4%BB%B7%E5%8F%98%E5%8A%A8%205%25%20%E4%B8%8E%E6%A8%AA%E7%9B%98%E4%B8%80%E5%91%A8%E6%88%91%E7%9A%84%E7%9B%88%E4%BA%8F%E5%88%86%E5%88%AB%E5%A6%82%E4%BD%95%EF%BC%8C%E4%BB%A5%E5%8F%8A%E4%B8%BA%E4%BB%80%E4%B9%88%E6%9C%9F%E6%9D%83%E5%8D%96%E6%96%B9%E6%98%AF%E3%80%8C%E7%A9%BA%E5%A4%B4%20gamma%E3%80%8D%E3%80%82%E7%84%B6%E5%90%8E%E8%80%83%E8%80%83%E6%88%91%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

## 期权相关的 GPT-6.3 Astra 工具

- [Alpha Vantage MCP](https://quants.md/mcps/alpha-vantage-mcp/)：使用免费密钥获取带希腊字母的期权数据

---

返回 [🧮 基础知识](README.md) · 前往 [📈 策略](../strategies/README.md)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/options-math.md) · **简体中文** · [日本語](../../ja/foundations/options-math.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
