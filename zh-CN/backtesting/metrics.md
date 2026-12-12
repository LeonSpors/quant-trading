<sub>🌐 [English](../../backtesting/metrics.md) · **简体中文** · [日本語](../../ja/backtesting/metrics.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../backtesting/metrics.md)为准。

<sub>[回测](README.md)</sub>

# 📏 真正重要的指标

| 指标 | 公式 / 含义 | 须知 | 学习 |
|---|---|---|---|
| **年化收益（CAGR）** | (期末 / 期初)^(1/年数) − 1 | 忽略了风险。永远不要单独使用 | [复利增长](https://hft.md/formulas/mental-math/compound-growth/) |
| **波动率** | 日收益标准差 × √252 | 默认的风险单位 | [波动率缩放](https://hft.md/formulas/time-series/volatility-scaling/) |
| **夏普比率** | 平均超额收益 / 波动率（年化） | 0.5 不错，1.0 很好，日频策略 > 2 值得怀疑 | [夏普](https://hft.md/formulas/risk/sharpe-ratio/) |
| **索提诺比率** | 类似夏普，但只用下行波动率 | 对偏态策略有用 | [索提诺](https://hft.md/formulas/risk/sortino-ratio/) |
| **t 统计量** | ≈ 夏普 × √年数 | < 2 = 很可能只是运气 | [t 统计量](https://hft.md/formulas/statistics/t-statistic/) |
| **最大回撤** | 从峰值到谷底的最大跌幅 | 问自己：我真的能拿得住吗？ | [最大回撤](https://hft.md/formulas/risk/max-drawdown/) |
| **水下时间** | 低于前高的最长时间 | 在情绪上往往比深度更重要 | — |
| **卡玛比率** | 年化收益 ÷ 最大回撤幅度 | 每单位痛苦的收益 | — |
| **换手率** | 每年权重变化绝对值之和 | 决定成本。10 倍换手 × 10 个基点 = 每年 1% | — |
| **胜率与盈亏比** | 盈利交易占比、平均盈利 / 平均亏损 | 单独看没有意义；合起来看期望 | [盈亏平衡胜率](https://hft.md/formulas/mental-math/breakeven-win-rate/) |
| **贝塔 / 阿尔法** | 对市场回归 | 是能力，还是只是市场暴露？ | [贝塔](https://hft.md/formulas/risk/beta/) · [CAPM](https://hft.md/formulas/risk/capm/) |
| **VaR / 预期损失** | 95/99% 尾部的损失；超出部分的平均损失 | 对厚尾来说 ES 更好 | [VaR](https://hft.md/formulas/risk/value-at-risk/) · [ES](https://hft.md/formulas/risk/expected-shortfall/) |
| **偏度** | 收益的不对称性 | 负偏 = 小赚多次，罕见大亏（卖波动率、套息） | — |

## 如何阅读结果表

[`code/`](../code/README.md) 中的脚本会打印这样一张表（数字仅为示例）：

```
                                 years  CAGR %  Vol %  Sharpe  t-stat  MaxDD %  Hit rate %
strategy (net, full)              20.7    7.96  14.22    0.61    2.77   -37.40        51.0
strategy (net, last 30%)           6.2    9.48  14.23    0.71    1.76   -27.00        53.2
strategy (gross, full)            20.7    8.41  14.22    0.64    2.92   -36.90        51.0
benchmark (full)                  20.7    6.10  18.90    0.40    1.82   -55.20        52.4
```

要问的问题：
1. **净值（net）**是否比**毛收益（gross）**差很多？→ 对成本敏感。
2. **样本外（last 30%）**是否和全样本相似？→ 如果差很多，很可能过拟合。
3. **t 统计量**是否高于 2（最好 3）？→ 否则可能是运气。
4. **回撤**是你在情绪上和财务上都扛得住的吗？
5. 它是否在夏普上（而不只是年化收益）跑赢**基准**？

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E4%BC%9A%E7%B2%98%E8%B4%B4%E4%B8%80%E5%BC%A0%E5%9B%9E%E6%B5%8B%E7%BB%93%E6%9E%9C%E8%A1%A8%EF%BC%8C%E5%8C%85%E6%8B%AC%E5%85%A8%E6%A0%B7%E6%9C%AC%E3%80%8130%25%20%E6%A0%B7%E6%9C%AC%E5%A4%96%E3%80%81%E6%AF%9B%E6%94%B6%E7%9B%8A%E5%92%8C%E5%9F%BA%E5%87%86%E7%9A%84%E5%B9%B4%E5%8C%96%E6%94%B6%E7%9B%8A%E3%80%81%E6%B3%A2%E5%8A%A8%E7%8E%87%E3%80%81%E5%A4%8F%E6%99%AE%E3%80%81t%20%E7%BB%9F%E8%AE%A1%E9%87%8F%E3%80%81%E6%9C%80%E5%A4%A7%E5%9B%9E%E6%92%A4%E5%92%8C%E8%83%9C%E7%8E%87%E3%80%82%E5%83%8F%E6%8A%95%E8%B5%84%E7%BB%84%E5%90%88%E7%BB%8F%E7%90%86%E4%B8%80%E6%A0%B7%E8%A7%A3%E8%AF%BB%EF%BC%9A%E5%AE%83%E5%AF%B9%E6%88%90%E6%9C%AC%E6%95%8F%E6%84%9F%E5%90%97%EF%BC%9F%E8%BF%87%E6%8B%9F%E5%90%88%E4%BA%86%E5%90%97%EF%BC%9F%E7%BB%9F%E8%AE%A1%E4%B8%8A%E6%9C%89%E6%84%8F%E4%B9%89%E5%90%97%EF%BC%9F%E6%89%9B%E5%BE%97%E4%BD%8F%E5%90%97%EF%BC%9F%E6%AF%94%E5%9F%BA%E5%87%86%E6%9B%B4%E5%A5%BD%E5%90%97%EF%BC%9F%E6%9C%80%E5%90%8E%E7%BB%99%E5%87%BA%E4%B8%80%E5%8F%A5%E8%AF%9D%E7%BB%93%E8%AE%BA%E3%80%82%E7%AD%89%E6%88%91%E7%B2%98%E8%B4%B4%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../backtesting/metrics.md) · **简体中文** · [日本語](../../ja/backtesting/metrics.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
