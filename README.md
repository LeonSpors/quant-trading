<div align="center">

**English** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

<a href="https://github.com/maxdeg0/awesome-astra-trading">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.png">
    <img alt="Awesome GPT-6.3 Astra Trading: turn GPT-6.3 Astra into a 24/7 autonomous quant trader. 44 strategies, 13 runnable backtests, 100 Astra prompts. By @MAXdeg0" src="assets/banner-light.png" width="100%">
  </picture>
</a>

<br/>

[![Awesome](https://awesome.re/badge-flat2.svg)](https://github.com/maxdeg0/awesome-astra-trading)
[![Stars](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&logo=github&color=10A37F)](https://github.com/maxdeg0/awesome-astra-trading/stargazers)
[![Strategies](https://img.shields.io/badge/strategies-44-10A37F?style=flat-square)](strategies/README.md)
[![Backtests](https://img.shields.io/badge/runnable_backtests-13-10A37F?style=flat-square&logo=python&logoColor=white)](code/README.md)
[![Prompts](https://img.shields.io/badge/Astra_prompts-100-10A37F?style=flat-square)](astra/prompts.md)
[![License](https://img.shields.io/badge/license-MIT_%2B_CC_BY_4.0-0F172A?style=flat-square)](LICENSE)

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0)
[![MAXI YouTube](https://img.shields.io/badge/MAXI-YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@Maxdeg0_12)
[![Telegram](https://img.shields.io/badge/Telegram-max__lab__1-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/max_lab_1)

**[🗺️ Learning map](learning-map/README.md)** &nbsp;·&nbsp;
**[📈 Strategies](strategies/README.md)** &nbsp;·&nbsp;
**[🧪 Code](code/README.md)** &nbsp;·&nbsp;
**[🤖 GPT-6.3 Astra](astra/README.md)** &nbsp;·&nbsp;
**[🧯 Backtesting](backtesting/README.md)** &nbsp;·&nbsp;
**[🪙 On-chain](onchain/README.md)** &nbsp;·&nbsp;
**[🎯 Interviews](interview-prep/README.md)**

<sub>⭐ If this helps you, star the repo so others can find it, and follow <a href="https://x.com/MAXdeg0">@MAXdeg0</a> for a new free resource almost every day.</sub>

</div>

---

## ⚡ What is this?

A free, open-source **course + toolkit** that takes you from “what is a Sharpe ratio?” to designing, testing and safely running systematic trading strategies, **inside GitHub**, with **GPT-6.3 Astra** one click away on every page.

- 🗺️ **A learning map** with 7 stages, a 30-day plan and checkpoints so you always know what to learn next
- 📈 **44 strategies** from published research, rewritten in plain English: idea → why → rules → how it fails → original paper
- 🧪 **13 runnable Python backtests** with no look-ahead, real costs and a hold-out (they even run offline)
- 🤖 **GPT-6.3 Astra for trading**: prompts, workflows, Codex setup, MCP servers and guardrails
- 🧯 **Honest backtesting and risk**: the stuff that keeps you from fooling yourself and blowing up
- 🪙 **On-chain & crypto quant**: funding, basis, AMMs, MEV, prediction markets
- 📘 **The maths in interactive 3D** on **[hft.md](https://hft.md)**, linked exactly where you need it

> [!NOTE]
> **Built for the article** [*How to Turn GPT-6.3 Astra Into a 24/7 Autonomous Trader*](https://x.com/RohOnChain/status/2131731044215013816) by [@RohOnChain](https://x.com/RohOnChain). Its idea: GPT-6.3 Astra researches overnight and kills what it can't prove, plain code trades the survivors, and a risk wall no AI can cross sits in front of every order. This repo is the free, runnable companion that gives that desk its syllabus. It is an independent community project, not affiliated with the author or OpenAI.
>
> | Step in the article | Where it lives here |
> |---|---|
> | Learn how markets actually pay you (spread, liquidity, the four edge families) | [Foundations](foundations/README.md) · [44 strategies](strategies/README.md) |
> | Desk rules: an `AGENTS.md` the agent reads first | [AGENTS.md](AGENTS.md) · [template](astra/templates/AGENTS.md) |
> | The overnight research loop: honest backtest, trial count, a verifier that says no | [Backtesting](backtesting/README.md) · [13 runnable scripts](code/README.md) · [Workflows](astra/workflows.md) |
> | Sizing and the risk wall | [Risk](risk/README.md) · [Guardrails](astra/guardrails.md) |
> | Weekly deep hunt in Persistent mode | [Getting started](astra/getting-started.md) |
> | Paper first, tiny size later, full size last | [Learning map](learning-map/README.md) · [Guardrails](astra/guardrails.md) |

> [!TIP]
> Every **Ask GPT-6.3 Astra** button opens [chatgpt.com](https://chatgpt.com) with a ready-made prompt. Read it, tweak it, press enter. Every **Open in Astra** button opens ChatGPT with a task that points GPT-6.3 Astra at this repo.

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=I%20just%20found%20the%20GitHub%20repo%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%20.%20Read%20its%20README%20and%20learning%20map%2C%20then%20ask%20me%204%20quick%20questions%20%28my%20maths%20level%2C%20coding%20level%2C%20markets%20I%20care%20about%2C%20hours%20per%20week%29%20one%20at%20a%20time.%20Based%20on%20my%20answers%2C%20build%20me%20a%20personalised%20week-by-week%20learning%20plan%20that%20links%20to%20the%20exact%20pages%20of%20the%20repo%20and%20to%20hft.md%20lessons.)

---

## 🧭 Start here: pick your path

| I am… | Start with | Then |
|---|---|---|
| 🌱 **Total beginner** | [Learning map → Stage 0](learning-map/README.md#stage-0--orientation-day-1) | [30-day plan](learning-map/30-day-plan.md) |
| 🧑‍💻 **A coder new to markets** | [Foundations](foundations/README.md) | [Run your first backtest](code/README.md) |
| 📊 **A trader new to quant** | [Strategy library](strategies/README.md) | [Backtesting pitfalls](backtesting/pitfalls.md) |
| 🤖 **Here for GPT-6.3 Astra + trading** | [GPT-6.3 Astra for trading](astra/README.md) | [GPT-6.3 Astra setup](astra/getting-started.md) |
| 🎯 **Preparing for quant interviews** | [Interview prep](interview-prep/README.md) | [hft.md question bank](https://hft.md/questions/) |
| 🪙 **Crypto / on-chain native** | [On-chain quant](onchain/README.md) | [Crypto strategies](strategies/crypto/README.md) |

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=Read%20README.md%20and%20learning-map%2FREADME.md.%20Then%20run%20python%20code%2Fstrategies%2Ftime_series_momentum.py%20--synthetic%20and%20walk%20me%20through%20what%20the%20code%20does%20line%20by%20line%2C%20as%20my%20personal%20quant%20tutor.%20Keep%20explanations%20short%20and%20ask%20me%20a%20question%20after%20each%20step.&repo=MAXdeg0%2Fawesome-astra-trading)

<sub>☝️ Opens this whole repo in GPT-6.3 Astra with a tutor prompt. GPT-6.3 Astra can read every page and run every script.</sub>

---

## 🗺️ The map

```mermaid
flowchart LR
    A[0 · Orientation] --> B[1 · Maths<br/>probability & stats]
    B --> C[2 · Markets<br/>& data]
    C --> D[3 · Strategies<br/>44 ideas]
    D --> E[4 · Backtesting<br/>without lying]
    E --> F[5 · Risk &<br/>position sizing]
    F --> G[6 · GPT-6.3 Astra<br/>research desk]
    G --> H[7 · Paper → live<br/>with guardrails]
    B -.-> I[🎯 Interview prep]
    D -.-> J[🪙 On-chain quant]
```

Full details, checkpoints and links: **[🗺️ learning-map/README.md](learning-map/README.md)**

---

## 📚 Everything in this repo

### 🗺️ Learn
- [Learning map](learning-map/README.md): 7 stages, what to learn, where, and how to know you're done
- [30-day plan](learning-map/30-day-plan.md): one focused hour a day
- [Foundations](foundations/README.md): [probability](foundations/probability.md) · [statistics](foundations/statistics.md) · [time series](foundations/time-series.md) · [machine learning](foundations/machine-learning.md) · [options maths](foundations/options-math.md)
- [Glossary](glossary.md): 90+ terms in plain English, each linked to its formula on hft.md

### 📈 Strategies ([full library](strategies/README.md))
| | | |
|---|---|---|
| [📊 Equities](strategies/equities/README.md) (20) | [🌍 Multi-asset](strategies/multi-asset/README.md) (7) | [🛢️ Commodities](strategies/commodities/README.md) (3) |
| [💱 Currencies](strategies/currencies/README.md) (4) | [🎢 Options & volatility](strategies/options-volatility/README.md) (3) | [🪙 Crypto](strategies/crypto/README.md) (3) |
| [⚡ Microstructure & HFT](strategies/market-microstructure/README.md) (4) | [🧪 Runnable code](code/README.md) (13) | |

### 🧯 Don't fool yourself
- [Backtesting](backtesting/README.md): [the 12 pitfalls](backtesting/pitfalls.md) · [metrics that matter](backtesting/metrics.md) · [pre-flight checklist](backtesting/checklist.md)
- [Risk](risk/README.md): [position sizing](risk/position-sizing.md) · [Kelly criterion](risk/kelly.md) · [drawdowns & crashes](risk/drawdowns-and-crashes.md)

### 🤖 GPT-6.3 Astra for trading
- [Overview](astra/README.md) · [Getting started with GPT-6.3 Astra](astra/getting-started.md) · [100 copy-paste prompts](astra/prompts.md)
- [Research workflows](astra/workflows.md): idea → spec → backtest → walk-forward → paper → live
- [MCP servers](astra/mcp-skills-agents.md) · [Safety guardrails](astra/guardrails.md) · [AGENTS.md template](astra/templates/AGENTS.md)
- Ready-made prompt files for Codex in `.astra/commands/`: `learn` `explain` `backtest` `quiz` `critique`

### 🪙 On-chain & crypto
- [On-chain quant overview](onchain/README.md) · [DeFi & AMMs](onchain/defi-and-amms.md) · [On-chain data](onchain/onchain-data.md) · [Prediction markets](onchain/prediction-markets.md)

### 🧰 Tools & resources
- [Open-source libraries](tools/README.md) · [Data sources](tools/data-sources.md) · [Brokers & APIs](tools/brokers-and-apis.md) · [Free alternatives to paid terminals](tools/free-alternatives.md)
- [Books](learn/books.md) · [Courses & videos](learn/courses-and-videos.md) · [Blogs, newsletters & podcasts](learn/blogs-and-podcasts.md)
- [🎯 Quant interview prep](interview-prep/README.md)

---

## 🌐 The companion sites

| | What it is | Best pages |
|---|---|---|
| **[hft.md](https://hft.md)** | Quant finance in interactive 3D: probability → HFT, 21 lessons, 94 formulas, interview bank | [Course](https://hft.md/learn/) · [Formulas](https://hft.md/formulas/) · [Questions](https://hft.md/questions/) · [Quant shelf (216 books)](https://hft.md/quant-books/) · [Quant Tube](https://hft.md/quant-tube/) · [1,569 AI trading prompts](https://hft.md/prompts/) |

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

## 🙌 Contribute

Found a great paper, tool or mistake? See [CONTRIBUTING.md](CONTRIBUTING.md). PRs that add a strategy page, fix a fact or add a runnable example are very welcome.

## ⭐ Support

If this helped you, **star the repo** (it helps others find it) and **[follow @MAXdeg0 on 𝕏](https://x.com/intent/follow?screen_name=MAXdeg0)** for a new free resource almost every day.

## ⚖️ License & disclaimer

Code: MIT. Written content: CC BY 4.0. Share it, remix it, just credit **@MAXdeg0** with a link back. See [LICENSE](LICENSE) and [DISCLAIMER.md](DISCLAIMER.md). **Nothing here is financial advice.** Trading involves risk of loss; paper-trade first.

<sub>Unofficial community project. Not affiliated with or endorsed by OpenAI. GPT-6.3 Astra, ChatGPT and Codex are trademarks of OpenAI.</sub>

---

<div align="center">

**[🗺️ Learning map](learning-map/README.md)** · **[🏠 Home](README.md)** · **[📈 Strategies](strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)</sub>

</div>
