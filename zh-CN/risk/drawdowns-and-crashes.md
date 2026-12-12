<sub>🌐 [English](../../risk/drawdowns-and-crashes.md) · **简体中文** · [日本語](../../ja/risk/drawdowns-and-crashes.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../risk/drawdowns-and-crashes.md)为准。

<sub>[风险](README.md)</sub>

# 📉 回撤与崩盘

## 亏损的不对称性

| 亏损 | 回本所需涨幅 |
|---|---|
| −10% | +11% |
| −20% | +25% |
| −30% | +43% |
| −50% | +100% |
| −75% | +300% |
| −90% | +900% |

> 所需涨幅 = 1 / (1 − 亏损) − 1。📘 [亏损回本（3D）](https://hft.md/formulas/mental-math/loss-recovery/)

这就是为什么避免大亏比抓住大涨更重要。

## 每个系统化交易者都应该了解的崩盘

| 年份 | 事件 | 教训 |
|---|---|---|
| 1987 | 黑色星期一，标普单日 −20% | 厚尾是真实的；「投资组合保险」放大了抛售 |
| 1998 | LTCM 崩溃 | 杠杆 + 拥挤的收敛交易 + 相关性飙升 |
| 2007 | 量化地震（8 月） | 拥挤的统计套利组合同时去杠杆 |
| 2008 | 全球金融危机 | 套息交易和卖波动率爆仓；相关性 → 1 |
| 2009 | 动量崩盘 | 超跌股暴力反弹，重创空头一侧 |
| 2010 | 闪电崩盘 | 流动性可能在几分钟内消失 |
| 2018 | 波动率末日（2 月） | 做空 VIX 的产品一天内损失大部分价值 |
| 2020 | 新冠崩盘 | 史上最快的熊市；连债券都出现流动性紧张 |
| 2022 | 股债双杀；加密崩盘（Terra、FTX） | 60/40 和风险平价受损；加密中的对手方风险 |

## 专业人士如何保护自己

hft.md 的指南 **[顶级基金如何熬过崩盘](https://hft.md/crash/)** 把它分为五个层次：生存仓位、风险均衡的组合、趋势跟踪与波动率目标、用期权做尾部对冲，以及把它们全部结合起来，配有实时模型和 1987 年以来的每一次崩盘。

在本仓库中：
- **平衡：**[风险平价](../strategies/multi-asset/risk-parity.md)
- **适应：**[时间序列动量](../strategies/multi-asset/time-series-momentum.md)、[趋势过滤](../strategies/multi-asset/trend-filter-asset-allocation.md)、[波动率目标](../strategies/multi-asset/volatility-targeting.md)
- **仓位：**[仓位管理](position-sizing.md)、[凯利](kelly.md)

## 你的崩盘演习

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E5%AF%B9%E6%88%91%E7%9A%84%E7%BB%84%E5%90%88%E5%81%9A%E5%8E%8B%E5%8A%9B%E6%B5%8B%E8%AF%95%E3%80%82%E6%88%91%E4%BC%9A%E7%B2%98%E8%B4%B4%E6%8C%81%E4%BB%93%EF%BC%88%E4%BB%A3%E7%A0%81%E3%80%81%E6%9D%83%E9%87%8D%E3%80%81%E5%A4%9A%2F%E7%A9%BA%EF%BC%89%E3%80%82%E5%AF%B9%E4%BB%A5%E4%B8%8B%E6%AF%8F%E4%B8%AA%E5%8E%86%E5%8F%B2%E6%83%85%E6%99%AF%EF%BC%8C%E7%94%A8%E5%90%88%E7%90%86%E7%9A%84%E4%BB%A3%E7%90%86%E6%B3%A2%E5%8A%A8%E4%BC%B0%E7%AE%97%E7%9B%88%E4%BA%8F%EF%BC%9A1987%20%E5%B9%B4%2010%20%E6%9C%88%E3%80%812007%20%E5%B9%B4%208%20%E6%9C%88%E9%87%8F%E5%8C%96%E5%9C%B0%E9%9C%87%E3%80%812008%20%E5%B9%B4%209%E2%80%9310%20%E6%9C%88%E3%80%812018%20%E5%B9%B4%202%20%E6%9C%88%E6%B3%A2%E5%8A%A8%E7%8E%87%E6%9C%AB%E6%97%A5%E3%80%812020%20%E5%B9%B4%203%20%E6%9C%88%E6%96%B0%E5%86%A0%E3%80%812022%20%E5%B9%B4%E5%88%A9%E7%8E%87%E5%86%B2%E5%87%BB%E3%80%82%E7%BB%99%E5%87%BA%E4%B8%80%E5%BC%A0%E8%A1%A8%E3%80%81%E6%9C%80%E5%B7%AE%E6%83%85%E6%99%AF%EF%BC%8C%E4%BB%A5%E5%8F%8A%203%20%E4%B8%AA%E8%83%BD%E9%99%8D%E4%BD%8E%E6%9C%80%E5%A4%A7%E4%BA%8F%E6%8D%9F%E7%9A%84%E5%85%B7%E4%BD%93%E8%B0%83%E6%95%B4%E3%80%82%E7%AD%89%E6%88%91%E7%B2%98%E8%B4%B4%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../risk/drawdowns-and-crashes.md) · **简体中文** · [日本語](../../ja/risk/drawdowns-and-crashes.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
