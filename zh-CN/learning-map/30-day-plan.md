<sub>🌐 [English](../../learning-map/30-day-plan.md) · **简体中文** · [日本語](../../ja/learning-map/30-day-plan.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../learning-map/30-day-plan.md)为准。

# 📅 30 天计划

每天专注一小时。每一天都有**一件要读或要看的事**、**一件要动手做的事**，通常还有**一个 GPT-6.3 Astra 按钮**帮你学得更快。完成后打勾（fork 仓库并编辑本文件，或复制到你的笔记里）。

> [!NOTE]
> 进度落后了？直接跳过去。保持节奏比完美更重要。完整参考见[学习路线](README.md)。

## 第 1 周 · 概率直觉

- [ ] **第 1 天**：阅读[第 0 阶段](README.md#第-0-阶段--入门第-1-天)。用一段话写下你为什么想学这个。
- [ ] **第 2 天**：hft.md 上的[贝叶斯定理](https://hft.md/learn/bayes/)。做一下 [hft.md 首页](https://hft.md)上的「猜一猜」谜题。
- [ ] **第 3 天**：[期望值](https://hft.md/learn/expectation/)。[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=%E7%BB%99%E6%88%91%205%20%E9%81%93%E5%B8%A6%E4%BA%A4%E6%98%93%E5%91%B3%E9%81%93%E3%80%81%E5%8C%85%E5%90%AB%E6%88%90%E6%9C%AC%E7%9A%84%E6%9C%9F%E6%9C%9B%E5%80%BC%E9%A2%98%E7%9B%AE%EF%BC%8C%E4%B8%80%E6%AC%A1%E4%B8%80%E9%81%93%EF%BC%8C%E6%AF%8F%E6%AC%A1%E7%AD%89%E6%88%91%E5%9B%9E%E7%AD%94%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)
- [ ] **第 4 天**：[方差](https://hft.md/learn/variance/)以及[为什么波动率随 √t 增长](https://hft.md/formulas/time-series/volatility-scaling/)。
- [ ] **第 5 天**：[分布](https://hft.md/learn/distributions/)。阅读[厚尾](../foundations/probability.md#分布与厚尾)。
- [ ] **第 6 天**：[相关性](https://hft.md/learn/correlation/)。阅读[分散化](https://hft.md/formulas/risk/diversification/)。
- [ ] **第 7 天**：复习。[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=%E7%94%A8%2010%20%E9%81%93%E6%B7%B7%E5%90%88%E9%A2%98%E8%80%83%E6%88%91%EF%BC%9A%E8%B4%9D%E5%8F%B6%E6%96%AF%E3%80%81%E6%9C%9F%E6%9C%9B%E5%80%BC%E3%80%81%E6%96%B9%E5%B7%AE%E3%80%81%E5%88%86%E5%B8%83%E5%92%8C%E4%BA%A4%E6%98%93%E4%B8%AD%E7%9A%84%E7%9B%B8%E5%85%B3%E6%80%A7%E3%80%82%E4%B8%80%E6%AC%A1%E4%B8%80%E9%81%93%E5%B9%B6%E8%AE%A1%E5%88%86%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

## 第 2 周 · 统计与 Python

- [ ] **第 8 天**：安装 Python 并运行你的第一个脚本：[code/README.md](../code/README.md)。
- [ ] **第 9 天**：[大数定律与中心极限定理](https://hft.md/learn/lln-clt/)。为什么一个幸运的年份什么也证明不了。
- [ ] **第 10 天**：[置信区间](https://hft.md/learn/confidence-intervals/) + [t 统计量](https://hft.md/formulas/statistics/t-statistic/)。
- [ ] **第 11 天**：[回归](https://hft.md/learn/regression/)。用 Python 计算一只股票的贝塔。
- [ ] **第 12 天**：数据日：[数据源](../tools/data-sources.md)。下载 SPY、TLT、GLD；计算收益、波动率、相关性、回撤。
- [ ] **第 13 天**：[时间序列基础](../foundations/time-series.md)：自相关、均值回归、波动率聚集。
- [ ] **第 14 天**：复习和休息。浏览[术语表](../glossary.md)。

## 第 3 周 · 策略

- [ ] **第 15 天**：[策略家族](../strategies/README.md#策略家族一览)。每笔交易的对手方是谁？
- [ ] **第 16 天**：[时间序列动量](../strategies/multi-asset/time-series-momentum.md)。运行 `python code/strategies/time_series_momentum.py`。
- [ ] **第 17 天**：[横截面动量](../strategies/equities/cross-sectional-momentum.md)。运行它的脚本。
- [ ] **第 18 天**：[价值](../strategies/equities/value-book-to-market.md) + [质量](../strategies/equities/quality-profitability.md)。
- [ ] **第 19 天**：[低波动](../strategies/equities/low-volatility.md)。运行它的脚本；比较夏普，而不是年化收益。
- [ ] **第 20 天**：[外汇套息](../strategies/currencies/fx-carry.md) + [波动率风险溢价](../strategies/options-volatility/volatility-risk-premium.md)：「卖保险」。
- [ ] **第 21 天**：[配对交易](../strategies/equities/pairs-trading.md)。用你选的两个代码运行它。

## 第 4 周 · 回测、风险、GPT-6.3 Astra

- [ ] **第 22 天**：[12 个回测陷阱](../backtesting/pitfalls.md)。
- [ ] **第 23 天**：[真正重要的指标](../backtesting/metrics.md)。用 `--synthetic` 运行任一策略。它在噪声上「有效」吗？
- [ ] **第 24 天**：[上线前检查清单](../backtesting/checklist.md)。把它应用到一个脚本上。
- [ ] **第 25 天**：[仓位管理](../risk/position-sizing.md) + [凯利](../risk/kelly.md) + [hft.md 凯利课程](https://hft.md/learn/kelly/)。
- [ ] **第 26 天**：[回撤与崩盘](../risk/drawdowns-and-crashes.md) + [hft.md 崩盘指南](https://hft.md/crash/)。
- [ ] **第 27 天**：[配置 GPT-6.3 Astra](../astra/getting-started.md)。在 GPT-6.3 Astra 中打开本仓库，试试 `/learn`。
- [ ] **第 28 天**：[工作流：想法 → 规格 → 回测](../astra/workflows.md)。为你自己的想法写规格。
- [ ] **第 29 天**：用样本外数据回测你的想法。请审核员把关：[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=%E6%89%AE%E6%BC%94%E4%B8%80%E4%BD%8D%E4%B8%8D%E7%95%99%E6%83%85%E9%9D%A2%E7%9A%84%E9%87%8F%E5%8C%96%E5%AE%A1%E6%A0%B8%E5%91%98%E3%80%82%E6%88%91%E4%BC%9A%E7%B2%98%E8%B4%B4%E5%9B%9E%E6%B5%8B%E4%BB%A3%E7%A0%81%E5%92%8C%E7%BB%93%E6%9E%9C%EF%BC%9B%E7%BB%99%E5%87%BA%E9%80%9A%E8%BF%87%2F%E4%BF%AE%E6%94%B9%2F%E5%90%A6%E5%86%B3%E5%8F%8A%E7%90%86%E7%94%B1%EF%BC%8C%E4%BB%A5%E5%8F%8A%E6%8E%A5%E4%B8%8B%E6%9D%A5%E8%A6%81%E5%81%9A%E7%9A%84%203%20%E9%A1%B9%E6%A3%80%E9%AA%8C%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)
- [ ] **第 30 天**：写下你的模拟交易规则：每日最大亏损、退出标准、什么能证明你错了。🎉

**完成了？**在 𝕏 上发布你第 30 天的回测图，并标记 **[@MAXdeg0](https://x.com/MAXdeg0)**。好作品我会转发。

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../learning-map/30-day-plan.md) · **简体中文** · [日本語](../../ja/learning-map/30-day-plan.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
