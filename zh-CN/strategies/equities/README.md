<sub>🌐 [English](../../../strategies/equities/README.md) · **简体中文** · [日本語](../../../ja/strategies/equities/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../../strategies/equities/README.md)为准。

<sub>[策略](../README.md)</sub>

# 📊 股票

选股与股票市场策略。

| 策略 | 一句话 | 难度 | 代码 |
|---|---|---|---|
| [横截面动量](cross-sectional-momentum.md) | 买入近期赢家，卖出近期输家。 | 🟢 入门 | ✅ |
| [短期反转](short-term-reversal.md) | 上周的输家会反弹，上周的赢家会回吐。 | 🟡 中级 | ✅ |
| [价值（账面市值比）](value-book-to-market.md) | 长期来看，便宜的股票历史上跑赢昂贵的股票。 | 🟢 入门 | — |
| [规模（小盘股溢价）](size-small-caps.md) | 小公司历史上赚得更多，但有前提条件。 | 🟢 入门 | — |
| [低波动异象](low-volatility.md) | 平淡安静的股票，收益和疯狂的股票差不多，风险却更低。 | 🟢 入门 | ✅ |
| [押注低贝塔（BAB）](betting-against-beta.md) | 加杠杆做多低贝塔股票，做空高贝塔股票。 | 🔴 高级 | ✅ |
| [质量 / 毛利率](quality-profitability.md) | 盈利强、稳定、财务稳健的公司表现更好。 | 🟡 中级 | — |
| [Piotroski F 分数](piotroski-f-score.md) | 用 9 分会计检查清单，把真正的便宜股和价值陷阱分开。 | 🟢 入门 | — |
| [应计异象](accrual-anomaly.md) | 有现金支撑的利润，胜过由会计应计构成的利润。 | 🟡 中级 | — |
| [资产增长效应](asset-growth.md) | 资产负债表扩张过快的公司，后来往往令人失望。 | 🟡 中级 | — |
| [52 周新高动量](52-week-high.md) | 接近 52 周高点的股票会继续向上漂移。 | 🟢 入门 | — |
| [财报公布后漂移（PEAD）](post-earnings-drift.md) | 财报大幅超预期之后，价格会朝同一方向持续漂移数周。 | 🟡 中级 | — |
| [财报公告溢价](earnings-announcement-premium.md) | 股票在公布财报的那几周里，收益异常地高。 | 🟡 中级 | — |
| [残差动量](residual-momentum.md) | 剔除市场和因子噪声后的动量，崩盘更少。 | 🔴 高级 | — |
| [行业 / 板块动量](industry-momentum.md) | 轮动到正在领涨的板块。 | 🟢 入门 | ✅ |
| [月末效应](turn-of-the-month.md) | 股市的大部分收益集中在月末前后。 | 🟢 入门 | ✅ |
| [隔夜收益与日内收益](overnight-vs-intraday.md) | 股票收益到底来自一天中的哪个时段？ | 🟡 中级 | ✅ |
| [配对交易](pairs-trading.md) | 两兄弟走散时，押注它们会重新走到一起。 | 🟢 入门 | ✅ |
| [PCA 统计套利](pca-statistical-arbitrage.md) | 对冲掉市场的隐藏因子，交易剩下的部分。 | 🔴 高级 | — |
| [空头头寸信号](short-interest.md) | 被大量做空的股票往往跑输；很少被做空的表现不错。 | 🟡 中级 | — |

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E6%AD%A3%E5%9C%A8%E5%AD%A6%E4%B9%A0%E9%87%8F%E5%8C%96%E4%BA%A4%E6%98%93%E3%80%82%E8%BF%99%E9%87%8C%E6%9C%89%E4%B8%80%E7%BB%84%E8%82%A1%E7%A5%A8%E7%AD%96%E7%95%A5%EF%BC%9A%E6%A8%AA%E6%88%AA%E9%9D%A2%E5%8A%A8%E9%87%8F%E3%80%81%E7%9F%AD%E6%9C%9F%E5%8F%8D%E8%BD%AC%E3%80%81%E4%BB%B7%E5%80%BC%EF%BC%88%E8%B4%A6%E9%9D%A2%E5%B8%82%E5%80%BC%E6%AF%94%EF%BC%89%E3%80%81%E8%A7%84%E6%A8%A1%EF%BC%88%E5%B0%8F%E7%9B%98%E8%82%A1%E6%BA%A2%E4%BB%B7%EF%BC%89%E3%80%81%E4%BD%8E%E6%B3%A2%E5%8A%A8%E5%BC%82%E8%B1%A1%E3%80%81%E6%8A%BC%E6%B3%A8%E4%BD%8E%E8%B4%9D%E5%A1%94%EF%BC%88BAB%EF%BC%89%E3%80%81%E8%B4%A8%E9%87%8F%20%2F%20%E6%AF%9B%E5%88%A9%E7%8E%87%E3%80%81Piotroski%20F%20%E5%88%86%E6%95%B0%E3%80%81%E5%BA%94%E8%AE%A1%E5%BC%82%E8%B1%A1%E3%80%81%E8%B5%84%E4%BA%A7%E5%A2%9E%E9%95%BF%E6%95%88%E5%BA%94%E3%80%8152%20%E5%91%A8%E6%96%B0%E9%AB%98%E5%8A%A8%E9%87%8F%E3%80%81%E8%B4%A2%E6%8A%A5%E5%85%AC%E5%B8%83%E5%90%8E%E6%BC%82%E7%A7%BB%EF%BC%88PEAD%EF%BC%89%E3%80%81%E8%B4%A2%E6%8A%A5%E5%85%AC%E5%91%8A%E6%BA%A2%E4%BB%B7%E3%80%81%E6%AE%8B%E5%B7%AE%E5%8A%A8%E9%87%8F%E3%80%81%E8%A1%8C%E4%B8%9A%20%2F%20%E6%9D%BF%E5%9D%97%E5%8A%A8%E9%87%8F%E3%80%81%E6%9C%88%E6%9C%AB%E6%95%88%E5%BA%94%E3%80%81%E9%9A%94%E5%A4%9C%E6%94%B6%E7%9B%8A%E4%B8%8E%E6%97%A5%E5%86%85%E6%94%B6%E7%9B%8A%E3%80%81%E9%85%8D%E5%AF%B9%E4%BA%A4%E6%98%93%E3%80%81PCA%20%E7%BB%9F%E8%AE%A1%E5%A5%97%E5%88%A9%E3%80%81%E7%A9%BA%E5%A4%B4%E5%A4%B4%E5%AF%B8%E4%BF%A1%E5%8F%B7%E3%80%82%E7%94%A8%E7%AE%80%E5%8D%95%E7%9A%84%E8%AF%9D%E8%A7%A3%E9%87%8A%E6%AF%8F%E4%B8%AA%E5%B1%9E%E4%BA%8E%E5%93%AA%E4%B8%80%E7%B1%BB%EF%BC%88%E5%8A%A8%E9%87%8F%E3%80%81%E4%BB%B7%E5%80%BC%E3%80%81%E5%A5%97%E6%81%AF%E3%80%81%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%E3%80%81%E5%A5%97%E5%88%A9%E3%80%81%E5%AD%A3%E8%8A%82%E6%80%A7%EF%BC%89%EF%BC%8C%E6%96%B0%E6%89%8B%E5%BA%94%E8%AF%A5%E5%85%88%E5%AD%A6%E5%93%AA%E4%B8%A4%E4%B8%AA%E4%BB%A5%E5%8F%8A%E5%8E%9F%E5%9B%A0%EF%BC%8C%E5%B9%B6%E7%BB%99%E6%88%91%E4%B8%80%E4%B8%AA%E4%B8%A4%E5%91%A8%E5%AD%A6%E4%B9%A0%E8%AE%A1%E5%88%92%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../../learning-map/README.md)** · **[🏠 首页](../../../README.zh-CN.md)** · **[📈 策略](../README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../../strategies/equities/README.md) · **简体中文** · [日本語](../../../ja/strategies/equities/README.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
