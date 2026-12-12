<sub>[Risk](README.md)</sub>

# 🎯 The Kelly criterion

How much of your bankroll should you bet when you have an edge? Too little and you grow slowly; too much and you go broke even with an edge. Kelly is the size that maximises long-run growth.

## The formula

For a bet that wins b× your stake with probability p and loses your stake with probability q = 1 − p:

> **f\* = p − q / b**

For continuous returns with mean excess return μ and volatility σ:

> **f\* ≈ μ / σ²**   (and the growth-optimal portfolio's Sharpe-based version: leverage ≈ Sharpe / σ)

## Worked example

Win probability 55%, wins pay 1:1 (b = 1) → f\* = 0.55 − 0.45 / 1 = **10% of bankroll per bet**.

Strategy with 8% excess return and 16% volatility → f\* ≈ 0.08 / 0.16² = **3.1× leverage**. That number is exactly why full Kelly is dangerous.

## Why practitioners use half-Kelly (or less)

- **Your edge estimate is wrong.** Overestimate it and Kelly over-bets, which can be catastrophic. Under-betting only costs a bit of growth.
- **Drawdowns are huge.** At full Kelly there's roughly a 50% chance of halving your bankroll at some point.
- **Half-Kelly** keeps ~75% of the growth rate with far smaller drawdowns.

| Fraction of Kelly | Growth rate (vs full) | Volatility (vs full) |
|---|---|---|
| 0.25 | ~44% | 25% |
| 0.5 | ~75% | 50% |
| 1.0 | 100% | 100% |
| 2.0 | **0%** (growth gone) | 200% |

Betting **twice** Kelly gives zero long-run growth; beyond that, you go broke with certainty even with a positive edge.

📘 Interactive: [Lesson 20 · Kelly criterion (3D)](https://hft.md/learn/kelly/) · [Kelly formula](https://hft.md/formulas/risk/kelly-criterion/) · [Risk of ruin](https://hft.md/formulas/risk/risk-of-ruin/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Simulate%20the%20Kelly%20criterion%20for%20me%20in%20Python%3A%20a%20bet%20with%2055%25%20win%20probability%20at%20even%20odds%2C%201%2C000%20bets%2C%202%2C000%20simulated%20paths%2C%20for%20bet%20fractions%20of%200.25x%2C%200.5x%2C%201x%20and%202x%20Kelly.%20Plot%20median%20and%205th-percentile%20wealth%2C%20report%20the%20probability%20of%20a%2050%25%20drawdown%20for%20each%2C%20and%20explain%20the%20results%20in%20plain%20English.)

## Where it shows up

- Sizing in [prediction markets](../onchain/prediction-markets.md) (fractional Kelly on your probability edge)
- Leverage decisions in [risk parity](../strategies/multi-asset/risk-parity.md)
- Interview classics: see the [hft.md question bank](https://hft.md/questions/)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/risk/kelly.md) · [日本語](../ja/risk/kelly.md)</sub>

</div>
