<sub>[Backtesting](README.md)</sub>

# ✅ Backtest pre-flight checklist

Copy this into your project and tick it honestly before you believe a result.

### Hypothesis
- [ ] I wrote the idea and its economic reason **before** running any test
- [ ] I can name who is on the other side of the trade and why they accept losing
- [ ] Parameters are round/default numbers, or chosen on training data only

### Data
- [ ] Prices are adjusted for splits and dividends
- [ ] Universe is point-in-time (includes delisted/dead assets) or the bias is noted
- [ ] Fundamentals/events are used from their **publication** date
- [ ] I plotted the raw data and checked for bad ticks and gaps
- [ ] Timestamps of all assets are aligned (time zones, market closes)

### Simulation
- [ ] Signals use only past data (rolling/expanding windows)
- [ ] Trades execute on the **next** bar after the signal
- [ ] Every trade pays commission + spread + slippage
- [ ] Shorts pay borrow; leverage/perps pay funding
- [ ] Position sizes are realistic vs daily volume
- [ ] Limit orders fill only when price trades through

### Evaluation
- [ ] I report net **and** gross results
- [ ] I have an untouched hold-out and looked at it once
- [ ] t-stat ≥ 2 (≥ 3 if I tried many variants), and I counted the variants
- [ ] Results hold across sub-periods and neighbouring parameters (a plateau, not a spike)
- [ ] I checked beta/factor exposure, so the “alpha” isn't just market exposure
- [ ] Max drawdown and time under water are ones I'd actually sit through
- [ ] Doubling costs doesn't kill the edge
- [ ] The strategy does **not** look great on random data (`--synthetic`)

### Before paper trading
- [ ] Written kill-switch rules (max drawdown, max daily loss, what proves me wrong)
- [ ] Position-sizing rule decided ([sizing guide](../risk/position-sizing.md))
- [ ] Guardrails installed if GPT-6.3 Astra can reach a broker ([guardrails](../astra/guardrails.md))

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=Read%20backtesting%2Fchecklist.md.%20Then%20audit%20code%2Fstrategies%2Fmomentum_cross_sectional.py%20against%20every%20item%20in%20the%20checklist%2C%20mark%20each%20as%20pass%20%2F%20fail%20%2F%20not%20applicable%20with%20a%20one-line%20reason%2C%20and%20propose%20concrete%20code%20changes%20for%20every%20fail.&repo=MAXdeg0%2Fawesome-astra-trading)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/backtesting/checklist.md) · [日本語](../ja/backtesting/checklist.md)</sub>

</div>
