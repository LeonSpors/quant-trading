# 🗺️ The Learning Map

Seven stages from zero to running a strategy safely. Each stage lists **what to learn**, **where to learn it** (this repo + the free 3D lessons on [hft.md](https://hft.md)), **a GPT-6.3 Astra prompt to learn faster**, and a **checkpoint** so you know when to move on.

> [!TIP]
> Short on time? Follow the **[30-day plan](30-day-plan.md)**: one focused hour a day.

```mermaid
flowchart TD
    S0[Stage 0 · Orientation] --> S1[Stage 1 · Maths]
    S1 --> S2[Stage 2 · Markets & data]
    S2 --> S3[Stage 3 · Strategies]
    S3 --> S4[Stage 4 · Backtesting]
    S4 --> S5[Stage 5 · Risk & sizing]
    S5 --> S6[Stage 6 · GPT-6.3 Astra research desk]
    S6 --> S7[Stage 7 · Paper → live]
    S1 -.-> IP[🎯 Interview prep]
    S3 -.-> OC[🪙 On-chain quant]
```

| Stage | Time | You'll be able to… |
|---|---|---|
| [0 · Orientation](#stage-0--orientation-day-1) | 1 day | Explain what systematic trading is and isn't |
| [1 · Maths](#stage-1--the-maths-you-actually-need-weeks-12) | 2 weeks | Reason with expected value, variance, correlation, regression |
| [2 · Markets & data](#stage-2--markets-and-data-week-3) | 1 week | Load prices, compute returns, avoid basic data traps |
| [3 · Strategies](#stage-3--strategies-weeks-45) | 2 weeks | Explain the main strategy families and why they might pay |
| [4 · Backtesting](#stage-4--backtesting-without-lying-week-6) | 1 week | Run a backtest that doesn't lie to you |
| [5 · Risk & sizing](#stage-5--risk-and-position-sizing-week-7) | 1 week | Size positions so a bad streak can't wipe you out |
| [6 · GPT-6.3 Astra research desk](#stage-6--your-gpt-63-astra-research-desk-week-8) | 1 week | Use GPT-6.3 Astra to go from idea to tested spec |
| [7 · Paper → live](#stage-7--paper-trading-then-small-and-live-ongoing) | Ongoing | Paper-trade with guardrails, then go small and live |

---

## Stage 0 · Orientation (day 1)

**Goal:** understand the game before learning the moves.

- Systematic trading = writing down rules and following them, instead of trading on gut feel.
- An “edge” is a small, repeatable advantage **after costs**. Most published edges are smaller than they look.
- Your biggest risks early on are **fooling yourself** (bad backtests) and **over-sizing** (blowing up), not picking the “wrong” strategy.

**Read:** [Strategy families at a glance](../strategies/README.md#families-at-a-glance) · [The 12 backtesting pitfalls](../backtesting/pitfalls.md) (skim) · [Glossary](../glossary.md)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=I%27m%20brand%20new%20to%20quantitative%20trading.%20In%20under%20600%20words%20explain%3A%20what%20systematic%20trading%20is%2C%20what%20an%20%22edge%22%20is%2C%20why%20most%20retail%20traders%20lose%20money%2C%20and%20the%205%20most%20important%20habits%20of%20people%20who%20survive%20long%20enough%20to%20get%20good.%20Use%20plain%20English%20and%20one%20analogy.)

✅ **Checkpoint:** you can explain, in two sentences, why a strategy that made 40% a year in a backtest is probably not going to make 40% a year live.

---

## Stage 1 · The maths you actually need (weeks 1–2)

**Goal:** probability and statistics intuition, not a maths degree.

| Topic | Read here | Interactive lesson (hft.md) |
|---|---|---|
| Bayes' theorem | [Probability](../foundations/probability.md#bayes-theorem) | [Lesson 01](https://hft.md/learn/bayes/) |
| Expected value | [Probability](../foundations/probability.md#expected-value) | [Lesson 02](https://hft.md/learn/expectation/) |
| Variance & volatility | [Probability](../foundations/probability.md#variance-and-volatility) | [Lesson 03](https://hft.md/learn/variance/) |
| Distributions & fat tails | [Probability](../foundations/probability.md#distributions-and-fat-tails) | [Lesson 04](https://hft.md/learn/distributions/) |
| Correlation | [Probability](../foundations/probability.md#correlation) | [Lesson 05](https://hft.md/learn/correlation/) |
| Law of large numbers & CLT | [Statistics](../foundations/statistics.md#law-of-large-numbers-and-the-clt) | [Lesson 06](https://hft.md/learn/lln-clt/) |
| Confidence intervals & t-stats | [Statistics](../foundations/statistics.md#confidence-intervals-and-t-statistics) | [Lesson 07](https://hft.md/learn/confidence-intervals/) |
| Regression | [Statistics](../foundations/statistics.md#regression) | [Lesson 10](https://hft.md/learn/regression/) |

Optional deeper: [time series](../foundations/time-series.md) · [machine learning](../foundations/machine-learning.md) · [options maths](../foundations/options-math.md) · [all 94 formulas in 3D](https://hft.md/formulas/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Be%20my%20probability%20tutor%20for%20trading.%20Give%20me%2010%20short%20problems%20that%20build%20from%20coin%20flips%20to%20expected%20value%20of%20a%20trade%20with%20costs%2C%20to%20variance%20of%20a%20portfolio%20of%20two%20correlated%20assets.%20Give%20one%20problem%20at%20a%20time%2C%20wait%20for%20my%20answer%2C%20then%20explain%20the%20solution%20and%20the%20trading%20intuition.)

✅ **Checkpoint:** you can compute the expected value of a bet, explain why volatility scales with √time, and say what a t-stat of 1.0 vs 3.0 means.

---

## Stage 2 · Markets and data (week 3)

**Goal:** know your instruments and get clean data into Python.

- Instruments: stocks, ETFs, futures, options, FX, perpetual swaps. What you're actually buying.
- Simple vs log returns, adjusted prices, splits and dividends ([hft.md formula](https://hft.md/formulas/time-series/simple-vs-log-returns/))
- Free data: [data sources](../tools/data-sources.md) · Brokers/APIs: [brokers & APIs](../tools/brokers-and-apis.md)
- Set up Python: [code/README.md](../code/README.md)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Write%20a%20beginner-friendly%20Python%20script%20using%20yfinance%20and%20pandas%20that%20downloads%2010%20years%20of%20daily%20prices%20for%20SPY%2C%20TLT%20and%20GLD%2C%20computes%20daily%20simple%20and%20log%20returns%2C%20annualised%20volatility%2C%20the%20correlation%20matrix%20and%20the%20max%20drawdown%20of%20each%2C%20and%20prints%20a%20tidy%20table.%20Explain%20each%20line%20in%20a%20comment.%20Then%20list%205%20data%20traps%20%28adjustments%2C%20gaps%2C%20survivorship...%29%20I%20should%20watch%20for.)

✅ **Checkpoint:** you can download prices, compute returns, volatility, correlation and drawdown, and you know why using unadjusted prices breaks a backtest.

---

## Stage 3 · Strategies (weeks 4–5)

**Goal:** understand *why* strategies pay, not just *what* they do.

Study these six first (they cover most families):

1. [Time-series momentum](../strategies/multi-asset/time-series-momentum.md): trend
2. [Cross-sectional momentum](../strategies/equities/cross-sectional-momentum.md): relative strength
3. [Value](../strategies/equities/value-book-to-market.md): cheapness
4. [Low volatility](../strategies/equities/low-volatility.md): defensive
5. [FX carry](../strategies/currencies/fx-carry.md): carry / crash risk
6. [Pairs trading](../strategies/equities/pairs-trading.md): relative value

Then browse the [full library of 44](../strategies/README.md). Run the code for any that has ✅.

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Explain%20the%20difference%20between%20risk-premium%20strategies%20%28you%20get%20paid%20for%20bearing%20a%20risk%29%2C%20behavioural%20anomalies%20%28you%20exploit%20others%27%20mistakes%29%20and%20structural%20edges%20%28you%20get%20paid%20for%20providing%20a%20service%20like%20liquidity%29.%20Give%203%20examples%20of%20each%20from%20quant%20trading%2C%20and%20for%20each%20explain%20what%20would%20make%20the%20edge%20disappear.)

✅ **Checkpoint:** for any strategy page you can say who is on the other side of the trade and why they're willing to lose.

---

## Stage 4 · Backtesting without lying (week 6)

**Goal:** a backtest you'd bet your own money on believing.

- Read: [the 12 pitfalls](../backtesting/pitfalls.md) → [metrics](../backtesting/metrics.md) → [pre-flight checklist](../backtesting/checklist.md)
- Run: `python code/strategies/momentum_cross_sectional.py --synthetic`, then try a strategy on random data. If it looks great there, something is wrong.
- Maths: [Lesson 09 · Bias–variance](https://hft.md/learn/bias-variance/) (why overfitting happens)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=I%27ll%20paste%20a%20backtest%20result%20and%20my%20code.%20Act%20as%20a%20hostile%20reviewer%20at%20a%20quant%20fund.%20Check%20for%20look-ahead%20bias%2C%20survivorship%20bias%2C%20unrealistic%20fills%2C%20missing%20costs%2C%20data-snooping%20and%20too-short%20samples.%20Give%20me%20a%20verdict%20%28pass%20%2F%20fix%20%2F%20reject%29%20and%20the%203%20tests%20I%20must%20run%20next.%20Wait%20for%20me%20to%20paste.)

✅ **Checkpoint:** you can list 8 ways a backtest lies, and your own backtests use next-bar execution, costs and a hold-out.

---

## Stage 5 · Risk and position sizing (week 7)

**Goal:** survive. Returns come later.

- Read: [position sizing](../risk/position-sizing.md) · [Kelly criterion](../risk/kelly.md) · [drawdowns & crashes](../risk/drawdowns-and-crashes.md)
- Maths: [Lesson 20 · Kelly](https://hft.md/learn/kelly/) · [risk of ruin](https://hft.md/formulas/risk/risk-of-ruin/) · [how elite funds survive crashes](https://hft.md/crash/)
- Run: `python code/strategies/volatility_targeting.py --synthetic`

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=My%20account%20is%20%2410%2C000.%20Teach%20me%20fixed-fractional%20sizing%2C%20volatility-based%20sizing%20and%20half-Kelly%20with%20a%20worked%20numeric%20example%20for%20a%20strategy%20with%20a%2055%25%20win%20rate%2C%20average%20win%201.2R%20and%20average%20loss%201R.%20Show%20the%20risk%20of%20a%2030%25%20drawdown%20under%20each%2C%20and%20recommend%20a%20sane%20default%20for%20a%20beginner.)

✅ **Checkpoint:** you know your max loss per trade, per day and in total before placing anything, and why full Kelly is too aggressive.

---

## Stage 6 · Your GPT-6.3 Astra research desk (week 8)

**Goal:** use GPT-6.3 Astra as a research assistant without letting it hurt you.

- [Getting started with GPT-6.3 Astra](../astra/getting-started.md) → [workflows](../astra/workflows.md) → [prompts](../astra/prompts.md)
- Add data/broker tools: [MCP servers](../astra/mcp-skills-agents.md) (curated from [quants.md](https://quants.md))
- Install guardrails **before** connecting any broker: [guardrails](../astra/guardrails.md)
- Drop the [AGENTS.md template](../astra/templates/AGENTS.md) into your project

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=Read%20astra%2Fworkflows.md.%20Then%20take%20me%20through%20workflow%201%20%28idea%20to%20spec%29%20for%20a%20simple%20trend-following%20idea%20on%20SPY%2C%20TLT%20and%20GLD.%20Ask%20me%20one%20question%20at%20a%20time%2C%20write%20the%20spec%20to%20my-strategy-spec.md%2C%20and%20then%20implement%20and%20run%20the%20backtest%20in%20a%20new%20file%20using%20code%2Fqtlib.py.&repo=MAXdeg0%2Fawesome-astra-trading)

✅ **Checkpoint:** you've turned a one-line idea into a written spec, a backtest with a hold-out, and a skeptic review, all inside GPT-6.3 Astra.

---

## Stage 7 · Paper trading, then small and live (ongoing)

**Goal:** discover the gap between backtest and reality without paying much for it.

- Paper-trade for at least a few weeks (or 30+ trades). Compare fills and slippage with your backtest assumptions.
- Go live with a size so small the outcome doesn't matter emotionally. Scale only when live matches paper.

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Write%20me%20a%20paper-trading%20to%20live-trading%20graduation%20checklist%20for%20a%20systematic%20strategy%3A%20what%20to%20measure%20during%20paper%20trading%2C%20minimum%20sample%20size%2C%20which%20differences%20vs%20the%20backtest%20are%20acceptable%2C%20kill-switch%20rules%2C%20and%20the%20exact%20conditions%20under%20which%20I%27m%20allowed%20to%20double%20my%20size.)

✅ **Checkpoint:** you have written exit criteria (when to stop the strategy) **before** going live.

---

## 🎯 Side quest: quant interviews

Going for Jane Street, Citadel, Optiver, HRT, SIG? → **[Interview prep](../interview-prep/README.md)** plus the [hft.md question bank](https://hft.md/questions/) (50 real questions with simulators) and the [Jane Street resource list](https://hft.md/jane-street/).

## 🪙 Side quest: on-chain quant

Crypto native? → **[On-chain quant](../onchain/README.md)**: funding, basis, AMMs, MEV, on-chain data and prediction markets.

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/learning-map/README.md) · [日本語](../ja/learning-map/README.md)</sub>

</div>
