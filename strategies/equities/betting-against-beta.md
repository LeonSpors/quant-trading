<sub>[Strategies](../README.md) › [📊 Equities](README.md)</sub>

# Betting against beta

> **Lever up the low-beta stocks, short the high-beta ones.**

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Read%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fequities%2Fbetting-against-beta.md%20and%20teach%20me%20the%20%22Betting%20against%20beta%22%20trading%20strategy%20like%20I%27m%20a%20smart%2015-year-old.%20Use%20one%20concrete%20numeric%20example%2C%20explain%20why%20it%20might%20work%20and%20how%20it%20fails%2C%20then%20quiz%20me%20with%203%20questions%20one%20at%20a%20time%20and%20wait%20for%20my%20answers.)

| Level | Holding period | Markets | Runnable code |
|---|---|---|---|
| 🔴 Advanced | Monthly | Stocks, also bonds and countries | [`code/strategies/betting_against_beta.py`](../../code/strategies/betting_against_beta.py) |

## 💡 The idea in plain English

Like low-volatility, but measured with beta (how much a stock moves with the market). Low-beta stocks earn more than CAPM predicts and high-beta stocks earn less. The strategy goes long low-beta and short high-beta, scaling each side so the portfolio has zero market beta.

## 🤔 Why might it work?

- Leverage-constrained investors overpay for high-beta assets, flattening the risk–return line.

## 📐 The rules

1. Estimate each stock's beta over 1 year of daily data (shrink toward 1 to reduce noise).
2. Long the low-beta third, short the high-beta third.
3. Scale the long leg up and the short leg down so each has beta 1, so the net beta is 0.

## 🗂️ Data you need

- Daily prices for stocks and a market index

## ⚠️ How it fails (read this twice)

- Requires leverage on the long side and shorting, which bring borrowing costs and margin calls.
- Beta estimates are noisy; results are sensitive to how you estimate them.

## 🧪 Run it yourself

```bash
git clone https://github.com/maxdeg0/awesome-astra-trading && cd awesome-astra-trading
pip install -r code/requirements.txt
python code/strategies/betting_against_beta.py            # real data from Yahoo Finance
python code/strategies/betting_against_beta.py --synthetic # offline, random data (a good strategy should NOT shine here)
python code/strategies/betting_against_beta.py --plot      # save an equity curve PNG
```

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=Run%20python%20code%2Fstrategies%2Fbetting_against_beta.py%20--synthetic%2C%20then%20read%20strategies%2Fequities%2Fbetting-against-beta.md%20and%20explain%20the%20output%20table%20to%20me.%20Then%20suggest%20one%20honest%20robustness%20test%2C%20implement%20it%2C%20and%20run%20it.&repo=MAXdeg0%2Fawesome-astra-trading)

<sub>Opens this repo in GPT-6.3 Astra with the prompt ready. Review it, then press enter.</sub>

## 🤖 Learn it with GPT-6.3 Astra: one click each

| What you want | Click |
|---|---|
| Explain it simply + quiz me | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Read%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fequities%2Fbetting-against-beta.md%20and%20teach%20me%20the%20%22Betting%20against%20beta%22%20trading%20strategy%20like%20I%27m%20a%20smart%2015-year-old.%20Use%20one%20concrete%20numeric%20example%2C%20explain%20why%20it%20might%20work%20and%20how%20it%20fails%2C%20then%20quiz%20me%20with%203%20questions%20one%20at%20a%20time%20and%20wait%20for%20my%20answers.) |
| Write the full Python backtest | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Using%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fequities%2Fbetting-against-beta.md%20as%20the%20spec%2C%20write%20a%20complete%2C%20runnable%20Python%20backtest%20of%20%22Betting%20against%20beta%22%20with%20pandas%20and%20yfinance.%20Rules%3A%20signals%20use%20only%20past%20data%2C%20trades%20execute%20next%20bar%2C%20include%2010%20bps%20costs%2C%20report%20CAGR%2C%20Sharpe%2C%20max%20drawdown%20and%20turnover%20for%20the%20full%20sample%20and%20an%20untouched%20last-30%25%20hold-out.%20Explain%20each%20block%20of%20code.) |
| Tear it apart like a skeptical PM | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Act%20as%20a%20skeptical%20quant%20reviewer.%20For%20the%20%22Betting%20against%20beta%22%20strategy%20described%20at%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fequities%2Fbetting-against-beta.md%3A%20list%20the%207%20most%20likely%20reasons%20a%20backtest%20of%20it%20would%20look%20better%20than%20reality%20%28look-ahead%2C%20survivorship%2C%20costs%2C%20capacity%2C%20data-mining%2C%20regime%20change%2C%20crowding%29%20and%20give%20me%20a%20concrete%20test%20for%20each.) |
| Research variations worth testing | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=Give%20me%205%20sensible%20research%20variations%20of%20the%20%22Betting%20against%20beta%22%20strategy%20%28https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fstrategies%2Fequities%2Fbetting-against-beta.md%29%20that%20I%20could%20test%2C%20ranked%20by%20how%20likely%20they%20are%20to%20be%20robust%20rather%20than%20overfit%2C%20and%20say%20what%20result%20would%20make%20me%20reject%20each%20one.) |

## 📘 Learn the maths behind it (free, interactive 3D on hft.md)

- [Beta](https://hft.md/formulas/risk/beta/)
- [CAPM](https://hft.md/formulas/risk/capm/)
- [OLS slope](https://hft.md/formulas/regression/ols-slope/)
- [All 94 quant formulas](https://hft.md/formulas/) · [The full 21-lesson course](https://hft.md/learn/)

## 📄 Original research

Frazzini, A. & Pedersen, L. H. (2014). *Betting Against Beta.* Journal of Financial Economics, 111(1).

<sub>Search the title on Google Scholar or SSRN for a free version. Ask GPT-6.3 Astra to summarise it with the [strategy-from-paper workflow](../../astra/workflows.md#2-paper--rules).</sub>

## 🔗 Related strategies

[Cross-sectional momentum](cross-sectional-momentum.md) · [Short-term reversal](short-term-reversal.md) · [Value (book-to-market)](value-book-to-market.md) · [Size (small-cap premium)](size-small-caps.md) · [Low-volatility anomaly](low-volatility.md) · [Quality / gross profitability](quality-profitability.md) · [Piotroski F-score](piotroski-f-score.md) · [Accrual anomaly](accrual-anomaly.md) · [Asset-growth effect](asset-growth.md) · [52-week-high momentum](52-week-high.md) · [Post-earnings announcement drift (PEAD)](post-earnings-drift.md) · [Earnings-announcement premium](earnings-announcement-premium.md) · [Residual momentum](residual-momentum.md) · [Industry / sector momentum](industry-momentum.md) · [Turn-of-the-month effect](turn-of-the-month.md) · [Overnight vs intraday returns](overnight-vs-intraday.md) · [Pairs trading](pairs-trading.md) · [Statistical arbitrage with PCA](pca-statistical-arbitrage.md) · [Short-interest signal](short-interest.md)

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

<sub>🌐 English · [简体中文](../../zh-CN/strategies/equities/betting-against-beta.md) · [日本語](../../ja/strategies/equities/betting-against-beta.md)</sub>

</div>
