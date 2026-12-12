<sub>🌐 [English](../../risk/kelly.md) · **简体中文** · [日本語](../../ja/risk/kelly.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../risk/kelly.md)为准。

<sub>[风险](README.md)</sub>

# 🎯 凯利公式

当你有优势时，应该拿多少本金去下注？太少增长慢，太多即使有优势也会破产。凯利就是让长期增长最大化的那个规模。

## 公式

对于一个以概率 p 赢得 b 倍本金、以概率 q = 1 − p 输掉本金的赌注：

> **f\* = p − q / b**

对于平均超额收益为 μ、波动率为 σ 的连续收益：

> **f\* ≈ μ / σ²**（基于夏普的增长最优组合版本：杠杆 ≈ 夏普 / σ）

## 例子

胜率 55%，赔率 1:1（b = 1）→ f\* = 0.55 − 0.45 / 1 = **每次下注本金的 10%**。

超额收益 8%、波动率 16% 的策略 → f\* ≈ 0.08 / 0.16² = **3.1 倍杠杆**。这个数字正好说明了为什么全凯利很危险。

## 为什么实践者用半凯利（或更少）

- **你对优势的估计是错的。**高估优势会让凯利过度下注，后果可能是灾难性的。下注不足只损失一点增长。
- **回撤巨大。**在全凯利下，你的本金某个时候被腰斩的概率大约是 50%。
- **半凯利**保留了约 75% 的增长率，回撤却小得多。

| 凯利比例 | 增长率（相对全凯利） | 波动率（相对全凯利） |
|---|---|---|
| 0.25 | 约 44% | 25% |
| 0.5 | 约 75% | 50% |
| 1.0 | 100% | 100% |
| 2.0 | **0%**（增长消失） | 200% |

下注**两倍**凯利，长期增长为零；超过这个比例，即使有正优势也必然破产。

📘 交互式：[第 20 课 · 凯利公式（3D）](https://hft.md/learn/kelly/) · [凯利公式](https://hft.md/formulas/risk/kelly-criterion/) · [破产风险](https://hft.md/formulas/risk/risk-of-ruin/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E7%94%A8%20Python%20%E5%B8%AE%E6%88%91%E6%A8%A1%E6%8B%9F%E5%87%AF%E5%88%A9%E5%85%AC%E5%BC%8F%EF%BC%9A%E4%B8%80%E4%B8%AA%E8%83%9C%E7%8E%87%2055%25%E3%80%81%E8%B5%94%E7%8E%87%201%3A1%20%E7%9A%84%E8%B5%8C%E6%B3%A8%EF%BC%8C%E4%B8%8B%E6%B3%A8%201%2C000%20%E6%AC%A1%EF%BC%8C%E6%A8%A1%E6%8B%9F%202%2C000%20%E6%9D%A1%E8%B7%AF%E5%BE%84%EF%BC%8C%E6%AF%94%E8%BE%83%200.25%20%E5%80%8D%E3%80%810.5%20%E5%80%8D%E3%80%811%20%E5%80%8D%E5%92%8C%202%20%E5%80%8D%E5%87%AF%E5%88%A9%E7%9A%84%E4%B8%8B%E6%B3%A8%E6%AF%94%E4%BE%8B%E3%80%82%E7%94%BB%E5%87%BA%E8%B4%A2%E5%AF%8C%E7%9A%84%E4%B8%AD%E4%BD%8D%E6%95%B0%E5%92%8C%E7%AC%AC%205%20%E7%99%BE%E5%88%86%E4%BD%8D%EF%BC%8C%E6%8A%A5%E5%91%8A%E6%AF%8F%E7%A7%8D%E6%AF%94%E4%BE%8B%E5%87%BA%E7%8E%B0%2050%25%20%E5%9B%9E%E6%92%A4%E7%9A%84%E6%A6%82%E7%8E%87%EF%BC%8C%E5%B9%B6%E7%94%A8%E9%80%9A%E4%BF%97%E8%AF%AD%E8%A8%80%E8%A7%A3%E9%87%8A%E7%BB%93%E6%9E%9C%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

## 它出现在哪里

- [预测市场](../onchain/prediction-markets.md)中的仓位（根据你的概率优势使用分数凯利）
- [风险平价](../strategies/multi-asset/risk-parity.md)中的杠杆决策
- 面试经典题：见 [hft.md 题库](https://hft.md/questions/)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../risk/kelly.md) · **简体中文** · [日本語](../../ja/risk/kelly.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
