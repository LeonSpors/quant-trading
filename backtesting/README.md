# 🧯 Backtesting without lying to yourself

A backtest is a simulation of what *would* have happened. It is the most useful and the most dangerous tool in quant trading: useful because it's fast and cheap, dangerous because it's very easy to build one that looks amazing and means nothing.

| Page | What you'll learn |
|---|---|
| [⚠️ The 12 pitfalls](pitfalls.md) | Every common way backtests lie, and the fix for each |
| [📏 Metrics that matter](metrics.md) | Sharpe, drawdown, turnover, t-stat, and which to ignore |
| [✅ Pre-flight checklist](checklist.md) | 25 checks before you trust a result |

## The three golden rules

1. **Only use information you'd have had at the time.** Signals on day *t* trade on day *t+1*. Fundamentals are used from their publication date. Index members as they were *then*.
2. **Pay realistic costs.** Commissions, spreads, slippage, borrow fees, funding. If the edge disappears at 2× your cost estimate, you don't have an edge.
3. **Test once on data you never touched.** Keep a hold-out; look at it only when the strategy is final.

All 13 scripts in [`code/`](../code/README.md) follow these rules by default: next-bar execution, a cost on every trade, and stats printed for the full sample **and** an untouched last-30% hold-out.

## GPT-6.3 Astra as your skeptic

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Act%20as%20the%20head%20of%20risk%20at%20a%20quant%20fund%20reviewing%20a%20junior%27s%20backtest.%20I%20will%20paste%20code%20and%20results.%20Check%20for%3A%20look-ahead%20bias%2C%20survivorship%20bias%2C%20unrealistic%20fills%2C%20missing%20or%20too-low%20costs%2C%20data-snooping%20%28how%20many%20variants%20were%20tried%3F%29%2C%20too-short%20samples%2C%20regime%20dependence%20and%20capacity.%20Give%20a%20verdict%20%28pass%20%2F%20fix%20%2F%20reject%29%20and%20the%203%20most%20important%20tests%20to%20run%20next.%20Wait%20for%20me%20to%20paste.)


See the [GPT-6.3 Astra workflows](../astra/workflows.md) for how they fit together.

## Learn the statistics behind it

- [Statistics for traders](../foundations/statistics.md): t-stats, confidence intervals, multiple testing
- hft.md: [Lesson 07 · Confidence intervals](https://hft.md/learn/confidence-intervals/) · [Lesson 09 · Bias–variance](https://hft.md/learn/bias-variance/) · [Sharpe ratio](https://hft.md/formulas/risk/sharpe-ratio/) · [Max drawdown](https://hft.md/formulas/risk/max-drawdown/)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/backtesting/README.md) · [日本語](../ja/backtesting/README.md)</sub>

</div>
