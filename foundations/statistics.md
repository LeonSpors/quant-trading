<sub>[Foundations](README.md)</sub>

# 📊 Statistics for traders

Statistics tells you whether your edge is real or luck, and how much data you need to know.

---

## Law of large numbers and the CLT

**Law of large numbers:** the average of many independent bets converges to the expected value. One great month tells you almost nothing; hundreds of trades start to.

**Central limit theorem:** averages of many random things are roughly normally distributed, which lets us build confidence intervals around a strategy's mean return.

📘 [Lesson 06 · LLN & CLT](https://hft.md/learn/lln-clt/) · [LLN formula](https://hft.md/formulas/probability/law-of-large-numbers/) · [CLT formula](https://hft.md/formulas/probability/central-limit-theorem/)

---

## Confidence intervals and t-statistics

The standard error of a mean shrinks with √n: SE = σ / √n.

For a strategy measured in years, a handy rule:

> **t-stat ≈ Sharpe ratio × √(number of years)**

| Annual Sharpe | Years for t = 2 | What that means |
|---|---|---|
| 2.0 | 1 | Strong edges show up fast |
| 1.0 | 4 | A good strategy needs years of evidence |
| 0.5 | 16 | Most published factors live here |
| 0.3 | 44 | You may never prove it from data alone |

So the time to “prove” an edge is roughly **(2 / Sharpe)² years**. A t-stat of 2 is the bare minimum, and after testing many ideas you need **more** (see multiple testing below).

📘 [Lesson 07 · Confidence intervals](https://hft.md/learn/confidence-intervals/) · [Standard error](https://hft.md/formulas/statistics/standard-error/) · [t-statistic](https://hft.md/formulas/statistics/t-statistic/) · [√n rule](https://hft.md/formulas/statistics/sqrt-n-rule/) · [p-value](https://hft.md/formulas/statistics/p-value/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=My%20strategy%20has%20an%20annualised%20Sharpe%20of%200.8%20over%206%20years%20of%20daily%20data.%20Compute%20its%20approximate%20t-stat%2C%20a%2095%25%20confidence%20interval%20for%20the%20Sharpe%2C%20and%20explain%20whether%20I%20should%20trust%20it.%20Then%20explain%20how%20the%20answer%20changes%20if%20I%20tested%2050%20variations%20before%20picking%20this%20one.)

---

## Multiple testing (the silent killer)

Test 20 random strategies and, on average, one will look “significant at 5%” by pure luck. Test 1,000 parameter combinations and the best will look brilliant. This is **data snooping**, and it's the #1 reason backtests fail live.

Defences:
- Decide the hypothesis **before** looking at results; write it down.
- Keep an untouched **hold-out** period; look at it once.
- Raise the bar: many researchers argue a new factor needs t > 3, not t > 2.
- Count every variation you tried and report it.

More: [backtesting pitfalls](../backtesting/pitfalls.md#5-data-snooping--p-hacking)

---

## Regression

**Intuition:** find the straight line that best explains Y from X. In trading, used to estimate beta, hedge ratios, factor exposures and alpha.

y = α + β·x + ε

- **β (beta):** sensitivity. Stock beta to the market, hedge ratio in pairs trading.
- **α (alpha):** what's left after accounting for exposures. A real “edge” shows up as positive α with a decent t-stat.
- **R²:** fraction of variance explained.

📘 [Lesson 10 · Regression](https://hft.md/learn/regression/) · [OLS slope](https://hft.md/formulas/regression/ols-slope/) · [R²](https://hft.md/formulas/regression/r-squared/) · [Lesson 13 · Econometrics](https://hft.md/learn/econometrics/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=Write%20Python%20that%20regresses%20my%20strategy%27s%20daily%20returns%20on%20the%20S%26P%20500%20%28SPY%29%20returns%20using%20statsmodels%2C%20reports%20alpha%20%28annualised%29%2C%20beta%2C%20their%20t-stats%20and%20R%C2%B2%2C%20and%20explains%20in%20plain%20English%20whether%20the%20strategy%20has%20real%20alpha%20or%20is%20just%20leveraged%20market%20exposure.)

---

**Next:** [⏱️ Time series →](time-series.md)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/foundations/statistics.md) · [日本語](../ja/foundations/statistics.md)</sub>

</div>
