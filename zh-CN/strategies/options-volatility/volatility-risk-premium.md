<sub>🌐 [English](../../../strategies/options-volatility/volatility-risk-premium.md) · **简体中文** · [日本語](../../../ja/strategies/options-volatility/volatility-risk-premium.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../../strategies/options-volatility/volatility-risk-premium.md)为准。

<sub>[策略](../README.md) › [🎢 期权与波动率](README.md)</sub>

# 波动率风险溢价（卖出看跌期权）

> **期权的定价通常预期了比实际更大的波动；卖方赚取差额。**

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E9%98%85%E8%AF%BB%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fzh-CN%2Fstrategies%2Foptions-volatility%2Fvolatility-risk-premium.md%20%EF%BC%8C%E5%83%8F%E7%BB%99%E4%B8%80%E4%B8%AA%E8%81%AA%E6%98%8E%E7%9A%84%2015%20%E5%B2%81%E5%AD%A6%E7%94%9F%E8%AE%B2%E8%AF%BE%E4%B8%80%E6%A0%B7%EF%BC%8C%E6%95%99%E6%88%91%E3%80%8C%E6%B3%A2%E5%8A%A8%E7%8E%87%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%EF%BC%88%E5%8D%96%E5%87%BA%E7%9C%8B%E8%B7%8C%E6%9C%9F%E6%9D%83%EF%BC%89%E3%80%8D%E8%BF%99%E4%B8%AA%E4%BA%A4%E6%98%93%E7%AD%96%E7%95%A5%E3%80%82%E7%94%A8%E4%B8%80%E4%B8%AA%E5%85%B7%E4%BD%93%E7%9A%84%E6%95%B0%E5%AD%97%E4%BE%8B%E5%AD%90%EF%BC%8C%E8%A7%A3%E9%87%8A%E5%AE%83%E4%B8%BA%E4%BB%80%E4%B9%88%E5%8F%AF%E8%83%BD%E6%9C%89%E6%95%88%E4%BB%A5%E5%8F%8A%E4%BC%9A%E6%80%8E%E6%A0%B7%E5%A4%B1%E6%95%88%EF%BC%8C%E7%84%B6%E5%90%8E%E4%B8%80%E6%AC%A1%E4%B8%80%E4%B8%AA%E5%9C%B0%E9%97%AE%E6%88%91%203%20%E4%B8%AA%E9%97%AE%E9%A2%98%EF%BC%8C%E7%AD%89%E6%88%91%E5%9B%9E%E7%AD%94%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

| 难度 | 持有周期 | 市场 | 可运行代码 |
|---|---|---|---|
| 🟡 中级 | 每月 | 指数期权 | 让 GPT-6.3 Astra 来写 ↓ |

## 💡 通俗解释

隐含波动率（期权价格所预测的）通常高于随后实际发生的波动率。卖出期权，例如有现金担保的指数看跌期权，可以长期赚取这一差额。就像当一家保险公司。

## 🤔 为什么可能有效？

- 投资者愿意为崩盘保护多付钱，就像保险购买者一样。

## 📐 规则

1. 每月卖出一个月期的平值（或略虚值）指数看跌期权。
2. 持有等于行权价的现金，使仓位完全有担保（没有隐藏杠杆）。
3. 让它到期或在到期前展期；仓位要小。

## 🗂️ 所需数据

- 期权价格和隐含波动率（CBOE 数据、券商 API）

## ⚠️ 失效方式（请读两遍）

- 小而稳定的收益，罕见的巨额亏损（2018 年 2 月、2020 年 3 月）。
- 用杠杆裸卖期权是爆仓的方式。先算破产风险。

## 🤖 用 GPT-6.3 Astra 学习：一键直达

| 你想要 | 点击 |
|---|---|
| 通俗讲解 + 小测验 | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=%E9%98%85%E8%AF%BB%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fzh-CN%2Fstrategies%2Foptions-volatility%2Fvolatility-risk-premium.md%20%EF%BC%8C%E5%83%8F%E7%BB%99%E4%B8%80%E4%B8%AA%E8%81%AA%E6%98%8E%E7%9A%84%2015%20%E5%B2%81%E5%AD%A6%E7%94%9F%E8%AE%B2%E8%AF%BE%E4%B8%80%E6%A0%B7%EF%BC%8C%E6%95%99%E6%88%91%E3%80%8C%E6%B3%A2%E5%8A%A8%E7%8E%87%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%EF%BC%88%E5%8D%96%E5%87%BA%E7%9C%8B%E8%B7%8C%E6%9C%9F%E6%9D%83%EF%BC%89%E3%80%8D%E8%BF%99%E4%B8%AA%E4%BA%A4%E6%98%93%E7%AD%96%E7%95%A5%E3%80%82%E7%94%A8%E4%B8%80%E4%B8%AA%E5%85%B7%E4%BD%93%E7%9A%84%E6%95%B0%E5%AD%97%E4%BE%8B%E5%AD%90%EF%BC%8C%E8%A7%A3%E9%87%8A%E5%AE%83%E4%B8%BA%E4%BB%80%E4%B9%88%E5%8F%AF%E8%83%BD%E6%9C%89%E6%95%88%E4%BB%A5%E5%8F%8A%E4%BC%9A%E6%80%8E%E6%A0%B7%E5%A4%B1%E6%95%88%EF%BC%8C%E7%84%B6%E5%90%8E%E4%B8%80%E6%AC%A1%E4%B8%80%E4%B8%AA%E5%9C%B0%E9%97%AE%E6%88%91%203%20%E4%B8%AA%E9%97%AE%E9%A2%98%EF%BC%8C%E7%AD%89%E6%88%91%E5%9B%9E%E7%AD%94%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82) |
| 写出完整的 Python 回测 | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=%E4%BB%A5%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fzh-CN%2Fstrategies%2Foptions-volatility%2Fvolatility-risk-premium.md%20%E4%B8%BA%E8%A7%84%E6%A0%BC%EF%BC%8C%E7%94%A8%20pandas%20%E5%92%8C%20yfinance%20%E5%86%99%E4%B8%80%E4%B8%AA%E5%AE%8C%E6%95%B4%E3%80%81%E5%8F%AF%E8%BF%90%E8%A1%8C%E7%9A%84%E3%80%8C%E6%B3%A2%E5%8A%A8%E7%8E%87%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%EF%BC%88%E5%8D%96%E5%87%BA%E7%9C%8B%E8%B7%8C%E6%9C%9F%E6%9D%83%EF%BC%89%E3%80%8DPython%20%E5%9B%9E%E6%B5%8B%E3%80%82%E8%A7%84%E5%88%99%EF%BC%9A%E4%BF%A1%E5%8F%B7%E5%8F%AA%E7%94%A8%E8%BF%87%E5%8E%BB%E7%9A%84%E6%95%B0%E6%8D%AE%EF%BC%8C%E4%B8%8B%E4%B8%80%E6%A0%B9K%E7%BA%BF%E6%88%90%E4%BA%A4%EF%BC%8C%E8%AE%A1%E5%85%A5%2010%20%E4%B8%AA%E5%9F%BA%E7%82%B9%E6%88%90%E6%9C%AC%EF%BC%8C%E6%8A%A5%E5%91%8A%E5%85%A8%E6%A0%B7%E6%9C%AC%E5%92%8C%E6%9C%80%E5%90%8E%2030%25%20%E6%A0%B7%E6%9C%AC%E5%A4%96%E7%9A%84%E5%B9%B4%E5%8C%96%E6%94%B6%E7%9B%8A%E3%80%81%E5%A4%8F%E6%99%AE%E3%80%81%E6%9C%80%E5%A4%A7%E5%9B%9E%E6%92%A4%E5%92%8C%E6%8D%A2%E6%89%8B%E7%8E%87%E3%80%82%E9%80%90%E6%AE%B5%E8%A7%A3%E9%87%8A%E4%BB%A3%E7%A0%81%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82) |
| 像挑剔的基金经理一样拆解它 | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=%E6%89%AE%E6%BC%94%E4%B8%80%E4%BD%8D%E6%8C%91%E5%89%94%E7%9A%84%E9%87%8F%E5%8C%96%E5%AE%A1%E6%A0%B8%E5%91%98%E3%80%82%E9%92%88%E5%AF%B9%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fzh-CN%2Fstrategies%2Foptions-volatility%2Fvolatility-risk-premium.md%20%E4%B8%AD%E7%9A%84%E3%80%8C%E6%B3%A2%E5%8A%A8%E7%8E%87%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%EF%BC%88%E5%8D%96%E5%87%BA%E7%9C%8B%E8%B7%8C%E6%9C%9F%E6%9D%83%EF%BC%89%E3%80%8D%E7%AD%96%E7%95%A5%EF%BC%9A%E5%88%97%E5%87%BA%E5%9B%9E%E6%B5%8B%E7%BB%93%E6%9E%9C%E6%AF%94%E7%8E%B0%E5%AE%9E%E6%9B%B4%E5%A5%BD%E7%9C%8B%E7%9A%84%207%20%E4%B8%AA%E6%9C%80%E5%8F%AF%E8%83%BD%E5%8E%9F%E5%9B%A0%EF%BC%88%E6%9C%AA%E6%9D%A5%E5%87%BD%E6%95%B0%E3%80%81%E5%B9%B8%E5%AD%98%E8%80%85%E5%81%8F%E5%B7%AE%E3%80%81%E6%88%90%E6%9C%AC%E3%80%81%E5%AE%B9%E9%87%8F%E3%80%81%E6%95%B0%E6%8D%AE%E6%8C%96%E6%8E%98%E3%80%81%E5%B8%82%E5%9C%BA%E7%8E%AF%E5%A2%83%E5%8F%98%E5%8C%96%E3%80%81%E6%8B%A5%E6%8C%A4%E4%BA%A4%E6%98%93%EF%BC%89%EF%BC%8C%E5%B9%B6%E4%B8%BA%E6%AF%8F%E4%B8%80%E4%B8%AA%E7%BB%99%E5%87%BA%E5%85%B7%E4%BD%93%E7%9A%84%E6%A3%80%E9%AA%8C%E6%96%B9%E6%B3%95%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82) |
| 值得测试的研究变体 | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=%E7%BB%99%E6%88%91%E3%80%8C%E6%B3%A2%E5%8A%A8%E7%8E%87%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%EF%BC%88%E5%8D%96%E5%87%BA%E7%9C%8B%E8%B7%8C%E6%9C%9F%E6%9D%83%EF%BC%89%E3%80%8D%E7%AD%96%E7%95%A5%EF%BC%88https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fzh-CN%2Fstrategies%2Foptions-volatility%2Fvolatility-risk-premium.md%EF%BC%89%E7%9A%84%205%20%E4%B8%AA%E5%80%BC%E5%BE%97%E7%A0%94%E7%A9%B6%E7%9A%84%E5%8F%98%E4%BD%93%EF%BC%8C%E6%8C%89%E5%AE%83%E4%BB%AC%E7%A8%B3%E5%81%A5%E8%80%8C%E9%9D%9E%E8%BF%87%E6%8B%9F%E5%90%88%E7%9A%84%E5%8F%AF%E8%83%BD%E6%80%A7%E6%8E%92%E5%BA%8F%EF%BC%8C%E5%B9%B6%E8%AF%B4%E6%98%8E%E4%BB%80%E4%B9%88%E6%A0%B7%E7%9A%84%E7%BB%93%E6%9E%9C%E4%BC%9A%E8%AE%A9%E6%88%91%E5%90%A6%E5%AE%9A%E6%AF%8F%E4%B8%80%E4%B8%AA%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82) |

## 📘 背后的数学（hft.md 免费交互式 3D）

- [隐含波动率](https://hft.md/formulas/options/implied-volatility/)
- [Black–Scholes 看涨期权](https://hft.md/formulas/options/black-scholes-call/)
- [Vega](https://hft.md/formulas/options/vega/)
- [Theta](https://hft.md/formulas/options/theta/)
- [破产风险](https://hft.md/formulas/risk/risk-of-ruin/)
- [全部 94 个量化公式](https://hft.md/formulas/) · [完整 21 节课程](https://hft.md/learn/)

## 📄 原始研究

Carr, P. & Wu, L. (2009). *Variance Risk Premiums.* Review of Financial Studies, 22(3).

<sub>在 Google Scholar 或 SSRN 搜索标题可找到免费版本。也可以用 [strategy-from-paper 工作流](../../astra/workflows.md#2-论文--规则) 让 GPT-6.3 Astra 总结。</sub>

## 🔗 相关策略

[VIX 期货基差](vix-futures-basis.md) · [离散度交易](dispersion-trading.md)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。

---

<div align="center">

**[🗺️ 学习路线](../../learning-map/README.md)** · **[🏠 首页](../../../README.zh-CN.md)** · **[📈 策略](../README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../../strategies/options-volatility/volatility-risk-premium.md) · **简体中文** · [日本語](../../../ja/strategies/options-volatility/volatility-risk-premium.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
