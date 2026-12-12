<sub>[Backtesting](README.md)</sub>

# 📏 Metrics that matter

| Metric | Formula / meaning | Good to know | Learn |
|---|---|---|---|
| **CAGR** | (final / start)^(1/years) − 1 | Ignores risk. Never use alone | [Compound growth](https://hft.md/formulas/mental-math/compound-growth/) |
| **Volatility** | std(daily returns) × √252 | The default risk unit | [Volatility scaling](https://hft.md/formulas/time-series/volatility-scaling/) |
| **Sharpe ratio** | mean excess return / volatility (annualised) | 0.5 decent, 1.0 very good, > 2 suspicious for daily strategies | [Sharpe](https://hft.md/formulas/risk/sharpe-ratio/) |
| **Sortino ratio** | like Sharpe but only downside volatility | Useful for skewed strategies | [Sortino](https://hft.md/formulas/risk/sortino-ratio/) |
| **t-stat** | ≈ Sharpe × √years | < 2 = could easily be luck | [t-statistic](https://hft.md/formulas/statistics/t-statistic/) |
| **Max drawdown** | worst peak-to-trough fall | Ask: would I really have held through this? | [Max drawdown](https://hft.md/formulas/risk/max-drawdown/) |
| **Time under water** | longest time below a previous peak | Often matters more emotionally than depth | — |
| **Calmar ratio** | CAGR ÷ size of max drawdown | Return per unit of pain | — |
| **Turnover** | sum of absolute weight changes per year | Drives costs. 10× turnover at 10 bps = 1%/yr | — |
| **Hit rate & payoff** | % winning trades, avg win / avg loss | Meaningless separately; combine into expectancy | [Breakeven win rate](https://hft.md/formulas/mental-math/breakeven-win-rate/) |
| **Beta / alpha** | regression on the market | Is it skill or just market exposure? | [Beta](https://hft.md/formulas/risk/beta/) · [CAPM](https://hft.md/formulas/risk/capm/) |
| **VaR / Expected shortfall** | loss at the 95/99% tail; average loss beyond it | ES is better for fat tails | [VaR](https://hft.md/formulas/risk/value-at-risk/) · [ES](https://hft.md/formulas/risk/expected-shortfall/) |
| **Skewness** | asymmetry of returns | Negative skew = small gains, rare big losses (short vol, carry) | — |

## Reading a results table

The scripts in [`code/`](../code/README.md) print a table like this one (illustrative numbers):

```
                                 years  CAGR %  Vol %  Sharpe  t-stat  MaxDD %  Hit rate %
strategy (net, full)              20.7    7.96  14.22    0.61    2.77   -37.40        51.0
strategy (net, last 30%)           6.2    9.48  14.23    0.71    1.76   -27.00        53.2
strategy (gross, full)            20.7    8.41  14.22    0.64    2.92   -36.90        51.0
benchmark (full)                  20.7    6.10  18.90    0.40    1.82   -55.20        52.4
```

Questions to ask:
1. Is **net** much worse than **gross**? → cost-sensitive.
2. Does the **hold-out** look like the full sample? → if much worse, likely overfit.
3. Is the **t-stat** above 2 (ideally 3)? → otherwise, could be luck.
4. Is the **drawdown** something you'd survive emotionally and financially?
5. Does it beat the **benchmark** on Sharpe, not just CAGR?

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=I%27ll%20paste%20a%20backtest%20results%20table%20with%20CAGR%2C%20volatility%2C%20Sharpe%2C%20t-stat%2C%20max%20drawdown%20and%20hit%20rate%20for%20the%20full%20sample%2C%20a%2030%25%20hold-out%2C%20gross%20returns%20and%20a%20benchmark.%20Interpret%20it%20like%20a%20portfolio%20manager%3A%20is%20it%20cost-sensitive%2C%20overfit%2C%20statistically%20meaningful%2C%20survivable%2C%20and%20better%20than%20the%20benchmark%3F%20End%20with%20a%20one-line%20verdict.%20Wait%20for%20me%20to%20paste.)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/backtesting/metrics.md) · [日本語](../ja/backtesting/metrics.md)</sub>

</div>
