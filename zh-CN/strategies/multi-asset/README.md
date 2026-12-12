<sub>🌐 [English](../../../strategies/multi-asset/README.md) · **简体中文** · [日本語](../../../ja/strategies/multi-asset/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../../strategies/multi-asset/README.md)为准。

<sub>[策略](../README.md)</sub>

# 🌍 多资产

跨资产类别的配置、趋势与风险平衡。

| 策略 | 一句话 | 难度 | 代码 |
|---|---|---|---|
| [时间序列动量（趋势跟踪）](time-series-momentum.md) | 每个市场单独看：一直在涨就做多，一直在跌就做空。 | 🟢 入门 | ✅ |
| [趋势过滤资产配置（10 个月均线）](trend-filter-asset-allocation.md) | 只在资产价格高于 10 个月均线时持有它。 | 🟢 入门 | ✅ |
| [双动量](dual-momentum.md) | 在美股和全球股票中选更强的，而且它必须跑赢现金。 | 🟢 入门 | ✅ |
| [价值 + 动量无处不在](value-and-momentum-everywhere.md) | 在每个资产类别中结合便宜和趋势；二者相互对冲。 | 🟡 中级 | — |
| [风险平价](risk-parity.md) | 在资产类别之间平衡风险，而不是平衡金额。 | 🟢 入门 | ✅ |
| [波动率管理组合](volatility-targeting.md) | 市场疯狂时少冒险，平静时多冒险。 | 🟢 入门 | ✅ |
| [万圣节效应（「五月卖出」）](halloween-sell-in-may.md) | 股票的大部分收益出现在 11 月到 4 月。 | 🟢 入门 | — |

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E6%AD%A3%E5%9C%A8%E5%AD%A6%E4%B9%A0%E9%87%8F%E5%8C%96%E4%BA%A4%E6%98%93%E3%80%82%E8%BF%99%E9%87%8C%E6%9C%89%E4%B8%80%E7%BB%84%E5%A4%9A%E8%B5%84%E4%BA%A7%E7%AD%96%E7%95%A5%EF%BC%9A%E6%97%B6%E9%97%B4%E5%BA%8F%E5%88%97%E5%8A%A8%E9%87%8F%EF%BC%88%E8%B6%8B%E5%8A%BF%E8%B7%9F%E8%B8%AA%EF%BC%89%E3%80%81%E8%B6%8B%E5%8A%BF%E8%BF%87%E6%BB%A4%E8%B5%84%E4%BA%A7%E9%85%8D%E7%BD%AE%EF%BC%8810%20%E4%B8%AA%E6%9C%88%E5%9D%87%E7%BA%BF%EF%BC%89%E3%80%81%E5%8F%8C%E5%8A%A8%E9%87%8F%E3%80%81%E4%BB%B7%E5%80%BC%20%2B%20%E5%8A%A8%E9%87%8F%E6%97%A0%E5%A4%84%E4%B8%8D%E5%9C%A8%E3%80%81%E9%A3%8E%E9%99%A9%E5%B9%B3%E4%BB%B7%E3%80%81%E6%B3%A2%E5%8A%A8%E7%8E%87%E7%AE%A1%E7%90%86%E7%BB%84%E5%90%88%E3%80%81%E4%B8%87%E5%9C%A3%E8%8A%82%E6%95%88%E5%BA%94%EF%BC%88%E3%80%8C%E4%BA%94%E6%9C%88%E5%8D%96%E5%87%BA%E3%80%8D%EF%BC%89%E3%80%82%E7%94%A8%E7%AE%80%E5%8D%95%E7%9A%84%E8%AF%9D%E8%A7%A3%E9%87%8A%E6%AF%8F%E4%B8%AA%E5%B1%9E%E4%BA%8E%E5%93%AA%E4%B8%80%E7%B1%BB%EF%BC%88%E5%8A%A8%E9%87%8F%E3%80%81%E4%BB%B7%E5%80%BC%E3%80%81%E5%A5%97%E6%81%AF%E3%80%81%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%E3%80%81%E5%A5%97%E5%88%A9%E3%80%81%E5%AD%A3%E8%8A%82%E6%80%A7%EF%BC%89%EF%BC%8C%E6%96%B0%E6%89%8B%E5%BA%94%E8%AF%A5%E5%85%88%E5%AD%A6%E5%93%AA%E4%B8%A4%E4%B8%AA%E4%BB%A5%E5%8F%8A%E5%8E%9F%E5%9B%A0%EF%BC%8C%E5%B9%B6%E7%BB%99%E6%88%91%E4%B8%80%E4%B8%AA%E4%B8%A4%E5%91%A8%E5%AD%A6%E4%B9%A0%E8%AE%A1%E5%88%92%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../../learning-map/README.md)** · **[🏠 首页](../../../README.zh-CN.md)** · **[📈 策略](../README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../../strategies/multi-asset/README.md) · **简体中文** · [日本語](../../../ja/strategies/multi-asset/README.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
