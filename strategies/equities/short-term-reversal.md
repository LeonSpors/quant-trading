<sub>[Strategies](../README.md) › [📊 Equities](README.md)</sub>

# Short-term reversal

> **Last week's losers bounce, last week's winners give back.**

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Read%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fequities%2Fshort-term-reversal.md%20and%20teach%20me%20the%20%22Short-term%20reversal%22%20trading%20strategy%20like%20I%27m%20a%20smart%2015-year-old.%20Use%20one%20concrete%20numeric%20example%2C%20explain%20why%20it%20might%20work%20and%20how%20it%20fails%2C%20then%20quiz%20me%20with%203%20questions%20one%20at%20a%20time%20and%20wait%20for%20my%20answers.)

| Level | Holding period | Markets | Runnable code |
|---|---|---|---|
| 🟡 Intermediate | Weekly | Large liquid stocks | [`code/strategies/short_term_reversal.py`](../../code/strategies/short_term_reversal.py) |

## 💡 The idea in plain English

Over very short horizons (a week to a month) the effect flips: stocks that fell the most tend to recover a little and those that jumped tend to slip. The strategy buys the losers and shorts the winners, betting on that snap-back.

## 🤔 Why might it work?

- Part of a big move is often temporary price pressure from a large buyer or seller, not new information.
- Market makers who absorb that flow demand a reward for providing liquidity, and this is that reward.

## 📐 The rules

1. Each week, rank stocks by their past 5-day return.
2. Long the bottom 20%, short the top 20%, equal weight.
3. Hold one week; skip names with earnings or big news if you can (news-driven moves reverse less).

## 🗂️ Data you need

- Daily prices
- Ideally bid–ask spreads, because costs decide whether this works

## ⚠️ How it fails (read this twice)

- The gross edge is small and turnover is huge, so at realistic costs it can disappear completely. The script lets you try `--cost-bps 0` vs `30`.
- It suffers in high-volatility selloffs when losers keep falling.

## 🧪 Run it yourself

```bash
git clone https://github.com/maxdeg0/awesome-astra-trading && cd awesome-astra-trading
pip install -r code/requirements.txt
python code/strategies/short_term_reversal.py            # real data from Yahoo Finance
python code/strategies/short_term_reversal.py --synthetic # offline, random data (a good strategy should NOT shine here)
python code/strategies/short_term_reversal.py --plot      # save an equity curve PNG
```

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=Run%20python%20code%2Fstrategies%2Fshort_term_reversal.py%20--synthetic%2C%20then%20read%20strategies%2Fequities%2Fshort-term-reversal.md%20and%20explain%20the%20output%20table%20to%20me.%20Then%20suggest%20one%20honest%20robustness%20test%2C%20implement%20it%2C%20and%20run%20it.&repo=MAXdeg0%2Fawesome-astra-trading)

<sub>Opens this repo in GPT-6.3 Astra with the prompt ready. Review it, then press enter.</sub>

## 🤖 Learn it with GPT-6.3 Astra: one click each

| What you want | Click |
|---|---|
| Explain it simply + quiz me | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Read%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fequities%2Fshort-term-reversal.md%20and%20teach%20me%20the%20%22Short-term%20reversal%22%20trading%20strategy%20like%20I%27m%20a%20smart%2015-year-old.%20Use%20one%20concrete%20numeric%20example%2C%20explain%20why%20it%20might%20work%20and%20how%20it%20fails%2C%20then%20quiz%20me%20with%203%20questions%20one%20at%20a%20time%20and%20wait%20for%20my%20answers.) |
| Write the full Python backtest | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Using%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fequities%2Fshort-term-reversal.md%20as%20the%20spec%2C%20write%20a%20complete%2C%20runnable%20Python%20backtest%20of%20%22Short-term%20reversal%22%20with%20pandas%20and%20yfinance.%20Rules%3A%20signals%20use%20only%20past%20data%2C%20trades%20execute%20next%20bar%2C%20include%2010%20bps%20costs%2C%20report%20CAGR%2C%20Sharpe%2C%20max%20drawdown%20and%20turnover%20for%20the%20full%20sample%20and%20an%20untouched%20last-30%25%20hold-out.%20Explain%20each%20block%20of%20code.) |
| Tear it apart like a skeptical PM | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Act%20as%20a%20skeptical%20quant%20reviewer.%20For%20the%20%22Short-term%20reversal%22%20strategy%20described%20at%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fequities%2Fshort-term-reversal.md%3A%20list%20the%207%20most%20likely%20reasons%20a%20backtest%20of%20it%20would%20look%20better%20than%20reality%20%28look-ahead%2C%20survivorship%2C%20costs%2C%20capacity%2C%20data-mining%2C%20regime%20change%2C%20crowding%29%20and%20give%20me%20a%20concrete%20test%20for%20each.) |
| Research variations worth testing | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Give%20me%205%20sensible%20research%20variations%20of%20the%20%22Short-term%20reversal%22%20strategy%20%28https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fequities%2Fshort-term-reversal.md%29%20that%20I%20could%20test%2C%20ranked%20by%20how%20likely%20they%20are%20to%20be%20robust%20rather%20than%20overfit%2C%20and%20say%20what%20result%20would%20make%20me%20reject%20each%20one.) |

## 📘 Learn the maths behind it (free, interactive 3D on hft.md)

- [Mean-reversion half-life](https://hft.md/formulas/time-series/mean-reversion-half-life/)
- [AR(1) model](https://hft.md/formulas/time-series/ar1/)
- [Square-root impact](https://hft.md/formulas/market-making/square-root-impact/)
- [All 94 quant formulas](https://hft.md/formulas/) · [The full 21-lesson course](https://hft.md/learn/)

## 📄 Original research

Jegadeesh, N. (1990). *Evidence of Predictable Behavior of Security Returns.* Journal of Finance, 45(3). Also Lehmann, B. (1990), Quarterly Journal of Economics.

<sub>Search the title on Google Scholar or SSRN for a free version. Ask GPT-6.3 Astra to summarise it with the [strategy-from-paper workflow](../../astra/workflows.md#2-paper--rules).</sub>

## 🔗 Related strategies

[Cross-sectional momentum](cross-sectional-momentum.md) · [Value (book-to-market)](value-book-to-market.md) · [Size (small-cap premium)](size-small-caps.md) · [Low-volatility anomaly](low-volatility.md) · [Betting against beta](betting-against-beta.md) · [Quality / gross profitability](quality-profitability.md) · [Piotroski F-score](piotroski-f-score.md) · [Accrual anomaly](accrual-anomaly.md) · [Asset-growth effect](asset-growth.md) · [52-week-high momentum](52-week-high.md) · [Post-earnings announcement drift (PEAD)](post-earnings-drift.md) · [Earnings-announcement premium](earnings-announcement-premium.md) · [Residual momentum](residual-momentum.md) · [Industry / sector momentum](industry-momentum.md) · [Turn-of-the-month effect](turn-of-the-month.md) · [Overnight vs intraday returns](overnight-vs-intraday.md) · [Pairs trading](pairs-trading.md) · [Statistical arbitrage with PCA](pca-statistical-arbitrage.md) · [Short-interest signal](short-interest.md)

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

<sub>🌐 English · [简体中文](../../zh-CN/strategies/equities/short-term-reversal.md) · [日本語](../../ja/strategies/equities/short-term-reversal.md)</sub>

</div>
