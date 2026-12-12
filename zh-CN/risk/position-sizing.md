<sub>🌐 [English](../../risk/position-sizing.md) · **简体中文** · [日本語](../../ja/risk/position-sizing.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../risk/position-sizing.md)为准。

<sub>[风险](README.md)</sub>

# 📐 仓位管理

两个使用相同信号的交易者，仅仅因为仓位不同，结果就可能完全不同。

## 1. 固定比例（每笔风险）

每笔交易拿权益的固定百分比去冒险，以止损被触发时的亏损来衡量。

> **仓位 =（权益 × 风险 %）/（入场价 − 止损价）**

例子：20,000 美元账户，1% 风险 = 200 美元。50 美元买入，止损 46 美元 → 每股风险 4 美元 → **50 股**。

系统化策略常见的风险比例：每笔 0.25–1%。

## 2. 波动率仓位（单个仓位的风险平价）

让每个仓位的预期波动率相同，而不是金额相同。

> **权重 = 目标波动率 / 资产波动率**

例子：每个仓位目标年化 10% 波动率。债券波动 6% → 权重 1.67（需要杠杆）或上限设为 1；比特币波动 60% → 权重 0.17。[时间序列动量](../strategies/multi-asset/time-series-momentum.md)和[风险平价](../strategies/multi-asset/risk-parity.md)就是这样确定仓位的。

📘 [EWMA 波动率](https://hft.md/formulas/time-series/ewma-volatility/) · [波动率缩放](https://hft.md/formulas/time-series/volatility-scaling/)

## 3. 基于 ATR 的止损与仓位

平均真实波幅（ATR）衡量包括跳空在内的典型日内波动。把止损设在 k × ATR（例如 2 ATR），再用固定比例公式计算仓位，在波动大的市场中会自动缩小仓位。

## 4. 对整个组合做波动率目标

调整整个组合，使其估计波动率保持在目标附近（例如 10–15%）。见[波动率管理组合](../strategies/multi-asset/volatility-targeting.md)，并运行 `python code/strategies/volatility_targeting.py`。

## 5. 凯利（以及为什么不该用全凯利）

数学上增长最优的仓位，但对回撤极其残酷，并且对优势估计的误差非常敏感。阅读[凯利页面](kelly.md)。

## 组合层面的限制

| 限制 | 合理的起点 |
|---|---|
| 每笔最大风险 | 权益的 0.5–1% |
| 每日最大亏损 | 2–3% → 当天停止交易 |
| 单一仓位上限 | 权益的 10–20%（不加杠杆） |
| 总杠杆上限 | 实盘满一年之前 1–2 倍 |
| 触发复盘的最大回撤 | 15–20% → 停下、复盘、调整仓位 |

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E7%94%A8%20Python%20%E5%86%99%E4%B8%80%E4%B8%AA%E4%BB%93%E4%BD%8D%E8%AE%A1%E7%AE%97%E5%99%A8%EF%BC%9A%E8%BE%93%E5%85%A5%E6%9D%83%E7%9B%8A%E3%80%81%E9%A3%8E%E9%99%A9%E7%99%BE%E5%88%86%E6%AF%94%E3%80%81%E5%85%A5%E5%9C%BA%E4%BB%B7%E3%80%81%E6%AD%A2%E6%8D%9F%E4%BB%B7%EF%BC%8C%E4%BB%A5%E5%8F%8A%E5%8F%AF%E9%80%89%E7%9A%84%20ATR%20%E5%92%8C%E7%9B%AE%E6%A0%87%E6%B3%A2%E5%8A%A8%E7%8E%87%EF%BC%8C%E5%B9%B6%E6%8E%92%E6%89%93%E5%8D%B0%E5%9B%BA%E5%AE%9A%E6%AF%94%E4%BE%8B%E3%80%81ATR%20%E6%AD%A2%E6%8D%9F%E3%80%81%E6%B3%A2%E5%8A%A8%E7%8E%87%E7%9B%AE%E6%A0%87%E5%92%8C%E5%8D%8A%E5%87%AF%E5%88%A9%E5%9B%9B%E7%A7%8D%E6%96%B9%E6%B3%95%E7%9A%84%E4%BB%93%E4%BD%8D%EF%BC%8C%E4%BB%A5%E5%8F%8A%E6%AF%8F%E7%A7%8D%E6%96%B9%E6%B3%95%E5%9C%A8%E6%AD%A2%E6%8D%9F%E6%97%B6%E7%9A%84%E7%BE%8E%E5%85%83%E4%BA%8F%E6%8D%9F%E3%80%82%E5%8A%A0%E4%B8%8A%E8%BE%93%E5%85%A5%E6%A0%A1%E9%AA%8C%E5%92%8C%E6%B8%85%E6%99%B0%E7%9A%84%E6%B3%A8%E9%87%8A%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../risk/position-sizing.md) · **简体中文** · [日本語](../../ja/risk/position-sizing.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
