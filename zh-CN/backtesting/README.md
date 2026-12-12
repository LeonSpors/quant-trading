<sub>🌐 [English](../../backtesting/README.md) · **简体中文** · [日本語](../../ja/backtesting/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../backtesting/README.md)为准。

# 🧯 不自欺的回测

回测是对「本来会发生什么」的模拟。它是量化交易中最有用、也最危险的工具：有用是因为它又快又便宜，危险是因为很容易做出一个看起来惊艳、实际毫无意义的回测。

| 页面 | 你会学到 |
|---|---|
| [⚠️ 12 个陷阱](pitfalls.md) | 回测说谎的所有常见方式，以及每一种的修正方法 |
| [📏 真正重要的指标](metrics.md) | 夏普、回撤、换手率、t 统计量，以及哪些可以忽略 |
| [✅ 上线前检查清单](checklist.md) | 相信结果之前的 25 项检查 |

## 三条黄金法则

1. **只使用当时能获得的信息。**第 *t* 天的信号在第 *t+1* 天交易。基本面数据从发布日起才能使用。指数成分股用*当时*的名单。
2. **支付真实的成本。**佣金、价差、滑点、融券费、资金费率。如果成本估计翻倍后优势就消失了，那你就没有优势。
3. **只在从未碰过的数据上测试一次。**保留样本外数据；只有策略定稿后才看它。

[`code/`](../code/README.md) 中的 13 个脚本默认都遵守这些规则：下一根K线成交、每笔交易都有成本，并同时打印全样本**和**最后 30% 未触碰样本外的统计。

## 让 GPT-6.3 Astra 当你的审核员

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%89%AE%E6%BC%94%E4%B8%80%E5%AE%B6%E9%87%8F%E5%8C%96%E5%9F%BA%E9%87%91%E7%9A%84%E9%A3%8E%E6%8E%A7%E8%B4%9F%E8%B4%A3%E4%BA%BA%EF%BC%8C%E5%AE%A1%E6%9F%A5%E4%B8%80%E4%BD%8D%E6%96%B0%E4%BA%BA%E7%9A%84%E5%9B%9E%E6%B5%8B%E3%80%82%E6%88%91%E4%BC%9A%E7%B2%98%E8%B4%B4%E4%BB%A3%E7%A0%81%E5%92%8C%E7%BB%93%E6%9E%9C%E3%80%82%E6%A3%80%E6%9F%A5%EF%BC%9A%E6%9C%AA%E6%9D%A5%E5%87%BD%E6%95%B0%E3%80%81%E5%B9%B8%E5%AD%98%E8%80%85%E5%81%8F%E5%B7%AE%E3%80%81%E4%B8%8D%E7%8E%B0%E5%AE%9E%E7%9A%84%E6%88%90%E4%BA%A4%E3%80%81%E7%BC%BA%E5%A4%B1%E6%88%96%E8%BF%87%E4%BD%8E%E7%9A%84%E6%88%90%E6%9C%AC%E3%80%81%E6%95%B0%E6%8D%AE%E7%AA%A5%E6%8E%A2%EF%BC%88%E8%AF%95%E4%BA%86%E5%A4%9A%E5%B0%91%E4%B8%AA%E5%8F%98%E4%BD%93%EF%BC%9F%EF%BC%89%E3%80%81%E6%A0%B7%E6%9C%AC%E8%BF%87%E7%9F%AD%E3%80%81%E5%AF%B9%E5%B8%82%E5%9C%BA%E4%BD%93%E5%88%B6%E7%9A%84%E4%BE%9D%E8%B5%96%E4%BB%A5%E5%8F%8A%E5%AE%B9%E9%87%8F%E3%80%82%E7%BB%99%E5%87%BA%E7%BB%93%E8%AE%BA%EF%BC%88%E9%80%9A%E8%BF%87%20%2F%20%E4%BF%AE%E6%94%B9%20%2F%20%E5%90%A6%E5%86%B3%EF%BC%89%EF%BC%8C%E4%BB%A5%E5%8F%8A%E6%8E%A5%E4%B8%8B%E6%9D%A5%E6%9C%80%E9%87%8D%E8%A6%81%E7%9A%84%203%20%E9%A1%B9%E6%A3%80%E9%AA%8C%E3%80%82%E7%AD%89%E6%88%91%E7%B2%98%E8%B4%B4%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)


它们如何配合使用，见 [GPT-6.3 Astra 工作流](../astra/workflows.md)。

## 学习背后的统计学

- [交易者的统计学](../foundations/statistics.md)：t 统计量、置信区间、多重检验
- hft.md：[第 07 课 · 置信区间](https://hft.md/learn/confidence-intervals/) · [第 09 课 · 偏差–方差](https://hft.md/learn/bias-variance/) · [夏普比率](https://hft.md/formulas/risk/sharpe-ratio/) · [最大回撤](https://hft.md/formulas/risk/max-drawdown/)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../backtesting/README.md) · **简体中文** · [日本語](../../ja/backtesting/README.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
