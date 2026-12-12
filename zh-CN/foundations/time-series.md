<sub>🌐 [English](../../foundations/time-series.md) · **简体中文** · [日本語](../../ja/foundations/time-series.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../foundations/time-series.md)为准。

<sub>[基础知识](README.md)</sub>

# ⏱️ 交易者的时间序列

价格是时间上的序列，几乎每个量化概念都在讨论今天与昨天的关系。

---

## 收益率：简单收益与对数收益

- 简单收益：rₜ = Pₜ / Pₜ₋₁ − 1（在组合中可跨**资产**相加）
- 对数收益：ln(Pₜ / Pₜ₋₁)（可跨**时间**相加）

组合计算用简单收益，复利/统计用对数收益。永远使用**复权**价格（拆股、分红）。

📘 [简单收益与对数收益](https://hft.md/formulas/time-series/simple-vs-log-returns/) · [对数收益近似](https://hft.md/formulas/mental-math/log-return-approx/)

## 随机游走

如果价格是纯随机游走，过去的走势对未来毫无信息，大多数交易规则都只是噪声。每个策略都在声称价格在某个特定方面**不是**完美的随机游走。

📘 [随机游走（3D）](https://hft.md/formulas/time-series/random-walk/)

## 自相关：动量与均值回归

自相关 = 一个序列与自身过去值的相关性。

- 某个周期上**正**自相关 → 趋势延续 → [动量](../strategies/multi-asset/time-series-momentum.md)
- **负**自相关 → 走势反转 → [反转](../strategies/equities/short-term-reversal.md)、[配对交易](../strategies/equities/pairs-trading.md)

📘 [自相关](https://hft.md/formulas/time-series/autocorrelation/) · [AR(1)](https://hft.md/formulas/time-series/ar1/)

## 均值回归与半衰期

对于服从 sₜ = φ·sₜ₋₁ + ε 的价差，**半衰期**（差距收敛一半所需时间）为 ln(0.5) / ln(φ)。它告诉你一笔配对交易大概要多久；如果半衰期比你能持有的时间还长，就别交易它。

📘 [均值回归半衰期](https://hft.md/formulas/time-series/mean-reversion-half-life/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=%E5%86%99%20Python%EF%BC%9A%E8%BE%93%E5%85%A5%E4%B8%A4%E6%9D%A1%E4%BB%B7%E6%A0%BC%E5%BA%8F%E5%88%97%EF%BC%8C%E7%94%A8%E6%BB%9A%E5%8A%A8%E5%AF%B9%E5%86%B2%E6%AF%94%E7%8E%87%E6%9E%84%E5%BB%BA%E5%AF%B9%E6%95%B0%E4%BB%B7%E6%A0%BC%E4%BB%B7%E5%B7%AE%EF%BC%8C%E7%94%A8%20ADF%20%E6%A3%80%E9%AA%8C%E5%85%B6%E5%B9%B3%E7%A8%B3%E6%80%A7%EF%BC%8C%E4%BC%B0%E8%AE%A1%20AR%281%29%20%E7%B3%BB%E6%95%B0%E5%92%8C%E5%8D%8A%E8%A1%B0%E6%9C%9F%EF%BC%8C%E5%B9%B6%E7%94%A8%E9%80%9A%E4%BF%97%E8%AF%AD%E8%A8%80%E5%91%8A%E8%AF%89%E6%88%91%E5%AE%83%E6%98%AF%E5%90%A6%E9%80%82%E5%90%88%E5%81%9A%E9%85%8D%E5%AF%B9%E4%BA%A4%E6%98%93%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

## 波动率聚集

平静之后是平静，剧烈之后是剧烈。这就是为什么近期波动率能预测近期未来的波动率，也是[波动率目标](../strategies/multi-asset/volatility-targeting.md)和大多数仓位管理方法的基础。

- **EWMA 波动率：**σ²ₜ = λ·σ²ₜ₋₁ + (1 − λ)·r²ₜ₋₁（RiskMetrics 使用 λ = 0.94）
- **GARCH(1,1)：**增加了一个长期平均波动率，估计值会向它回归

📘 [EWMA 波动率](https://hft.md/formulas/time-series/ewma-volatility/) · [GARCH](https://hft.md/formulas/time-series/garch/) · [波动率缩放](https://hft.md/formulas/time-series/volatility-scaling/)

## 平稳性

大多数统计方法假设过程不随时间变化。价格不平稳；收益大致平稳；价差可能平稳也可能不平稳。市场还会切换**体制**（低利率时代与高利率时代、十进制报价前后）。一个体制下的结果可能无法延续到另一个体制。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E4%BB%8E%E4%BA%A4%E6%98%93%E8%80%85%E7%9A%84%E8%A7%92%E5%BA%A6%E5%90%91%E6%88%91%E8%A7%A3%E9%87%8A%E5%B9%B3%E7%A8%B3%E6%80%A7%E3%80%81%E5%B8%82%E5%9C%BA%E4%BD%93%E5%88%B6%E5%92%8C%E7%BB%93%E6%9E%84%E6%80%A7%E6%96%AD%E7%82%B9%EF%BC%8C%E7%BB%99%E5%87%BA%203%20%E4%B8%AA%E7%AD%96%E7%95%A5%E5%9B%A0%E4%BD%93%E5%88%B6%E5%8F%98%E5%8C%96%E8%80%8C%E5%A4%B1%E6%95%88%E7%9A%84%E5%8E%86%E5%8F%B2%E4%BE%8B%E5%AD%90%E3%80%82%E7%84%B6%E5%90%8E%E7%BB%99%E6%88%91%E5%B1%95%E7%A4%BA%E6%A3%80%E6%B5%8B%E7%AD%96%E7%95%A5%E6%94%B6%E7%9B%8A%E7%BB%93%E6%9E%84%E6%80%A7%E6%96%AD%E7%82%B9%E7%9A%84%20Python%20%E4%BB%A3%E7%A0%81%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

---

**下一页：**[🤖 机器学习 →](machine-learning.md)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/time-series.md) · **简体中文** · [日本語](../../ja/foundations/time-series.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
