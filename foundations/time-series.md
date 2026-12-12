<sub>[Foundations](README.md)</sub>

# ⏱️ Time series for traders

Prices are a sequence in time, and almost every quant concept is about how today relates to yesterday.

---

## Returns: simple vs log

- Simple return: rₜ = Pₜ / Pₜ₋₁ − 1 (adds across **assets** in a portfolio)
- Log return: ln(Pₜ / Pₜ₋₁) (adds across **time**)

Use simple returns for portfolio maths, log returns for compounding/statistics. Always use **adjusted** prices (splits, dividends).

📘 [Simple vs log returns](https://hft.md/formulas/time-series/simple-vs-log-returns/) · [Log-return approximation](https://hft.md/formulas/mental-math/log-return-approx/)

## Random walks

If prices are a pure random walk, past moves say nothing about future moves, and most trading rules are noise. Every strategy is a claim that prices are **not** a perfect random walk in some specific way.

📘 [Random walk (3D)](https://hft.md/formulas/time-series/random-walk/)

## Autocorrelation: momentum vs mean reversion

Autocorrelation = correlation of a series with its own past.

- **Positive** autocorrelation at some horizon → trends persist → [momentum](../strategies/multi-asset/time-series-momentum.md)
- **Negative** autocorrelation → moves reverse → [reversal](../strategies/equities/short-term-reversal.md), [pairs](../strategies/equities/pairs-trading.md)

📘 [Autocorrelation](https://hft.md/formulas/time-series/autocorrelation/) · [AR(1)](https://hft.md/formulas/time-series/ar1/)

## Mean reversion and half-life

For a spread that follows sₜ = φ·sₜ₋₁ + ε, the **half-life** (time for a gap to close halfway) is ln(0.5) / ln(φ). It tells you how long a pairs trade should take; if the half-life is longer than you can hold, don't trade it.

📘 [Mean-reversion half-life](https://hft.md/formulas/time-series/mean-reversion-half-life/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=Write%20Python%20that%20takes%20two%20price%20series%2C%20builds%20a%20log-price%20spread%20with%20a%20rolling%20hedge%20ratio%2C%20tests%20it%20for%20stationarity%20with%20an%20ADF%20test%2C%20estimates%20the%20AR%281%29%20coefficient%20and%20half-life%2C%20and%20tells%20me%20in%20plain%20English%20whether%20it%27s%20tradeable%20as%20a%20pair.)

## Volatility clustering

Calm periods follow calm, wild follow wild. That's why recent volatility predicts near-future volatility, the basis of [volatility targeting](../strategies/multi-asset/volatility-targeting.md) and most position sizing.

- **EWMA volatility:** σ²ₜ = λ·σ²ₜ₋₁ + (1 − λ)·r²ₜ₋₁ (RiskMetrics used λ = 0.94)
- **GARCH(1,1):** adds a long-run average volatility the estimate reverts toward

📘 [EWMA volatility](https://hft.md/formulas/time-series/ewma-volatility/) · [GARCH](https://hft.md/formulas/time-series/garch/) · [Volatility scaling](https://hft.md/formulas/time-series/volatility-scaling/)

## Stationarity

Most statistics assume the process doesn't change over time. Prices aren't stationary; returns roughly are; spreads may or may not be. Markets also change **regimes** (low-rate vs high-rate eras, pre/post decimalisation). Results from one regime may not carry over.

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Explain%20stationarity%2C%20regimes%20and%20structural%20breaks%20to%20me%20as%20a%20trader%2C%20with%203%20historical%20examples%20where%20a%20strategy%20stopped%20working%20because%20the%20regime%20changed.%20Then%20show%20me%20Python%20to%20detect%20a%20structural%20break%20in%20a%20strategy%27s%20returns.)

---

**Next:** [🤖 Machine learning →](machine-learning.md)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/foundations/time-series.md) · [日本語](../ja/foundations/time-series.md)</sub>

</div>
