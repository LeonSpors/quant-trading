# 📅 The 30-Day Plan

One focused hour a day. Each day has **one thing to read or watch**, **one thing to do**, and usually **one GPT-6.3 Astra button** to learn faster. Tick the boxes as you go (fork the repo and edit this file, or copy it into your notes).

> [!NOTE]
> Fell behind? Skip ahead. Momentum beats perfection. The full reference is the [learning map](README.md).

## Week 1 · Probability intuition

- [ ] **Day 1**: Read [Stage 0](README.md#stage-0--orientation-day-1). Write down in one paragraph why you want to learn this.
- [ ] **Day 2**: [Bayes' theorem](https://hft.md/learn/bayes/) on hft.md. Do the “make your guess” puzzle on the [hft.md home page](https://hft.md).
- [ ] **Day 3**: [Expected value](https://hft.md/learn/expectation/). [![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=Give%20me%205%20trading-flavoured%20expected%20value%20problems%2C%20one%20at%20a%20time%2C%20including%20costs.%20Wait%20for%20my%20answer%20each%20time.)
- [ ] **Day 4**: [Variance](https://hft.md/learn/variance/) and [why volatility scales with √t](https://hft.md/formulas/time-series/volatility-scaling/).
- [ ] **Day 5**: [Distributions](https://hft.md/learn/distributions/). Read [fat tails](../foundations/probability.md#distributions-and-fat-tails).
- [ ] **Day 6**: [Correlation](https://hft.md/learn/correlation/). Read [diversification](https://hft.md/formulas/risk/diversification/).
- [ ] **Day 7**: Review. [![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=Quiz%20me%20with%2010%20mixed%20questions%20on%20Bayes%2C%20expected%20value%2C%20variance%2C%20distributions%20and%20correlation%20for%20trading.%20One%20at%20a%20time%3B%20keep%20score.)

## Week 2 · Statistics & Python

- [ ] **Day 8**: Install Python and run your first script: [code/README.md](../code/README.md).
- [ ] **Day 9**: [LLN & CLT](https://hft.md/learn/lln-clt/). Why one lucky year proves nothing.
- [ ] **Day 10**: [Confidence intervals](https://hft.md/learn/confidence-intervals/) + [t-statistic](https://hft.md/formulas/statistics/t-statistic/).
- [ ] **Day 11**: [Regression](https://hft.md/learn/regression/). Compute a stock's beta in Python.
- [ ] **Day 12**: Data day: [data sources](../tools/data-sources.md). Download SPY, TLT, GLD; compute returns, vol, correlation, drawdown.
- [ ] **Day 13**: [Time series basics](../foundations/time-series.md): autocorrelation, mean reversion, volatility clustering.
- [ ] **Day 14**: Review and rest. Skim the [glossary](../glossary.md).

## Week 3 · Strategies

- [ ] **Day 15**: [Strategy families](../strategies/README.md#families-at-a-glance). Who is on the other side of each trade?
- [ ] **Day 16**: [Time-series momentum](../strategies/multi-asset/time-series-momentum.md). Run `python code/strategies/time_series_momentum.py`.
- [ ] **Day 17**: [Cross-sectional momentum](../strategies/equities/cross-sectional-momentum.md). Run its script.
- [ ] **Day 18**: [Value](../strategies/equities/value-book-to-market.md) + [quality](../strategies/equities/quality-profitability.md).
- [ ] **Day 19**: [Low volatility](../strategies/equities/low-volatility.md). Run its script; compare Sharpe, not CAGR.
- [ ] **Day 20**: [FX carry](../strategies/currencies/fx-carry.md) + [vol risk premium](../strategies/options-volatility/volatility-risk-premium.md): “selling insurance”.
- [ ] **Day 21**: [Pairs trading](../strategies/equities/pairs-trading.md). Run it on two tickers you choose.

## Week 4 · Backtesting, risk, GPT-6.3 Astra

- [ ] **Day 22**: [The 12 backtesting pitfalls](../backtesting/pitfalls.md).
- [ ] **Day 23**: [Metrics that matter](../backtesting/metrics.md). Run any strategy with `--synthetic`. Does it “work” on noise?
- [ ] **Day 24**: [Pre-flight checklist](../backtesting/checklist.md). Apply it to one script.
- [ ] **Day 25**: [Position sizing](../risk/position-sizing.md) + [Kelly](../risk/kelly.md) + [hft.md Kelly lesson](https://hft.md/learn/kelly/).
- [ ] **Day 26**: [Drawdowns & crashes](../risk/drawdowns-and-crashes.md) + [hft.md crash guide](https://hft.md/crash/).
- [ ] **Day 27**: [GPT-6.3 Astra setup](../astra/getting-started.md). Open this repo in GPT-6.3 Astra and try `/learn`.
- [ ] **Day 28**: [Workflow: idea → spec → backtest](../astra/workflows.md). Write the spec for your own idea.
- [ ] **Day 29**: Backtest your idea with a hold-out. Ask the skeptic: [![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=Act%20as%20a%20hostile%20quant%20reviewer.%20I%27ll%20paste%20my%20backtest%20code%20and%20results%3B%20give%20pass%2Ffix%2Freject%20with%20reasons%20and%20the%20next%203%20tests%20to%20run.)
- [ ] **Day 30**: Write your rules for paper trading: max loss per day, exit criteria, what would prove you wrong. 🎉

**Finished?** Post your Day-30 backtest chart on 𝕏 and tag **[@MAXdeg0](https://x.com/MAXdeg0)**. I share the good ones.

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/learning-map/30-day-plan.md) · [日本語](../ja/learning-map/30-day-plan.md)</sub>

</div>
