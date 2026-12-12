<sub>🌐 [English](../../foundations/statistics.md) · **简体中文** · [日本語](../../ja/foundations/statistics.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../foundations/statistics.md)为准。

<sub>[基础知识](README.md)</sub>

# 📊 交易者的统计学

统计学告诉你，你的优势是真的还是运气，以及你需要多少数据才能知道。

---

## 大数定律与中心极限定理

**大数定律：**许多次独立下注的平均值会收敛到期望值。一个好月份几乎说明不了什么；数百笔交易才开始有说服力。

**中心极限定理：**许多随机量的平均值大致服从正态分布，这让我们可以为策略的平均收益构建置信区间。

📘 [第 06 课 · 大数定律与中心极限定理](https://hft.md/learn/lln-clt/) · [大数定律公式](https://hft.md/formulas/probability/law-of-large-numbers/) · [中心极限定理公式](https://hft.md/formulas/probability/central-limit-theorem/)

---

## 置信区间与 t 统计量

均值的标准误随 √n 缩小：SE = σ / √n。

对于以年为单位衡量的策略，有一个好用的规则：

> **t 统计量 ≈ 夏普比率 × √(年数)**

| 年化夏普 | t = 2 所需年数 | 含义 |
|---|---|---|
| 2.0 | 1 | 强优势很快就能显现 |
| 1.0 | 4 | 好策略也需要多年证据 |
| 0.5 | 16 | 大多数公开发表的因子在这个水平 |
| 0.3 | 44 | 仅凭数据你可能永远无法证明 |

所以「证明」一个优势所需的时间大约是 **(2 / 夏普)² 年**。t 统计量为 2 只是最低要求，而在测试了很多想法之后你需要**更高**（见下面的多重检验）。

📘 [第 07 课 · 置信区间](https://hft.md/learn/confidence-intervals/) · [标准误](https://hft.md/formulas/statistics/standard-error/) · [t 统计量](https://hft.md/formulas/statistics/t-statistic/) · [√n 法则](https://hft.md/formulas/statistics/sqrt-n-rule/) · [p 值](https://hft.md/formulas/statistics/p-value/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=%E6%88%91%E7%9A%84%E7%AD%96%E7%95%A5%E5%9C%A8%206%20%E5%B9%B4%E6%97%A5%E5%BA%A6%E6%95%B0%E6%8D%AE%E4%B8%8A%E7%9A%84%E5%B9%B4%E5%8C%96%E5%A4%8F%E6%99%AE%E6%98%AF%200.8%E3%80%82%E8%AE%A1%E7%AE%97%E5%AE%83%E7%9A%84%E8%BF%91%E4%BC%BC%20t%20%E7%BB%9F%E8%AE%A1%E9%87%8F%E3%80%81%E5%A4%8F%E6%99%AE%E7%9A%84%2095%25%20%E7%BD%AE%E4%BF%A1%E5%8C%BA%E9%97%B4%EF%BC%8C%E5%B9%B6%E8%A7%A3%E9%87%8A%E6%88%91%E6%98%AF%E5%90%A6%E5%BA%94%E8%AF%A5%E7%9B%B8%E4%BF%A1%E5%AE%83%E3%80%82%E5%86%8D%E8%A7%A3%E9%87%8A%E5%A6%82%E6%9E%9C%E6%88%91%E5%9C%A8%E9%80%89%E4%B8%AD%E5%AE%83%E4%B9%8B%E5%89%8D%E6%B5%8B%E8%AF%95%E4%BA%86%2050%20%E4%B8%AA%E5%8F%98%E4%BD%93%EF%BC%8C%E7%AD%94%E6%A1%88%E4%BC%9A%E5%A6%82%E4%BD%95%E5%8F%98%E5%8C%96%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

---

## 多重检验（无声的杀手）

测试 20 个随机策略，平均会有一个纯凭运气在 5% 水平上「显著」。测试 1,000 种参数组合，最好的那个会看起来很出色。这就是**数据窥探**，也是回测实盘失败的头号原因。

防御方法：
- 在看结果**之前**决定假设，并写下来。
- 保留一段从未碰过的**样本外**时期；只看一次。
- 提高门槛：许多研究者认为新因子需要 t > 3，而不是 t > 2。
- 记录你尝试过的每一个变体并如实报告。

更多：[回测陷阱](../backtesting/pitfalls.md#5-数据窥探--p-值操纵)

---

## 回归

**直觉：**找到最能用 X 解释 Y 的那条直线。在交易中用来估计贝塔、对冲比率、因子暴露和阿尔法。

y = α + β·x + ε

- **β（贝塔）：**敏感度。股票对市场的贝塔、配对交易中的对冲比率。
- **α（阿尔法）：**扣除暴露后剩下的部分。真正的「优势」表现为正的 α 且 t 统计量足够高。
- **R²：**被解释的方差比例。

📘 [第 10 课 · 回归](https://hft.md/learn/regression/) · [OLS 斜率](https://hft.md/formulas/regression/ols-slope/) · [R²](https://hft.md/formulas/regression/r-squared/) · [第 13 课 · 计量经济学](https://hft.md/learn/econometrics/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=%E5%86%99%20Python%EF%BC%8C%E7%94%A8%20statsmodels%20%E6%8A%8A%E6%88%91%E7%9A%84%E7%AD%96%E7%95%A5%E6%97%A5%E6%94%B6%E7%9B%8A%E5%AF%B9%E6%A0%87%E6%99%AE%20500%EF%BC%88SPY%EF%BC%89%E6%94%B6%E7%9B%8A%E5%81%9A%E5%9B%9E%E5%BD%92%EF%BC%8C%E6%8A%A5%E5%91%8A%E9%98%BF%E5%B0%94%E6%B3%95%EF%BC%88%E5%B9%B4%E5%8C%96%EF%BC%89%E3%80%81%E8%B4%9D%E5%A1%94%E3%80%81%E5%AE%83%E4%BB%AC%E7%9A%84%20t%20%E7%BB%9F%E8%AE%A1%E9%87%8F%E5%92%8C%20R%C2%B2%EF%BC%8C%E5%B9%B6%E7%94%A8%E9%80%9A%E4%BF%97%E8%AF%AD%E8%A8%80%E8%A7%A3%E9%87%8A%E8%BF%99%E4%B8%AA%E7%AD%96%E7%95%A5%E6%98%AF%E6%9C%89%E7%9C%9F%E6%AD%A3%E7%9A%84%E9%98%BF%E5%B0%94%E6%B3%95%EF%BC%8C%E8%BF%98%E6%98%AF%E5%8F%AA%E6%98%AF%E5%8A%A0%E4%BA%86%E6%9D%A0%E6%9D%86%E7%9A%84%E5%B8%82%E5%9C%BA%E6%9A%B4%E9%9C%B2%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

---

**下一页：**[⏱️ 时间序列 →](time-series.md)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/statistics.md) · **简体中文** · [日本語](../../ja/foundations/statistics.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
