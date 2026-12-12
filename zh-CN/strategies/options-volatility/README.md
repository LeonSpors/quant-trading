<sub>🌐 [English](../../../strategies/options-volatility/README.md) · **简体中文** · [日本語](../../../ja/strategies/options-volatility/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../../strategies/options-volatility/README.md)为准。

<sub>[策略](../README.md)</sub>

# 🎢 期权与波动率

收割波动率与相关性溢价。

| 策略 | 一句话 | 难度 | 代码 |
|---|---|---|---|
| [波动率风险溢价（卖出看跌期权）](volatility-risk-premium.md) | 期权的定价通常预期了比实际更大的波动；卖方赚取差额。 | 🟡 中级 | — |
| [VIX 期货基差](vix-futures-basis.md) | 交易 VIX 期货与现货 VIX 之间的差距。 | 🔴 高级 | — |
| [离散度交易](dispersion-trading.md) | 卖出指数波动率，买入个股波动率：押注相关性。 | 🔴 高级 | — |

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E6%AD%A3%E5%9C%A8%E5%AD%A6%E4%B9%A0%E9%87%8F%E5%8C%96%E4%BA%A4%E6%98%93%E3%80%82%E8%BF%99%E9%87%8C%E6%9C%89%E4%B8%80%E7%BB%84%E6%9C%9F%E6%9D%83%E4%B8%8E%E6%B3%A2%E5%8A%A8%E7%8E%87%E7%AD%96%E7%95%A5%EF%BC%9A%E6%B3%A2%E5%8A%A8%E7%8E%87%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%EF%BC%88%E5%8D%96%E5%87%BA%E7%9C%8B%E8%B7%8C%E6%9C%9F%E6%9D%83%EF%BC%89%E3%80%81VIX%20%E6%9C%9F%E8%B4%A7%E5%9F%BA%E5%B7%AE%E3%80%81%E7%A6%BB%E6%95%A3%E5%BA%A6%E4%BA%A4%E6%98%93%E3%80%82%E7%94%A8%E7%AE%80%E5%8D%95%E7%9A%84%E8%AF%9D%E8%A7%A3%E9%87%8A%E6%AF%8F%E4%B8%AA%E5%B1%9E%E4%BA%8E%E5%93%AA%E4%B8%80%E7%B1%BB%EF%BC%88%E5%8A%A8%E9%87%8F%E3%80%81%E4%BB%B7%E5%80%BC%E3%80%81%E5%A5%97%E6%81%AF%E3%80%81%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%E3%80%81%E5%A5%97%E5%88%A9%E3%80%81%E5%AD%A3%E8%8A%82%E6%80%A7%EF%BC%89%EF%BC%8C%E6%96%B0%E6%89%8B%E5%BA%94%E8%AF%A5%E5%85%88%E5%AD%A6%E5%93%AA%E4%B8%A4%E4%B8%AA%E4%BB%A5%E5%8F%8A%E5%8E%9F%E5%9B%A0%EF%BC%8C%E5%B9%B6%E7%BB%99%E6%88%91%E4%B8%80%E4%B8%AA%E4%B8%A4%E5%91%A8%E5%AD%A6%E4%B9%A0%E8%AE%A1%E5%88%92%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../../learning-map/README.md)** · **[🏠 首页](../../../README.zh-CN.md)** · **[📈 策略](../README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../../strategies/options-volatility/README.md) · **简体中文** · [日本語](../../../ja/strategies/options-volatility/README.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
