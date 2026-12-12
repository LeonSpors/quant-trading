<sub>🌐 [English](../../backtesting/checklist.md) · **简体中文** · [日本語](../../ja/backtesting/checklist.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../backtesting/checklist.md)为准。

<sub>[回测](README.md)</sub>

# ✅ 回测上线前检查清单

把它复制到你的项目里，在相信结果之前诚实地逐项打勾。

### 假设
- [ ] 在运行任何测试**之前**，我就写下了想法及其经济逻辑
- [ ] 我能说出交易对手是谁，以及他们为什么接受亏损
- [ ] 参数是整数/默认值，或者只在训练数据上选择

### 数据
- [ ] 价格已针对拆股和分红复权
- [ ] 选股范围是历史时点的（包含已退市/消亡的资产），或者已注明偏差
- [ ] 基本面/事件数据从**发布**日期起使用
- [ ] 我把原始数据画了出来，检查了错误跳价和缺口
- [ ] 所有资产的时间戳已对齐（时区、收盘时间）

### 模拟
- [ ] 信号只使用过去的数据（滚动/扩展窗口）
- [ ] 交易在信号之后的**下一根**K线执行
- [ ] 每笔交易都支付佣金 + 价差 + 滑点
- [ ] 空头支付融券费；杠杆/永续合约支付资金成本
- [ ] 仓位规模相对日成交量是现实的
- [ ] 只有价格穿过限价时限价单才成交

### 评估
- [ ] 我同时报告了净收益**和**毛收益
- [ ] 我有一段从未碰过的样本外数据，并且只看了一次
- [ ] t 统计量 ≥ 2（如果试过很多变体则 ≥ 3），并且我记录了变体数量
- [ ] 结果在各子时段和相邻参数上都成立（平台，而不是尖峰）
- [ ] 我检查了贝塔/因子暴露，所以「阿尔法」不只是市场暴露
- [ ] 最大回撤和水下时间是我真的能熬过去的
- [ ] 成本翻倍不会让优势消失
- [ ] 策略在随机数据（`--synthetic`）上**不会**看起来很棒

### 模拟交易之前
- [ ] 写好熔断规则（最大回撤、每日最大亏损、什么能证明我错了）
- [ ] 确定了仓位规则（[仓位指南](../risk/position-sizing.md)）
- [ ] 如果 GPT-6.3 Astra 能接触券商，已安装护栏（[安全护栏](../astra/guardrails.md)）

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=%E9%98%85%E8%AF%BB%20zh-CN%2Fbacktesting%2Fchecklist.md%E3%80%82%E7%84%B6%E5%90%8E%E5%AF%B9%E7%85%A7%E6%B8%85%E5%8D%95%E7%9A%84%E6%AF%8F%E4%B8%80%E9%A1%B9%E5%AE%A1%E6%9F%A5%20code%2Fstrategies%2Fmomentum_cross_sectional.py%EF%BC%8C%E6%AF%8F%E9%A1%B9%E6%A0%87%E6%B3%A8%E9%80%9A%E8%BF%87%20%2F%20%E4%B8%8D%E9%80%9A%E8%BF%87%20%2F%20%E4%B8%8D%E9%80%82%E7%94%A8%E5%B9%B6%E9%99%84%E4%B8%80%E5%8F%A5%E7%90%86%E7%94%B1%EF%BC%8C%E5%B9%B6%E4%B8%BA%E6%AF%8F%E4%B8%AA%E4%B8%8D%E9%80%9A%E8%BF%87%E9%A1%B9%E6%8F%90%E5%87%BA%E5%85%B7%E4%BD%93%E7%9A%84%E4%BB%A3%E7%A0%81%E4%BF%AE%E6%94%B9%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82&repo=MAXdeg0%2Fawesome-astra-trading)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../backtesting/checklist.md) · **简体中文** · [日本語](../../ja/backtesting/checklist.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
