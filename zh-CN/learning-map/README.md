<sub>🌐 [English](../../learning-map/README.md) · **简体中文** · [日本語](../../ja/learning-map/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../learning-map/README.md)为准。

# 🗺️ 学习路线

从零基础到安全运行一个策略，共七个阶段。每个阶段列出**要学什么**、**去哪里学**（本仓库 + [hft.md](https://hft.md) 上的免费 3D 课程）、**一个帮你学得更快的 GPT-6.3 Astra 提示词**，以及一个**检查点**，让你知道何时可以进入下一阶段。

> [!TIP]
> 时间紧张？跟着 **[30 天计划](30-day-plan.md)** 走：每天专注一小时。

```mermaid
flowchart TD
    S0[第 0 阶段 · 入门] --> S1[第 1 阶段 · 数学]
    S1 --> S2[第 2 阶段 · 市场与数据]
    S2 --> S3[第 3 阶段 · 策略]
    S3 --> S4[第 4 阶段 · 回测]
    S4 --> S5[第 5 阶段 · 风险与仓位]
    S5 --> S6[第 6 阶段 · GPT-6.3 Astra 研究台]
    S6 --> S7[第 7 阶段 · 模拟盘 → 实盘]
    S1 -.-> IP[🎯 面试准备]
    S3 -.-> OC[🪙 链上量化]
```

| 阶段 | 时间 | 你将能够…… |
|---|---|---|
| [0 · 入门](#第-0-阶段--入门第-1-天) | 1 天 | 说清系统化交易是什么、不是什么 |
| [1 · 数学](#第-1-阶段--真正需要的数学第-12-周) | 2 周 | 用期望值、方差、相关性、回归进行推理 |
| [2 · 市场与数据](#第-2-阶段--市场与数据第-3-周) | 1 周 | 加载价格、计算收益、避开基本的数据陷阱 |
| [3 · 策略](#第-3-阶段--策略第-45-周) | 2 周 | 解释主要的策略家族以及它们为什么可能赚钱 |
| [4 · 回测](#第-4-阶段--不自欺的回测第-6-周) | 1 周 | 运行一个不会骗你的回测 |
| [5 · 风险与仓位](#第-5-阶段--风险与仓位管理第-7-周) | 1 周 | 控制仓位，让一段连续亏损不会让你出局 |
| [6 · GPT-6.3 Astra 研究台](#第-6-阶段--你的-gpt-63-astra-研究台第-8-周) | 1 周 | 用 GPT-6.3 Astra 把想法变成经过检验的规格 |
| [7 · 模拟盘 → 实盘](#第-7-阶段--模拟盘然后小资金实盘持续) | 持续 | 在安全护栏下模拟交易，然后小资金实盘 |

---

## 第 0 阶段 · 入门（第 1 天）

**目标：**在学招式之前先了解这个游戏。

- 系统化交易 = 把规则写下来并严格执行，而不是凭感觉交易。
- 「优势」（edge）是**扣除成本后**一个小而可重复的优势。大多数公开发表的优势都比看起来小。
- 新手最大的风险是**自欺欺人**（糟糕的回测）和**仓位过大**（爆仓），而不是选「错」了策略。

**阅读：**[策略家族一览](../strategies/README.md#策略家族一览) · [12 个回测陷阱](../backtesting/pitfalls.md)（浏览即可）· [术语表](../glossary.md)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E6%98%AF%E9%87%8F%E5%8C%96%E4%BA%A4%E6%98%93%E7%9A%84%E5%AE%8C%E5%85%A8%E6%96%B0%E6%89%8B%E3%80%82%E8%AF%B7%E7%94%A8%E4%B8%8D%E8%B6%85%E8%BF%87%20600%20%E5%AD%97%E8%A7%A3%E9%87%8A%EF%BC%9A%E4%BB%80%E4%B9%88%E6%98%AF%E7%B3%BB%E7%BB%9F%E5%8C%96%E4%BA%A4%E6%98%93%EF%BC%8C%E4%BB%80%E4%B9%88%E6%98%AF%E3%80%8C%E4%BC%98%E5%8A%BF%E3%80%8D%EF%BC%8C%E4%B8%BA%E4%BB%80%E4%B9%88%E5%A4%A7%E5%A4%9A%E6%95%B0%E6%95%A3%E6%88%B7%E4%BA%8F%E9%92%B1%EF%BC%8C%E4%BB%A5%E5%8F%8A%E9%82%A3%E4%BA%9B%E5%9D%9A%E6%8C%81%E5%BE%97%E5%A4%9F%E4%B9%85%E3%80%81%E6%9C%80%E7%BB%88%E5%8F%98%E5%BC%BA%E7%9A%84%E4%BA%BA%E6%9C%80%E9%87%8D%E8%A6%81%E7%9A%84%205%20%E4%B8%AA%E4%B9%A0%E6%83%AF%E3%80%82%E7%94%A8%E9%80%9A%E4%BF%97%E8%AF%AD%E8%A8%80%E5%92%8C%E4%B8%80%E4%B8%AA%E6%AF%94%E5%96%BB%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

✅ **检查点：**你能用两句话解释，为什么一个回测年化 40% 的策略，实盘大概率不会年化 40%。

---

## 第 1 阶段 · 真正需要的数学（第 1–2 周）

**目标：**建立概率和统计的直觉，而不是拿一个数学学位。

| 主题 | 在这里阅读 | 交互式课程（hft.md） |
|---|---|---|
| 贝叶斯定理 | [概率](../foundations/probability.md#贝叶斯定理) | [第 01 课](https://hft.md/learn/bayes/) |
| 期望值 | [概率](../foundations/probability.md#期望值) | [第 02 课](https://hft.md/learn/expectation/) |
| 方差与波动率 | [概率](../foundations/probability.md#方差与波动率) | [第 03 课](https://hft.md/learn/variance/) |
| 分布与厚尾 | [概率](../foundations/probability.md#分布与厚尾) | [第 04 课](https://hft.md/learn/distributions/) |
| 相关性 | [概率](../foundations/probability.md#相关性) | [第 05 课](https://hft.md/learn/correlation/) |
| 大数定律与中心极限定理 | [统计](../foundations/statistics.md#大数定律与中心极限定理) | [第 06 课](https://hft.md/learn/lln-clt/) |
| 置信区间与 t 统计量 | [统计](../foundations/statistics.md#置信区间与-t-统计量) | [第 07 课](https://hft.md/learn/confidence-intervals/) |
| 回归 | [统计](../foundations/statistics.md#回归) | [第 10 课](https://hft.md/learn/regression/) |

进阶选读：[时间序列](../foundations/time-series.md) · [机器学习](../foundations/machine-learning.md) · [期权数学](../foundations/options-math.md) · [全部 94 个 3D 公式](https://hft.md/formulas/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E8%AF%B7%E5%81%9A%E6%88%91%E7%9A%84%E4%BA%A4%E6%98%93%E6%A6%82%E7%8E%87%E5%AF%BC%E5%B8%88%E3%80%82%E7%BB%99%E6%88%91%2010%20%E9%81%93%E7%94%B1%E6%B5%85%E5%85%A5%E6%B7%B1%E7%9A%84%E9%A2%98%EF%BC%9A%E4%BB%8E%E6%8A%9B%E7%A1%AC%E5%B8%81%EF%BC%8C%E5%88%B0%E5%90%AB%E6%88%90%E6%9C%AC%E7%9A%84%E4%BA%A4%E6%98%93%E6%9C%9F%E6%9C%9B%E5%80%BC%EF%BC%8C%E5%86%8D%E5%88%B0%E4%B8%A4%E4%B8%AA%E7%9B%B8%E5%85%B3%E8%B5%84%E4%BA%A7%E7%BB%84%E6%88%90%E7%9A%84%E7%BB%84%E5%90%88%E6%96%B9%E5%B7%AE%E3%80%82%E4%B8%80%E6%AC%A1%E5%87%BA%E4%B8%80%E9%81%93%EF%BC%8C%E7%AD%89%E6%88%91%E5%9B%9E%E7%AD%94%EF%BC%8C%E7%84%B6%E5%90%8E%E8%AE%B2%E8%A7%A3%E7%AD%94%E6%A1%88%E5%92%8C%E8%83%8C%E5%90%8E%E7%9A%84%E4%BA%A4%E6%98%93%E7%9B%B4%E8%A7%89%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

✅ **检查点：**你能计算一个赌注的期望值，解释为什么波动率随 √时间 增长，并说出 t 统计量为 1.0 和 3.0 分别意味着什么。

---

## 第 2 阶段 · 市场与数据（第 3 周）

**目标：**了解你交易的工具，并把干净的数据导入 Python。

- 交易品种：股票、ETF、期货、期权、外汇、永续合约。你实际买的是什么。
- 简单收益与对数收益、复权价格、拆股与分红（[hft.md 公式](https://hft.md/formulas/time-series/simple-vs-log-returns/)）
- 免费数据：[数据源](../tools/data-sources.md) · 券商/API：[券商与 API](../tools/brokers-and-apis.md)
- 配置 Python：[code/README.md](../code/README.md)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E5%86%99%E4%B8%80%E4%B8%AA%E9%80%82%E5%90%88%E6%96%B0%E6%89%8B%E7%9A%84%20Python%20%E8%84%9A%E6%9C%AC%EF%BC%9A%E7%94%A8%20yfinance%20%E5%92%8C%20pandas%20%E4%B8%8B%E8%BD%BD%20SPY%E3%80%81TLT%20%E5%92%8C%20GLD%20%E5%8D%81%E5%B9%B4%E7%9A%84%E6%97%A5%E5%BA%A6%E4%BB%B7%E6%A0%BC%EF%BC%8C%E8%AE%A1%E7%AE%97%E6%AF%8F%E6%97%A5%E7%AE%80%E5%8D%95%E6%94%B6%E7%9B%8A%E5%92%8C%E5%AF%B9%E6%95%B0%E6%94%B6%E7%9B%8A%E3%80%81%E5%B9%B4%E5%8C%96%E6%B3%A2%E5%8A%A8%E7%8E%87%E3%80%81%E7%9B%B8%E5%85%B3%E7%9F%A9%E9%98%B5%E5%92%8C%E5%90%84%E8%87%AA%E7%9A%84%E6%9C%80%E5%A4%A7%E5%9B%9E%E6%92%A4%EF%BC%8C%E5%B9%B6%E6%89%93%E5%8D%B0%E6%88%90%E6%95%B4%E6%B4%81%E7%9A%84%E8%A1%A8%E6%A0%BC%E3%80%82%E6%AF%8F%E4%B8%80%E8%A1%8C%E9%83%BD%E5%8A%A0%E6%B3%A8%E9%87%8A%E3%80%82%E7%84%B6%E5%90%8E%E5%88%97%E5%87%BA%E6%88%91%E5%BA%94%E8%AF%A5%E6%B3%A8%E6%84%8F%E7%9A%84%205%20%E4%B8%AA%E6%95%B0%E6%8D%AE%E9%99%B7%E9%98%B1%EF%BC%88%E5%A4%8D%E6%9D%83%E3%80%81%E7%BC%BA%E5%8F%A3%E3%80%81%E5%B9%B8%E5%AD%98%E8%80%85%E5%81%8F%E5%B7%AE%E2%80%A6%E2%80%A6%EF%BC%89%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

✅ **检查点：**你能下载价格，计算收益、波动率、相关性和回撤，并且知道为什么用未复权价格会毁掉回测。

---

## 第 3 阶段 · 策略（第 4–5 周）

**目标：**理解策略*为什么*赚钱，而不只是它*做什么*。

先学这六个（覆盖了大多数家族）：

1. [时间序列动量](../strategies/multi-asset/time-series-momentum.md)：趋势
2. [横截面动量](../strategies/equities/cross-sectional-momentum.md)：相对强弱
3. [价值](../strategies/equities/value-book-to-market.md)：便宜
4. [低波动](../strategies/equities/low-volatility.md)：防御
5. [外汇套息](../strategies/currencies/fx-carry.md)：套息 / 崩盘风险
6. [配对交易](../strategies/equities/pairs-trading.md)：相对价值

然后浏览[全部 44 个策略](../strategies/README.md)。带 ✅ 的都可以运行代码。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E8%A7%A3%E9%87%8A%E9%A3%8E%E9%99%A9%E6%BA%A2%E4%BB%B7%E5%9E%8B%E7%AD%96%E7%95%A5%EF%BC%88%E4%BD%A0%E5%9B%A0%E6%89%BF%E6%8B%85%E9%A3%8E%E9%99%A9%E8%80%8C%E8%8E%B7%E5%BE%97%E6%8A%A5%E9%85%AC%EF%BC%89%E3%80%81%E8%A1%8C%E4%B8%BA%E5%BC%82%E8%B1%A1%EF%BC%88%E4%BD%A0%E5%88%A9%E7%94%A8%E5%88%AB%E4%BA%BA%E7%9A%84%E9%94%99%E8%AF%AF%EF%BC%89%E5%92%8C%E7%BB%93%E6%9E%84%E6%80%A7%E4%BC%98%E5%8A%BF%EF%BC%88%E4%BD%A0%E5%9B%A0%E6%8F%90%E4%BE%9B%E6%B5%81%E5%8A%A8%E6%80%A7%E7%AD%89%E6%9C%8D%E5%8A%A1%E8%80%8C%E8%8E%B7%E5%BE%97%E6%8A%A5%E9%85%AC%EF%BC%89%E4%B9%8B%E9%97%B4%E7%9A%84%E5%8C%BA%E5%88%AB%E3%80%82%E5%90%84%E7%BB%99%E5%87%BA%203%20%E4%B8%AA%E9%87%8F%E5%8C%96%E4%BA%A4%E6%98%93%E4%B8%AD%E7%9A%84%E4%BE%8B%E5%AD%90%EF%BC%8C%E5%B9%B6%E8%AF%B4%E6%98%8E%E4%BB%80%E4%B9%88%E4%BC%9A%E8%AE%A9%E6%AF%8F%E7%A7%8D%E4%BC%98%E5%8A%BF%E6%B6%88%E5%A4%B1%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

✅ **检查点：**对任何一个策略页面，你都能说出交易对手是谁，以及他们为什么愿意亏钱。

---

## 第 4 阶段 · 不自欺的回测（第 6 周）

**目标：**做出一个你愿意拿自己的钱去相信的回测。

- 阅读：[12 个陷阱](../backtesting/pitfalls.md) → [指标](../backtesting/metrics.md) → [上线前检查清单](../backtesting/checklist.md)
- 运行：`python code/strategies/momentum_cross_sectional.py --synthetic`，然后在随机数据上试一个策略。如果它在那里表现很好，说明哪里出错了。
- 数学：[第 09 课 · 偏差–方差](https://hft.md/learn/bias-variance/)（为什么会过拟合）

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E4%BC%9A%E7%B2%98%E8%B4%B4%E4%B8%80%E4%B8%AA%E5%9B%9E%E6%B5%8B%E7%BB%93%E6%9E%9C%E5%92%8C%E6%88%91%E7%9A%84%E4%BB%A3%E7%A0%81%E3%80%82%E8%AF%B7%E6%89%AE%E6%BC%94%E9%87%8F%E5%8C%96%E5%9F%BA%E9%87%91%E9%87%8C%E4%B8%80%E4%BD%8D%E4%B8%8D%E7%95%99%E6%83%85%E9%9D%A2%E7%9A%84%E5%AE%A1%E6%A0%B8%E5%91%98%EF%BC%8C%E6%A3%80%E6%9F%A5%E6%9C%AA%E6%9D%A5%E5%87%BD%E6%95%B0%E3%80%81%E5%B9%B8%E5%AD%98%E8%80%85%E5%81%8F%E5%B7%AE%E3%80%81%E4%B8%8D%E7%8E%B0%E5%AE%9E%E7%9A%84%E6%88%90%E4%BA%A4%E3%80%81%E7%BC%BA%E5%A4%B1%E7%9A%84%E6%88%90%E6%9C%AC%E3%80%81%E6%95%B0%E6%8D%AE%E7%AA%A5%E6%8E%A2%E5%92%8C%E6%A0%B7%E6%9C%AC%E8%BF%87%E7%9F%AD%E3%80%82%E7%BB%99%E5%87%BA%E7%BB%93%E8%AE%BA%EF%BC%88%E9%80%9A%E8%BF%87%20%2F%20%E4%BF%AE%E6%94%B9%20%2F%20%E5%90%A6%E5%86%B3%EF%BC%89%EF%BC%8C%E4%BB%A5%E5%8F%8A%E6%88%91%E6%8E%A5%E4%B8%8B%E6%9D%A5%E5%BF%85%E9%A1%BB%E5%81%9A%E7%9A%84%203%20%E9%A1%B9%E6%A3%80%E9%AA%8C%E3%80%82%E7%AD%89%E6%88%91%E7%B2%98%E8%B4%B4%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

✅ **检查点：**你能列出回测说谎的 8 种方式，而且你自己的回测使用下一根K线成交、计入成本并保留样本外数据。

---

## 第 5 阶段 · 风险与仓位管理（第 7 周）

**目标：**先活下来，收益是之后的事。

- 阅读：[仓位管理](../risk/position-sizing.md) · [凯利公式](../risk/kelly.md) · [回撤与崩盘](../risk/drawdowns-and-crashes.md)
- 数学：[第 20 课 · 凯利](https://hft.md/learn/kelly/) · [破产风险](https://hft.md/formulas/risk/risk-of-ruin/) · [顶级基金如何熬过崩盘](https://hft.md/crash/)
- 运行：`python code/strategies/volatility_targeting.py --synthetic`

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E7%9A%84%E8%B4%A6%E6%88%B7%E6%9C%89%2010%2C000%20%E7%BE%8E%E5%85%83%E3%80%82%E7%94%A8%E4%B8%80%E4%B8%AA%E8%83%9C%E7%8E%87%2055%25%E3%80%81%E5%B9%B3%E5%9D%87%E7%9B%88%E5%88%A9%201.2R%E3%80%81%E5%B9%B3%E5%9D%87%E4%BA%8F%E6%8D%9F%201R%20%E7%9A%84%E7%AD%96%E7%95%A5%EF%BC%8C%E9%80%9A%E8%BF%87%E5%85%B7%E4%BD%93%E6%95%B0%E5%AD%97%E6%95%99%E6%88%91%E5%9B%BA%E5%AE%9A%E6%AF%94%E4%BE%8B%E4%BB%93%E4%BD%8D%E3%80%81%E5%9F%BA%E4%BA%8E%E6%B3%A2%E5%8A%A8%E7%8E%87%E7%9A%84%E4%BB%93%E4%BD%8D%E5%92%8C%E5%8D%8A%E5%87%AF%E5%88%A9%E3%80%82%E5%B1%95%E7%A4%BA%E6%AF%8F%E7%A7%8D%E6%96%B9%E6%B3%95%E5%87%BA%E7%8E%B0%2030%25%20%E5%9B%9E%E6%92%A4%E7%9A%84%E9%A3%8E%E9%99%A9%EF%BC%8C%E5%B9%B6%E7%BB%99%E6%96%B0%E6%89%8B%E6%8E%A8%E8%8D%90%E4%B8%80%E4%B8%AA%E5%90%88%E7%90%86%E7%9A%84%E9%BB%98%E8%AE%A4%E5%80%BC%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

✅ **检查点：**下单之前，你就知道自己每笔、每天和总计的最大亏损，并且明白为什么全凯利太激进。

---

## 第 6 阶段 · 你的 GPT-6.3 Astra 研究台（第 8 周）

**目标：**把 GPT-6.3 Astra 当作研究助手，同时不让它伤害你。

- [GPT-6.3 Astra 入门](../astra/getting-started.md) → [工作流](../astra/workflows.md) → [提示词](../astra/prompts.md)
- 添加数据/券商工具：[MCP 服务器](../astra/mcp-skills-agents.md)（精选自 [quants.md](https://quants.md)）
- 在连接任何券商**之前**先装好护栏：[安全护栏](../astra/guardrails.md)
- 把 [AGENTS.md 模板](../astra/templates/AGENTS.md) 放进你的项目

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=%E9%98%85%E8%AF%BB%20zh-CN%2Fastra%2Fworkflows.md%E3%80%82%E7%84%B6%E5%90%8E%E7%94%A8%E4%B8%80%E4%B8%AA%E5%85%B3%E4%BA%8E%20SPY%E3%80%81TLT%20%E5%92%8C%20GLD%20%E7%9A%84%E7%AE%80%E5%8D%95%E8%B6%8B%E5%8A%BF%E8%B7%9F%E8%B8%AA%E6%83%B3%E6%B3%95%EF%BC%8C%E5%B8%A6%E6%88%91%E8%B5%B0%E5%AE%8C%E5%B7%A5%E4%BD%9C%E6%B5%81%201%EF%BC%88%E4%BB%8E%E6%83%B3%E6%B3%95%E5%88%B0%E8%A7%84%E6%A0%BC%EF%BC%89%E3%80%82%E4%B8%80%E6%AC%A1%E9%97%AE%E6%88%91%E4%B8%80%E4%B8%AA%E9%97%AE%E9%A2%98%EF%BC%8C%E6%8A%8A%E8%A7%84%E6%A0%BC%E5%86%99%E5%85%A5%20my-strategy-spec.md%EF%BC%8C%E7%84%B6%E5%90%8E%E7%94%A8%20code%2Fqtlib.py%20%E5%9C%A8%E6%96%B0%E6%96%87%E4%BB%B6%E4%B8%AD%E5%AE%9E%E7%8E%B0%E5%B9%B6%E8%BF%90%E8%A1%8C%E5%9B%9E%E6%B5%8B%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82&repo=MAXdeg0%2Fawesome-astra-trading)

✅ **检查点：**你已经在 GPT-6.3 Astra 里，把一句话的想法变成了书面规格、一个带样本外检验的回测，以及一份挑剔审核员的评审。

---

## 第 7 阶段 · 模拟盘，然后小资金实盘（持续）

**目标：**用很小的代价发现回测与现实之间的差距。

- 至少模拟交易几周（或 30 笔以上）。把成交和滑点与你的回测假设进行对比。
- 用小到结果对你情绪毫无影响的规模开始实盘。只有当实盘与模拟一致时才加仓。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E4%B8%BA%E4%B8%80%E4%B8%AA%E7%B3%BB%E7%BB%9F%E5%8C%96%E7%AD%96%E7%95%A5%E5%86%99%E4%B8%80%E4%BB%BD%E4%BB%8E%E6%A8%A1%E6%8B%9F%E7%9B%98%E3%80%8C%E6%AF%95%E4%B8%9A%E3%80%8D%E5%88%B0%E5%AE%9E%E7%9B%98%E7%9A%84%E6%A3%80%E6%9F%A5%E6%B8%85%E5%8D%95%EF%BC%9A%E6%A8%A1%E6%8B%9F%E6%9C%9F%E9%97%B4%E8%A6%81%E8%A1%A1%E9%87%8F%E4%BB%80%E4%B9%88%E3%80%81%E6%9C%80%E5%B0%8F%E6%A0%B7%E6%9C%AC%E9%87%8F%E3%80%81%E4%B8%8E%E5%9B%9E%E6%B5%8B%E7%9A%84%E5%93%AA%E4%BA%9B%E5%B7%AE%E5%BC%82%E5%8F%AF%E4%BB%A5%E6%8E%A5%E5%8F%97%E3%80%81%E7%86%94%E6%96%AD%E8%A7%84%E5%88%99%EF%BC%8C%E4%BB%A5%E5%8F%8A%E6%88%91%E8%A2%AB%E5%85%81%E8%AE%B8%E6%8A%8A%E4%BB%93%E4%BD%8D%E7%BF%BB%E5%80%8D%E7%9A%84%E7%A1%AE%E5%88%87%E6%9D%A1%E4%BB%B6%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

✅ **检查点：**在实盘**之前**，你已经写好了退出标准（何时停止这个策略）。

---

## 🎯 支线任务：量化面试

目标是 Jane Street、Citadel、Optiver、HRT、SIG？→ **[面试准备](../interview-prep/README.md)**，加上 [hft.md 题库](https://hft.md/questions/)（50 道真题和模拟器）以及 [Jane Street 资源清单](https://hft.md/jane-street/)。

## 🪙 支线任务：链上量化

加密原住民？→ **[链上量化](../onchain/README.md)**：资金费率、基差、AMM、MEV、链上数据和预测市场。

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../learning-map/README.md) · **简体中文** · [日本語](../../ja/learning-map/README.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
