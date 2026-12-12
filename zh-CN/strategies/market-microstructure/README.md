<sub>🌐 [English](../../../strategies/market-microstructure/README.md) · **简体中文** · [日本語](../../../ja/strategies/market-microstructure/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../../strategies/market-microstructure/README.md)为准。

<sub>[策略](../README.md)</sub>

# ⚡ 市场微观结构与高频

做市、订单流、执行与预测市场。

| 策略 | 一句话 | 难度 | 代码 |
|---|---|---|---|
| [做市（Avellaneda–Stoikov）](market-making.md) | 双边报价，赚取价差，管理库存。 | 🔴 高级 | — |
| [订单流 / 订单簿失衡](order-book-imbalance.md) | 盘口买方压力更大，往往预示价格上涨。 | 🔴 高级 | — |
| [最优执行（VWAP / 执行落差）](optimal-execution.md) | 如何买入大额仓位而不把价格推向对自己不利的方向。 | 🟡 中级 | — |
| [预测市场错误定价](prediction-market-mispricing.md) | 价格就是概率：当你的概率更准时交易。 | 🟡 中级 | — |

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E6%AD%A3%E5%9C%A8%E5%AD%A6%E4%B9%A0%E9%87%8F%E5%8C%96%E4%BA%A4%E6%98%93%E3%80%82%E8%BF%99%E9%87%8C%E6%9C%89%E4%B8%80%E7%BB%84%E5%B8%82%E5%9C%BA%E5%BE%AE%E8%A7%82%E7%BB%93%E6%9E%84%E4%B8%8E%E9%AB%98%E9%A2%91%E7%AD%96%E7%95%A5%EF%BC%9A%E5%81%9A%E5%B8%82%EF%BC%88Avellaneda%E2%80%93Stoikov%EF%BC%89%E3%80%81%E8%AE%A2%E5%8D%95%E6%B5%81%20%2F%20%E8%AE%A2%E5%8D%95%E7%B0%BF%E5%A4%B1%E8%A1%A1%E3%80%81%E6%9C%80%E4%BC%98%E6%89%A7%E8%A1%8C%EF%BC%88VWAP%20%2F%20%E6%89%A7%E8%A1%8C%E8%90%BD%E5%B7%AE%EF%BC%89%E3%80%81%E9%A2%84%E6%B5%8B%E5%B8%82%E5%9C%BA%E9%94%99%E8%AF%AF%E5%AE%9A%E4%BB%B7%E3%80%82%E7%94%A8%E7%AE%80%E5%8D%95%E7%9A%84%E8%AF%9D%E8%A7%A3%E9%87%8A%E6%AF%8F%E4%B8%AA%E5%B1%9E%E4%BA%8E%E5%93%AA%E4%B8%80%E7%B1%BB%EF%BC%88%E5%8A%A8%E9%87%8F%E3%80%81%E4%BB%B7%E5%80%BC%E3%80%81%E5%A5%97%E6%81%AF%E3%80%81%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%E3%80%81%E5%A5%97%E5%88%A9%E3%80%81%E5%AD%A3%E8%8A%82%E6%80%A7%EF%BC%89%EF%BC%8C%E6%96%B0%E6%89%8B%E5%BA%94%E8%AF%A5%E5%85%88%E5%AD%A6%E5%93%AA%E4%B8%A4%E4%B8%AA%E4%BB%A5%E5%8F%8A%E5%8E%9F%E5%9B%A0%EF%BC%8C%E5%B9%B6%E7%BB%99%E6%88%91%E4%B8%80%E4%B8%AA%E4%B8%A4%E5%91%A8%E5%AD%A6%E4%B9%A0%E8%AE%A1%E5%88%92%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../../learning-map/README.md)** · **[🏠 首页](../../../README.zh-CN.md)** · **[📈 策略](../README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../../strategies/market-microstructure/README.md) · **简体中文** · [日本語](../../../ja/strategies/market-microstructure/README.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
