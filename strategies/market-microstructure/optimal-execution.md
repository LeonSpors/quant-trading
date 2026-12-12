<sub>[Strategies](../README.md) › [⚡ Market microstructure & HFT](README.md)</sub>

# Optimal execution (VWAP / implementation shortfall)

> **How to buy a big position without moving the price against yourself.**

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Read%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fmarket-microstructure%2Foptimal-execution.md%20and%20teach%20me%20the%20%22Optimal%20execution%20%28VWAP%20%2F%20implementation%20shortfall%29%22%20trading%20strategy%20like%20I%27m%20a%20smart%2015-year-old.%20Use%20one%20concrete%20numeric%20example%2C%20explain%20why%20it%20might%20work%20and%20how%20it%20fails%2C%20then%20quiz%20me%20with%203%20questions%20one%20at%20a%20time%20and%20wait%20for%20my%20answers.)

| Level | Holding period | Markets | Runnable code |
|---|---|---|---|
| 🟡 Intermediate | Minutes to days | Any | Ask GPT-6.3 Astra to build it ↓ |

## 💡 The idea in plain English

Every strategy eventually has to trade. Splitting a large order over time reduces market impact but exposes you to price drift. Execution algorithms balance the two, for example by trading in line with volume (VWAP) or minimising the gap between decision price and fill price (implementation shortfall).

## 🤔 Why might it work?

- Impact roughly grows with the square root of trade size relative to daily volume, so patience pays up to a point.

## 📐 The rules

1. Estimate impact with the square-root law: cost ≈ σ·√(Q/V).
2. VWAP: slice the order in proportion to the typical intraday volume curve.
3. Measure every fill against the arrival price and keep a log.

## 🗂️ Data you need

- Intraday volume profiles, your own fills

## ⚠️ How it fails (read this twice)

- Backtests that assume you trade at the close price with zero impact are fantasy at size.

## 🤖 Learn it with GPT-6.3 Astra: one click each

| What you want | Click |
|---|---|
| Explain it simply + quiz me | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Read%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fmarket-microstructure%2Foptimal-execution.md%20and%20teach%20me%20the%20%22Optimal%20execution%20%28VWAP%20%2F%20implementation%20shortfall%29%22%20trading%20strategy%20like%20I%27m%20a%20smart%2015-year-old.%20Use%20one%20concrete%20numeric%20example%2C%20explain%20why%20it%20might%20work%20and%20how%20it%20fails%2C%20then%20quiz%20me%20with%203%20questions%20one%20at%20a%20time%20and%20wait%20for%20my%20answers.) |
| Write the full Python backtest | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Using%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fmarket-microstructure%2Foptimal-execution.md%20as%20the%20spec%2C%20write%20a%20complete%2C%20runnable%20Python%20backtest%20of%20%22Optimal%20execution%20%28VWAP%20%2F%20implementation%20shortfall%29%22%20with%20pandas%20and%20yfinance.%20Rules%3A%20signals%20use%20only%20past%20data%2C%20trades%20execute%20next%20bar%2C%20include%2010%20bps%20costs%2C%20report%20CAGR%2C%20Sharpe%2C%20max%20drawdown%20and%20turnover%20for%20the%20full%20sample%20and%20an%20untouched%20last-30%25%20hold-out.%20Explain%20each%20block%20of%20code.) |
| Tear it apart like a skeptical PM | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Act%20as%20a%20skeptical%20quant%20reviewer.%20For%20the%20%22Optimal%20execution%20%28VWAP%20%2F%20implementation%20shortfall%29%22%20strategy%20described%20at%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fmarket-microstructure%2Foptimal-execution.md%3A%20list%20the%207%20most%20likely%20reasons%20a%20backtest%20of%20it%20would%20look%20better%20than%20reality%20%28look-ahead%2C%20survivorship%2C%20costs%2C%20capacity%2C%20data-mining%2C%20regime%20change%2C%20crowding%29%20and%20give%20me%20a%20concrete%20test%20for%20each.) |
| Research variations worth testing | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Give%20me%205%20sensible%20research%20variations%20of%20the%20%22Optimal%20execution%20%28VWAP%20%2F%20implementation%20shortfall%29%22%20strategy%20%28https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fmarket-microstructure%2Foptimal-execution.md%29%20that%20I%20could%20test%2C%20ranked%20by%20how%20likely%20they%20are%20to%20be%20robust%20rather%20than%20overfit%2C%20and%20say%20what%20result%20would%20make%20me%20reject%20each%20one.) |

## 📘 Learn the maths behind it (free, interactive 3D on hft.md)

- [Square-root impact](https://hft.md/formulas/market-making/square-root-impact/)
- [VWAP](https://hft.md/formulas/market-making/vwap/)
- [Implementation shortfall](https://hft.md/formulas/market-making/implementation-shortfall/)
- [Kyle's lambda](https://hft.md/formulas/market-making/kyle-lambda/)
- [All 94 quant formulas](https://hft.md/formulas/) · [The full 21-lesson course](https://hft.md/learn/)

## 📄 Original research

Almgren, R. & Chriss, N. (2001). *Optimal Execution of Portfolio Transactions.* Journal of Risk, 3(2).

<sub>Search the title on Google Scholar or SSRN for a free version. Ask GPT-6.3 Astra to summarise it with the [strategy-from-paper workflow](../../astra/workflows.md#2-paper--rules).</sub>

## 🔗 Related strategies

[Market making (Avellaneda–Stoikov)](market-making.md) · [Order-flow / order-book imbalance](order-book-imbalance.md) · [Prediction-market mispricing](prediction-market-mispricing.md)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

> [!CAUTION]
> Educational content, not financial advice. Past performance in papers and backtests does not guarantee future results. Paper-trade first.

---

<div align="center">

**[🗺️ Learning map](../../learning-map/README.md)** · **[🏠 Home](../../README.md)** · **[📈 Strategies](../../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../../zh-CN/strategies/market-microstructure/optimal-execution.md) · [日本語](../../ja/strategies/market-microstructure/optimal-execution.md)</sub>

</div>
