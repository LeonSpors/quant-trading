# 📖 Glossary

Plain-English definitions. 📘 links open the interactive formula on [hft.md](https://hft.md/formulas/).

**Jump to:** [A–C](#ac) · [D–G](#dg) · [H–L](#hl) · [M–O](#mo) · [P–R](#pr) · [S–T](#st) · [U–Z](#uz)

## A–C

- **Adverse selection**: trading against someone who knows more than you; the main cost of market making.
- **Alpha**: return not explained by exposure to the market or known factors. The “skill” part. 📘 [CAPM](https://hft.md/formulas/risk/capm/)
- **AMM (automated market maker)**: a smart contract that quotes prices from a formula (e.g. x·y = k). See [DeFi & AMMs](onchain/defi-and-amms.md).
- **Annualise**: convert to a yearly figure: returns × 252 (days), volatility × √252. Crypto uses 365.
- **Arbitrage**: profiting from a price difference with (ideally) no risk. True arbitrage is rare and fast.
- **ATR (average true range)**: typical daily range including gaps; used for stops and sizing.
- **Backtest**: simulating a strategy on historical data. See [backtesting](backtesting/README.md).
- **Backwardation**: futures cheaper than spot / later contracts cheaper than nearer ones. See [commodity carry](strategies/commodities/commodity-term-structure.md).
- **Basis**: the price difference between a futures/perp and spot.
- **Basis point (bp)**: 0.01%. 10 bps = 0.1%.
- **Bayes' theorem**: how to update beliefs with evidence. 📘 [Bayes](https://hft.md/formulas/probability/bayes-theorem/)
- **Beta**: how much an asset moves with the market. 📘 [Beta](https://hft.md/formulas/risk/beta/)
- **Bid / ask**: highest price a buyer will pay / lowest price a seller will accept. 📘 [Spread](https://hft.md/formulas/market-making/bid-ask-spread/)
- **Black–Scholes**: the classic option-pricing model. 📘 [Call](https://hft.md/formulas/options/black-scholes-call/)
- **Calmar ratio**: annual return ÷ size of max drawdown.
- **Carry**: the return you earn if prices don't change (interest differential, roll yield, funding). See [FX carry](strategies/currencies/fx-carry.md).
- **Cointegration**: two prices that can wander but are tied together long-run; basis of [pairs trading](strategies/equities/pairs-trading.md).
- **Contango**: futures above spot / later contracts above nearer ones; costly for long holders who roll.
- **Correlation**: −1 to +1 measure of co-movement. 📘 [Correlation](https://hft.md/formulas/probability/correlation/)
- **Cross-sectional**: comparing many assets at the same time (rank and pick). Opposite of time-series.
- **CTA**: Commodity Trading Advisor, usually a trend-following futures fund.

## D–G

- **Data snooping**: finding patterns by testing too many ideas on the same data. See [pitfalls](backtesting/pitfalls.md#5-data-snooping--p-hacking).
- **Delta**: option price change per $1 move in the underlying. 📘 [Delta](https://hft.md/formulas/options/delta/)
- **Diversification**: combining imperfectly correlated bets to cut risk. 📘 [Diversification](https://hft.md/formulas/risk/diversification/)
- **Drawdown**: fall from a previous peak. 📘 [Max drawdown](https://hft.md/formulas/risk/max-drawdown/)
- **Edge**: a repeatable positive expected value after costs.
- **Expectancy**: average profit per trade = win rate × average win − loss rate × average loss. 📘 [Breakeven win rate](https://hft.md/formulas/mental-math/breakeven-win-rate/)
- **Expected shortfall (CVaR)**: average loss in the worst x% of cases. 📘 [ES](https://hft.md/formulas/risk/expected-shortfall/)
- **Expected value**: the long-run average outcome. 📘 [EV](https://hft.md/formulas/probability/expected-value/)
- **EWMA**: exponentially weighted moving average; recent data counts more. 📘 [EWMA vol](https://hft.md/formulas/time-series/ewma-volatility/)
- **Factor**: a common driver of returns across many assets (market, value, momentum, size…).
- **Fat tails**: extreme moves happen more often than a normal distribution predicts.
- **Funding rate**: periodic payment between longs and shorts in perpetual swaps. See [funding basis](strategies/crypto/funding-rate-basis.md).
- **Gamma**: how fast delta changes. 📘 [Gamma](https://hft.md/formulas/options/gamma/)
- **GARCH**: a model where volatility depends on recent shocks and past volatility. 📘 [GARCH](https://hft.md/formulas/time-series/garch/)
- **Gross / net**: before / after costs.

## H–L

- **Half-life**: time for a mean-reverting gap to close halfway. 📘 [Half-life](https://hft.md/formulas/time-series/mean-reversion-half-life/)
- **Hedge ratio**: units of B to short per unit of A to neutralise a risk.
- **HFT**: high-frequency trading; strategies holding positions for milliseconds to minutes. 📘 [Lesson 21](https://hft.md/learn/hft/)
- **Hit rate**: % of winning trades. Meaningless without payoff ratio.
- **Hold-out (out-of-sample)**: data kept aside and not used to design the strategy.
- **Impermanent loss**: an AMM liquidity provider's loss vs holding when prices move.
- **Implementation shortfall**: difference between decision price and actual fill price. 📘 [IS](https://hft.md/formulas/market-making/implementation-shortfall/)
- **Implied volatility**: the volatility that makes an option model match the market price. 📘 [IV](https://hft.md/formulas/options/implied-volatility/)
- **Kelly criterion**: growth-optimal bet size. See [Kelly](risk/kelly.md). 📘 [Kelly](https://hft.md/formulas/risk/kelly-criterion/)
- **Leverage**: exposure larger than your capital.
- **Limit order / market order**: execute only at your price or better / execute now at the best available price.
- **Liquidation**: forced closing of a leveraged position when margin runs out; on crypto perps it happens automatically.
- **Liquidity**: how easily you can trade size without moving the price.
- **Log return**: ln(Pₜ/Pₜ₋₁). Adds across time. 📘 [Returns](https://hft.md/formulas/time-series/simple-vs-log-returns/)
- **Look-ahead bias**: using information not available at the time. See [pitfalls](backtesting/pitfalls.md#1-look-ahead-bias).

## M–O

- **Market impact**: how much your own trading moves the price. 📘 [Square-root impact](https://hft.md/formulas/market-making/square-root-impact/)
- **Market making**: quoting both bid and ask to earn the spread. See [market making](strategies/market-microstructure/market-making.md).
- **Mean reversion**: tendency of a quantity to return toward an average.
- **MEV**: profit from ordering blockchain transactions. See [DeFi & AMMs](onchain/defi-and-amms.md#mev-maximal-extractable-value).
- **Microprice**: mid-price adjusted for order-book imbalance. 📘 [Microprice](https://hft.md/formulas/market-making/microprice/)
- **Momentum**: tendency of recent winners to keep winning. See [momentum](strategies/equities/cross-sectional-momentum.md).
- **Order book**: the list of all resting buy and sell limit orders.
- **Overfitting**: a model that fits noise. 📘 [Bias–variance](https://hft.md/formulas/regression/bias-variance/)

## P–R

- **Paper trading**: trading with simulated money on live data.
- **PCA**: finds the few factors explaining most co-movement. 📘 [PCA](https://hft.md/formulas/regression/pca/)
- **Perpetual swap (perp)**: a futures contract with no expiry, kept near spot by funding payments.
- **Point-in-time data**: data exactly as it was known on each historical date.
- **Position sizing**: deciding how much to trade. See [sizing](risk/position-sizing.md). 📘 [Position sizing](https://hft.md/formulas/risk/position-sizing/)
- **p-value**: probability of a result at least this extreme if there were no real effect. 📘 [p-value](https://hft.md/formulas/statistics/p-value/)
- **R-multiple**: trade P&L divided by the amount risked (1R = initial risk).
- **Rebalance**: resetting weights back to targets.
- **Regime**: a market environment with stable behaviour (e.g. low-rate, high-inflation).
- **Risk of ruin**: probability of losing so much you can't continue. 📘 [Risk of ruin](https://hft.md/formulas/risk/risk-of-ruin/)
- **Risk parity**: weighting assets so each contributes equal risk. See [risk parity](strategies/multi-asset/risk-parity.md).
- **Risk premium**: extra expected return for bearing a risk others want to avoid.

## S–T

- **Sharpe ratio**: return per unit of volatility. 📘 [Sharpe](https://hft.md/formulas/risk/sharpe-ratio/)
- **Skewness**: asymmetry of returns; negative skew = rare big losses.
- **Slippage**: difference between expected and actual fill price.
- **Sortino ratio**: like Sharpe but only penalises downside volatility. 📘 [Sortino](https://hft.md/formulas/risk/sortino-ratio/)
- **Spread**: ask minus bid; or the price gap between two related assets.
- **Stationarity**: statistical properties that don't change over time.
- **Stat arb**: statistical arbitrage, many small mean-reversion bets hedged against common factors.
- **Survivorship bias**: only testing on assets that survived. See [pitfalls](backtesting/pitfalls.md#2-survivorship-bias).
- **t-statistic**: estimate ÷ its standard error; for strategies ≈ Sharpe × √years. 📘 [t-stat](https://hft.md/formulas/statistics/t-statistic/)
- **Theta**: an option's value lost per day of time passing. 📘 [Theta](https://hft.md/formulas/options/theta/)
- **Time-series momentum**: an asset's own past return predicts its future return. See [TSMOM](strategies/multi-asset/time-series-momentum.md).
- **Turnover**: how much of the portfolio is traded per period; drives costs.

## U–Z

- **Universe**: the set of assets a strategy can trade.
- **VaR (value at risk)**: loss not exceeded with x% confidence. 📘 [VaR](https://hft.md/formulas/risk/value-at-risk/)
- **Vega**: option price sensitivity to implied volatility. 📘 [Vega](https://hft.md/formulas/options/vega/)
- **Volatility**: standard deviation of returns, the default risk measure. 📘 [Volatility scaling](https://hft.md/formulas/time-series/volatility-scaling/)
- **Volatility targeting**: scaling exposure to keep risk constant. See [vol targeting](strategies/multi-asset/volatility-targeting.md).
- **VWAP**: volume-weighted average price; a benchmark and an execution algorithm. 📘 [VWAP](https://hft.md/formulas/market-making/vwap/)
- **Walk-forward**: repeatedly optimise on past data and test on the next unseen period.
- **Z-score**: how many standard deviations a value is from its mean. 📘 [Z-score](https://hft.md/formulas/distributions/z-score/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Quiz%20me%20on%20quant%20trading%20vocabulary.%20Pick%2010%20terms%20%28Sharpe%2C%20drawdown%2C%20alpha%2C%20beta%2C%20contango%2C%20funding%20rate%2C%20look-ahead%20bias%2C%20Kelly%2C%20implied%20volatility%2C%20turnover%29%2C%20ask%20me%20to%20define%20each%20in%20my%20own%20words%20one%20at%20a%20time%2C%20then%20correct%20and%20sharpen%20my%20definitions.)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](learning-map/README.md)** · **[🏠 Home](README.md)** · **[📈 Strategies](strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](zh-CN/glossary.md) · [日本語](ja/glossary.md)</sub>

</div>
