<sub>🌐 [English](../../foundations/README.md) · **简体中文** · [日本語](../../ja/foundations/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../foundations/README.md)为准。

# 🧮 基础知识

本仓库每个策略背后的数学，为交易者而不是数学家讲解。每一页都给你**直觉**、**最重要的那个公式**、**交易者为什么关心**、**[hft.md](https://hft.md) 上的交互式 3D 版本**链接，以及一个用来练习的 **Ask GPT-6.3 Astra** 按钮。

| 页面 | 内容 | 交互式 |
|---|---|---|
| [🎲 概率](probability.md) | 贝叶斯、期望值、方差、厚尾、相关性 | [hft.md 第 1–5 课](https://hft.md/learn/) |
| [📊 统计](statistics.md) | 大数定律与中心极限定理、置信区间、t 统计量、回归、多重检验 | [第 6–7、10 课](https://hft.md/learn/) |
| [⏱️ 时间序列](time-series.md) | 收益率、自相关、均值回归、波动率聚集、GARCH | [时间序列公式](https://hft.md/formulas/time-series/) |
| [🤖 机器学习](machine-learning.md) | 过拟合、偏差–方差、正则化、PCA、正确的验证 | [第 8–12 课](https://hft.md/learn/) |
| [🎢 期权数学](options-math.md) | 收益结构、Black–Scholes、希腊字母、隐含波动率 | [期权公式](https://hft.md/formulas/options/) |

> [!TIP]
> 更喜欢读书？hft.md 的 **[量化书架](https://hft.md/quant-books/)** 按阅读路线排列了 216 本数学与量化书籍。你甚至可以用一个链接把整个书架交给 GPT-6.3 Astra：**[hft.md/books/llms](https://hft.md/books/llms/)**。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E6%83%B3%E5%AD%A6%E4%B9%A0%E9%87%8F%E5%8C%96%E4%BA%A4%E6%98%93%E6%89%80%E9%9C%80%E7%9A%84%E6%95%B0%E5%AD%A6%E3%80%82%E8%AF%B7%E4%B8%80%E6%AC%A1%E4%B8%80%E4%B8%AA%E5%9C%B0%E9%97%AE%E6%88%91%205%20%E4%B8%AA%E8%AF%8A%E6%96%AD%E9%97%AE%E9%A2%98%EF%BC%8C%E6%B6%B5%E7%9B%96%E4%BB%A3%E6%95%B0%E3%80%81%E6%A6%82%E7%8E%87%E3%80%81%E7%BB%9F%E8%AE%A1%E3%80%81%E7%BA%BF%E6%80%A7%E4%BB%A3%E6%95%B0%E5%92%8C%E5%BE%AE%E7%A7%AF%E5%88%86%E3%80%82%E6%A0%B9%E6%8D%AE%E6%88%91%E7%9A%84%E5%9B%9E%E7%AD%94%EF%BC%8C%E5%87%86%E7%A1%AE%E5%91%8A%E8%AF%89%E6%88%91%E5%93%AA%E4%BA%9B%E4%B8%BB%E9%A2%98%E5%8F%AF%E4%BB%A5%E8%B7%B3%E8%BF%87%E3%80%81%E5%93%AA%E4%BA%9B%E5%BF%85%E9%A1%BB%E5%85%88%E5%AD%A6%EF%BC%8C%E5%B9%B6%E7%BB%99%E5%87%BA%E4%B8%80%E4%B8%AA%203%20%E5%91%A8%E8%AE%A1%E5%88%92%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

## 速查表

| 概念 | 公式 | 一句话含义 |
|---|---|---|
| 期望值 | E[X] = Σ pᵢ·xᵢ | 如果永远重复这个赌注，平均结果是多少 |
| 方差 | Var(X) = E[(X − μ)²] | 结果有多分散 |
| 波动率缩放 | σ_T = σ_daily · √T | 风险随时间的平方根增长 |
| 夏普比率 | （平均收益 − 无风险利率）/ 波动率 | 每单位风险的收益 |
| 策略的 t 统计量 | ≈ 夏普 × √年数 | 你有多大把握这个优势不是运气 |
| 相关系数 | ρ = Cov(X,Y) / (σₓσᵧ) | 两个东西是否一起变动？（−1 到 +1） |
| 组合方差（两资产） | w₁²σ₁² + w₂²σ₂² + 2w₁w₂ρσ₁σ₂ | 分散化为什么有效 |
| 贝塔 | Cov(股票, 市场) / Var(市场) | 对市场的敏感度 |
| 凯利比例 | f* = 优势 / 赔率 = p − q/b | 增长最优的下注规模（用一半） |
| 亏损回本 | 所需涨幅 = 1/(1 − 亏损) − 1 | −50% 需要 +100% 才能回本 |

全部配有实时 3D 模型：**[hft.md/formulas](https://hft.md/formulas/)**

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/README.md) · **简体中文** · [日本語](../../ja/foundations/README.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
