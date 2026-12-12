<sub>[On-chain quant](README.md)</sub>

# 🔄 DeFi & AMMs for quants

## Constant-product AMMs (x · y = k)

A Uniswap-v2-style pool holds two tokens with reserves x and y and keeps their product constant. The price is y / x. Buying token X removes X and adds Y, so the price moves along the curve: big trades move the price a lot (**price impact**).

**Example:** pool of 100 ETH and 300,000 USDC (k = 30,000,000, price 3,000). Buying 10 ETH: new x = 90, new y = 30,000,000 / 90 ≈ 333,333 → you pay ≈ 33,333 USDC, an average of **3,333 per ETH**, about 11% above the starting price (before the pool fee).

## Impermanent loss (LPs are short volatility)

Liquidity providers earn fees but lose relative to just holding the tokens when prices move, because the pool automatically sells the winner and buys the loser.

For a price change by factor r: **IL = 2√r / (1 + r) − 1**

| Price change | Impermanent loss |
|---|---|
| ±25% (r = 1.25) | −0.6% |
| 2× (r = 2) | −5.7% |
| 4× (r = 4) | −20% |

Being an LP is economically similar to **selling options**: steady fee income, losses on big moves. Concentrated-liquidity AMMs (Uniswap v3-style) increase both fees and this effective short-volatility exposure.

📘 Same maths in options form: [Gamma](https://hft.md/formulas/options/gamma/) · [Gamma scalping](https://hft.md/formulas/options/gamma-scalping/) · and the [volatility risk premium](../strategies/options-volatility/volatility-risk-premium.md)

## MEV (maximal extractable value)

Because pending transactions are visible before they're included in a block, block builders and bots can profit by ordering them:
- **Arbitrage:** realigning DEX prices with CEX prices (useful, keeps markets efficient)
- **Sandwich attacks:** buying just before a large swap and selling right after (costly for the victim)
- **Liquidations:** racing to liquidate under-collateralised loans for a bonus

Protect yourself with tight slippage limits, private transaction relays and splitting large swaps.

## Lending markets & funding

Borrow/lend rates in DeFi and perp funding rates are the crypto version of interest-rate carry, the basis of the [funding-rate strategy](../strategies/crypto/funding-rate-basis.md).

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Write%20Python%20that%20simulates%20a%20constant-product%20AMM%20liquidity%20position%20over%20a%20random%20price%20path%3A%20track%20pool%20reserves%2C%20fees%20earned%20at%200.3%25%20per%20swap%20from%20simulated%20volume%2C%20impermanent%20loss%20vs%20holding%2C%20and%20net%20P%26L.%20Then%20explain%20when%20providing%20liquidity%20is%20profitable%20and%20how%20it%20resembles%20selling%20options.)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/onchain/defi-and-amms.md) · [日本語](../ja/onchain/defi-and-amms.md)</sub>

</div>
