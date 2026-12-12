<sub>🌐 [English](../../backtesting/pitfalls.md) · **简体中文** · [日本語](../../ja/backtesting/pitfalls.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../backtesting/pitfalls.md)为准。

<sub>[回测](README.md)</sub>

# ⚠️ 12 个回测陷阱

每一个都曾让某个策略在纸面上光彩夺目、实盘却亏钱。每一个都包括：**是什么**、**如何发现**、**如何修正**。

---

## 1. 未来函数（前视偏差）

**是什么：**使用了当时还无法获得的信息：用今天的收盘价在今天收盘时交易、用全样本平均值来标准化信号、在财报公布前就使用了财报数据。

**如何发现：**资金曲线平滑得可疑；加上一天的延迟后表现崩塌。

**修正：**信号滞后一根K线（`weights.shift(1)`），所有统计量都用滚动/扩展窗口计算，基本面数据按其发布延迟滞后。

## 2. 幸存者偏差

**是什么：**只在*今天*还存在的资产上测试。你悄悄丢掉了每一家破产或退市的公司，以及每一个归零的币。

**如何发现：**你的范围是「当前的标普 500 成分股」或「今天前 100 的币」。

**修正：**使用历史时点的成分股名单和包含已消亡资产的数据。如果做不到，至少要知道你的结果偏乐观，以及大约偏多少。

## 3. 忽略交易成本

**是什么：**假设你能以收盘价免费交易。

**修正：**每笔交易都收取佣金 + 一半买卖价差 + 滑点；空头加上融券费，杠杆/永续合约加上资金成本。然后把成本估计**翻倍**，看看优势是否还在。高换手策略（[反转](../strategies/equities/short-term-reversal.md)）的生死就在这里。

## 4. 不现实的成交与容量

**是什么：**假设任何规模都能以报价成交，价格一碰到限价单就成交，或者能随意交易流动性差的股票。

**修正：**把交易规模限制在日成交量的一小部分，对[市场冲击](https://hft.md/formulas/market-making/square-root-impact/)建模，假设只有价格*穿过*限价时限价单才成交。

## 5. 数据窥探 / p 值操纵

**是什么：**尝试了很多变体（回看期、阈值、选股范围），只报告最好的那个。只要尝试足够多次，噪声总会产生一个赢家。

**如何发现：**策略的参数奇怪地具体（37 天回看期、RSI 23）。

**修正：**先写下假设，记录尝试过的每一个变体，要求 t > 3 而不是 t > 2，优先使用整数/默认参数。见[多重检验](../foundations/statistics.md#多重检验无声的杀手)。

## 6. 过拟合

**是什么：**一个灵活到学会了你特定样本中噪声的模型。是数据窥探的近亲。

**修正：**更少的参数、正则化、滚动前推测试，并检查相邻参数值的表现（稳健的优势形成平台，而不是尖峰）。📘 [偏差–方差课程](https://hft.md/learn/bias-variance/)

## 7. 没有样本外检验

**是什么：**在同一份数据上调参和评估。

**修正：**分成训练 → 验证 → **从未碰过的样本外**。样本外只看一次。本仓库的脚本会自动打印样本外统计。

## 8. 样本过短或只有一种市场体制

**是什么：**五年牛市只能告诉你策略在牛市里表现如何。

**修正：**至少包含一次崩盘和一段横盘；检查分时段统计；记住 t ≈ 夏普 × √年数。

## 9. 坏数据

**是什么：**未复权的拆股、缺失的交易日、陈旧价格、错误的跳价、资产之间的时区错位。

**修正：**把原始数据画出来；检查第二天就反转的 30% 以上跳变；对齐时间戳；计算收益时使用复权价格。

## 10. 忽视风险

**是什么：**只看总收益。一个年化 30% 但回撤 −70% 的策略，你根本拿不住。

**修正：**看[最大回撤](https://hft.md/formulas/risk/max-drawdown/)、最差月份、水下时间和[预期损失](https://hft.md/formulas/risk/expected-shortfall/)。见[指标](metrics.md)。

## 11. 隐藏的杠杆和贝塔

**是什么：**一个「市场中性」策略其实偷偷做多市场，或者一个看起来很棒的策略只是 2 倍杠杆的指数暴露。

**修正：**把策略收益对市场和常见因子回归；报告[阿尔法和贝塔](../foundations/statistics.md#回归)。

## 12. 假设过去会重演

**是什么：**优势在公开发表后会衰减、变得拥挤，或在市场结构变化时消失。

**修正：**为优势*为什么*存在、对手方*是谁*准备一个经济逻辑；在实盘前设定熔断规则；预期实盘表现低于回测。

---

## 最快的合理性检验

在**随机数据**上运行你的策略。本仓库的每个脚本都支持 `--synthetic`。如果它在噪声上表现惊艳，你的回测有 bug（通常是第 1 条）。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E8%BF%99%E9%87%8C%E6%9C%89%2012%20%E4%B8%AA%E5%9B%9E%E6%B5%8B%E9%99%B7%E9%98%B1%EF%BC%9A%E6%9C%AA%E6%9D%A5%E5%87%BD%E6%95%B0%E3%80%81%E5%B9%B8%E5%AD%98%E8%80%85%E5%81%8F%E5%B7%AE%E3%80%81%E7%BC%BA%E5%A4%B1%E6%88%90%E6%9C%AC%E3%80%81%E4%B8%8D%E7%8E%B0%E5%AE%9E%E7%9A%84%E6%88%90%E4%BA%A4%E3%80%81%E6%95%B0%E6%8D%AE%E7%AA%A5%E6%8E%A2%E3%80%81%E8%BF%87%E6%8B%9F%E5%90%88%E3%80%81%E6%B2%A1%E6%9C%89%E6%A0%B7%E6%9C%AC%E5%A4%96%E6%A3%80%E9%AA%8C%E3%80%81%E6%A0%B7%E6%9C%AC%E8%BF%87%E7%9F%AD%E3%80%81%E5%9D%8F%E6%95%B0%E6%8D%AE%E3%80%81%E5%BF%BD%E8%A7%86%E9%A3%8E%E9%99%A9%E3%80%81%E9%9A%90%E8%97%8F%E6%9D%A0%E6%9D%86%E3%80%81%E5%81%87%E8%AE%BE%E8%BF%87%E5%8E%BB%E4%BC%9A%E9%87%8D%E6%BC%94%E3%80%82%E4%B8%BA%E6%AF%8F%E4%B8%80%E4%B8%AA%E5%86%99%E4%B8%80%E4%B8%AA%E5%8F%AF%E4%BB%A5%E5%8A%A0%E5%85%A5%20pandas%20%E5%9B%9E%E6%B5%8B%E7%9A%84%203%20%E8%A1%8C%20Python%20%E6%A3%80%E6%9F%A5%E6%88%96%E6%B5%8B%E8%AF%95%E6%9D%A5%E5%8F%91%E7%8E%B0%E5%AE%83%E3%80%82%E8%A6%81%E5%AE%9E%E7%94%A8%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../backtesting/pitfalls.md) · **简体中文** · [日本語](../../ja/backtesting/pitfalls.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
