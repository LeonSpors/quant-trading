<sub>[Foundations](README.md)</sub>

# 🎢 Options maths for traders

Options let you trade volatility, not just direction. You need a handful of ideas, not the full stochastic calculus.

---

## Payoffs

- **Call:** right to buy at strike K → payoff max(S − K, 0)
- **Put:** right to sell at K → payoff max(K − S, 0)
- Buyers have limited loss (the premium); sellers have limited gain and potentially large loss.

📘 [Payoff diagrams (3D)](https://hft.md/formulas/options/payoff/)

## Put–call parity

C − P = S − K·e^(−rT) (European options, no dividends). If this breaks, there's an arbitrage. It also means a call is a put plus stock, minus a bond.

📘 [Put–call parity](https://hft.md/formulas/options/put-call-parity/) · [Forward price](https://hft.md/formulas/options/forward-price/)

## Black–Scholes in one paragraph

Assume the stock follows geometric Brownian motion with constant volatility σ. Then an option can be perfectly hedged by continuously trading the stock, so its price doesn't depend on expected return, only on S, K, T, r and σ. The only unobservable input is **σ**.

📘 [Geometric Brownian motion](https://hft.md/formulas/options/geometric-brownian-motion/) · [Black–Scholes call](https://hft.md/formulas/options/black-scholes-call/) · [put](https://hft.md/formulas/options/black-scholes-put/) · [Binomial tree](https://hft.md/formulas/options/binomial-tree/)

## Implied volatility

Plug the market price into Black–Scholes and solve for σ: that's implied volatility (IV), the market's forecast of future volatility plus a risk premium. Comparing IV with realised volatility is the basis of the [volatility risk premium](../strategies/options-volatility/volatility-risk-premium.md).

📘 [Implied volatility](https://hft.md/formulas/options/implied-volatility/)

## The Greeks

| Greek | Sensitivity to | Trader's meaning |
|---|---|---|
| [Delta](https://hft.md/formulas/options/delta/) | Underlying price | Equivalent shares held; hedge ratio |
| [Gamma](https://hft.md/formulas/options/gamma/) | Change in delta | How fast your hedge goes stale; long gamma loves big moves |
| [Vega](https://hft.md/formulas/options/vega/) | Implied volatility | Your volatility bet |
| [Theta](https://hft.md/formulas/options/theta/) | Time passing | Daily rent paid by option buyers to sellers |
| [Rho](https://hft.md/formulas/options/rho/) | Interest rates | Usually minor for short-dated options |

**Gamma vs theta** is the central trade-off: long options = long gamma, pay theta; short options = collect theta, short gamma. [Gamma scalping](https://hft.md/formulas/options/gamma-scalping/) shows how delta-hedging turns realised volatility into P&L.

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Explain%20options%20Greeks%20to%20me%20using%20one%20running%20example%3A%20a%2030-day%20at-the-money%20call%20on%20a%20%24100%20stock%20with%2020%25%20implied%20volatility.%20Show%20approximate%20delta%2C%20gamma%2C%20vega%20and%20theta%20values%2C%20what%20happens%20to%20my%20P%26L%20if%20the%20stock%20moves%205%25%20tomorrow%20vs%20stays%20flat%20for%20a%20week%2C%20and%20why%20option%20sellers%20are%20%22short%20gamma%22.%20Then%20quiz%20me.)

## GPT-6.3 Astra tools for options

- [Alpha Vantage MCP](https://quants.md/mcps/alpha-vantage-mcp/): options with Greeks via a free key

---

Back to [🧮 Foundations](README.md) · On to [📈 Strategies](../strategies/README.md)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/foundations/options-math.md) · [日本語](../ja/foundations/options-math.md)</sub>

</div>
