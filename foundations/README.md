# 🧮 Foundations

The maths behind every strategy in this repo, explained for traders, not mathematicians. Each page gives you the **intuition**, the **one formula that matters**, **why a trader cares**, a link to the **interactive 3D version on [hft.md](https://hft.md)**, and an **Ask GPT-6.3 Astra** button to drill it.

| Page | Covers | Interactive |
|---|---|---|
| [🎲 Probability](probability.md) | Bayes, expected value, variance, fat tails, correlation | [hft.md lessons 1–5](https://hft.md/learn/) |
| [📊 Statistics](statistics.md) | LLN & CLT, confidence intervals, t-stats, regression, multiple testing | [Lessons 6–7, 10](https://hft.md/learn/) |
| [⏱️ Time series](time-series.md) | Returns, autocorrelation, mean reversion, volatility clustering, GARCH | [Time-series formulas](https://hft.md/formulas/time-series/) |
| [🤖 Machine learning](machine-learning.md) | Overfitting, bias–variance, regularisation, PCA, proper validation | [Lessons 8–12](https://hft.md/learn/) |
| [🎢 Options maths](options-math.md) | Payoffs, Black–Scholes, Greeks, implied volatility | [Options formulas](https://hft.md/formulas/options/) |

> [!TIP]
> Prefer reading books? hft.md's **[Quant shelf](https://hft.md/quant-books/)** has 216 maths and quant books arranged as a reading map. You can even give the whole shelf to GPT-6.3 Astra in one link: **[hft.md/books/llms](https://hft.md/books/llms/)**.

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=I%20want%20to%20learn%20the%20maths%20for%20quantitative%20trading.%20Ask%20me%205%20diagnostic%20questions%20%28one%20at%20a%20time%29%20covering%20algebra%2C%20probability%2C%20statistics%2C%20linear%20algebra%20and%20calculus.%20Based%20on%20my%20answers%20tell%20me%20exactly%20which%20topics%20I%20can%20skip%20and%20which%20I%20must%20study%20first%2C%20with%20a%203-week%20plan.)

## The cheat sheet

| Idea | Formula | One-line meaning |
|---|---|---|
| Expected value | E[X] = Σ pᵢ·xᵢ | Average outcome if you repeat the bet forever |
| Variance | Var(X) = E[(X − μ)²] | How spread out outcomes are |
| Volatility scaling | σ_T = σ_daily · √T | Risk grows with the square root of time |
| Sharpe ratio | (mean return − risk-free) / volatility | Return per unit of risk |
| t-stat of a strategy | ≈ Sharpe × √years | How sure you can be the edge isn't luck |
| Correlation | ρ = Cov(X,Y) / (σₓσᵧ) | Do two things move together? (−1 to +1) |
| Portfolio variance (2 assets) | w₁²σ₁² + w₂²σ₂² + 2w₁w₂ρσ₁σ₂ | Why diversification works |
| Beta | Cov(stock, market) / Var(market) | Sensitivity to the market |
| Kelly fraction | f* = edge / odds = p − q/b | Growth-optimal bet size (use half) |
| Loss recovery | gain needed = 1/(1 − loss) − 1 | −50% needs +100% to recover |

All with live 3D models: **[hft.md/formulas](https://hft.md/formulas/)**

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/foundations/README.md) · [日本語](../ja/foundations/README.md)</sub>

</div>
