<sub>🌐 [English](../glossary.md) · **简体中文** · [日本語](../ja/glossary.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../glossary.md)为准。

# 📖 术语表

用平实的语言下定义。词条保留英文原名，方便你在英文资料中查找。📘 链接打开 [hft.md](https://hft.md/formulas/) 上的互动公式。

**跳转：**[A–C](#ac) · [D–G](#dg) · [H–L](#hl) · [M–O](#mo) · [P–R](#pr) · [S–T](#st) · [U–Z](#uz)

## A–C

- **Adverse selection（逆向选择）**：与比你知道得更多的人交易；做市的主要成本。
- **Alpha（阿尔法）**：无法用市场或已知因子暴露解释的收益，即「技能」部分。📘 [CAPM](https://hft.md/formulas/risk/capm/)
- **AMM（自动做市商）**：根据公式（例如 x·y = k）报价的智能合约。见 [DeFi 与 AMM](onchain/defi-and-amms.md)。
- **Annualise（年化）**：换算成年度数字：收益 × 252（天），波动率 × √252。加密用 365。
- **Arbitrage（套利）**：（理想情况下）无风险地从价差中获利。真正的套利很少见，而且转瞬即逝。
- **ATR（平均真实波幅）**：包含跳空的典型日波幅；用于止损和仓位计算。
- **Backtest（回测）**：在历史数据上模拟一个策略。见[回测](backtesting/README.md)。
- **Backwardation（现货升水 / 逆价差）**：期货比现货便宜 / 远月合约比近月便宜。见[商品展期收益](strategies/commodities/commodity-term-structure.md)。
- **Basis（基差）**：期货/永续合约与现货之间的价差。
- **Basis point（基点，bp）**：0.01%。10 个基点 = 0.1%。
- **Bayes' theorem（贝叶斯定理）**：如何根据证据更新信念。📘 [贝叶斯](https://hft.md/formulas/probability/bayes-theorem/)
- **Beta（贝塔）**：资产随市场变动的程度。📘 [Beta](https://hft.md/formulas/risk/beta/)
- **Bid / ask（买价 / 卖价）**：买方愿付的最高价 / 卖方愿接受的最低价。📘 [价差](https://hft.md/formulas/market-making/bid-ask-spread/)
- **Black–Scholes**：经典的期权定价模型。📘 [看涨期权](https://hft.md/formulas/options/black-scholes-call/)
- **Calmar ratio（卡玛比率）**：年化收益 ÷ 最大回撤幅度。
- **Carry（持有收益）**：价格不变时你能赚到的收益（利差、展期收益、资金费率）。见[外汇套息](strategies/currencies/fx-carry.md)。
- **Cointegration（协整）**：两个价格可以各自漂移，但长期绑在一起；[配对交易](strategies/equities/pairs-trading.md)的基础。
- **Contango（期货升水 / 正价差）**：期货高于现货 / 远月高于近月；对展期的多头不利。
- **Correlation（相关性）**：−1 到 +1 的同向变动度量。📘 [相关性](https://hft.md/formulas/probability/correlation/)
- **Cross-sectional（横截面）**：在同一时刻比较许多资产（排序并挑选）。与时间序列相对。
- **CTA**：商品交易顾问，通常是趋势跟踪的期货基金。

## D–G

- **Data snooping（数据窥探）**：在同一份数据上测试太多想法而「找到」规律。见[陷阱](backtesting/pitfalls.md#5-数据窥探--p-值操纵)。
- **Delta**：标的每变动 1 美元时期权价格的变化。📘 [Delta](https://hft.md/formulas/options/delta/)
- **Diversification（分散化）**：组合不完全相关的押注以降低风险。📘 [分散化](https://hft.md/formulas/risk/diversification/)
- **Drawdown（回撤）**：从前一高点下跌的幅度。📘 [最大回撤](https://hft.md/formulas/risk/max-drawdown/)
- **Edge（优势）**：扣除成本后可重复的正期望值。
- **Expectancy（期望收益）**：每笔交易的平均盈利 = 胜率 × 平均盈利 − 败率 × 平均亏损。📘 [盈亏平衡胜率](https://hft.md/formulas/mental-math/breakeven-win-rate/)
- **Expected shortfall（期望损失，CVaR）**：最差 x% 情形下的平均损失。📘 [ES](https://hft.md/formulas/risk/expected-shortfall/)
- **Expected value（期望值）**：长期平均结果。📘 [EV](https://hft.md/formulas/probability/expected-value/)
- **EWMA（指数加权移动平均）**：近期数据权重更大。📘 [EWMA 波动率](https://hft.md/formulas/time-series/ewma-volatility/)
- **Factor（因子）**：驱动许多资产收益的共同因素（市场、价值、动量、规模……）。
- **Fat tails（肥尾）**：极端波动比正态分布预测的更常发生。
- **Funding rate（资金费率）**：永续合约多空之间的定期支付。见[资金费率基差](strategies/crypto/funding-rate-basis.md)。
- **Gamma**：delta 变化的速度。📘 [Gamma](https://hft.md/formulas/options/gamma/)
- **GARCH**：波动率取决于近期冲击和过去波动率的模型。📘 [GARCH](https://hft.md/formulas/time-series/garch/)
- **Gross / net（毛 / 净）**：扣除成本之前 / 之后。

## H–L

- **Half-life（半衰期）**：均值回归的偏离收敛一半所需的时间。📘 [半衰期](https://hft.md/formulas/time-series/mean-reversion-half-life/)
- **Hedge ratio（对冲比率）**：每单位 A 需要做空多少单位 B 才能中和风险。
- **HFT（高频交易）**：持仓从毫秒到分钟的策略。📘 [第 21 课](https://hft.md/learn/hft/)
- **Hit rate（胜率）**：盈利交易的占比。不看盈亏比就没有意义。
- **Hold-out（样本外）**：留出来、不用于设计策略的数据。
- **Impermanent loss（无常损失）**：价格变动时 AMM 流动性提供者相对于单纯持有的损失。
- **Implementation shortfall（执行缺口）**：决策价格与实际成交价之差。📘 [IS](https://hft.md/formulas/market-making/implementation-shortfall/)
- **Implied volatility（隐含波动率）**：使期权模型与市场价格一致的波动率。📘 [IV](https://hft.md/formulas/options/implied-volatility/)
- **Kelly criterion（凯利公式）**：使增长最优的下注比例。见[凯利](risk/kelly.md)。📘 [Kelly](https://hft.md/formulas/risk/kelly-criterion/)
- **Leverage（杠杆）**：敞口大于你的资本。
- **Limit order / market order（限价单 / 市价单）**：只以你的价格或更优价格成交 / 立即以最优可得价格成交。
- **Liquidation（强平）**：保证金耗尽时被强制平掉杠杆仓位；在加密永续合约上自动发生。
- **Liquidity（流动性）**：大额交易而不推动价格的难易程度。
- **Log return（对数收益）**：ln(Pₜ/Pₜ₋₁)。可以跨时间相加。📘 [收益](https://hft.md/formulas/time-series/simple-vs-log-returns/)
- **Look-ahead bias（前视偏差）**：使用了当时无法获得的信息。见[陷阱](backtesting/pitfalls.md#1-未来函数前视偏差)。

## M–O

- **Market impact（市场冲击）**：你自己的交易对价格的推动。📘 [平方根冲击](https://hft.md/formulas/market-making/square-root-impact/)
- **Market making（做市）**：同时报买价和卖价以赚取价差。见[做市](strategies/market-microstructure/market-making.md)。
- **Mean reversion（均值回归）**：某个量回到平均值附近的倾向。
- **MEV（最大可提取价值）**：通过排序区块链交易获得的利润。见 [DeFi 与 AMM](onchain/defi-and-amms.md#mev最大可提取价值)。
- **Microprice（微观价格）**：按订单簿不平衡调整后的中间价。📘 [Microprice](https://hft.md/formulas/market-making/microprice/)
- **Momentum（动量）**：近期赢家继续赢的倾向。见[动量](strategies/equities/cross-sectional-momentum.md)。
- **Order book（订单簿）**：所有挂着的买卖限价单列表。
- **Overfitting（过拟合）**：拟合了噪声的模型。📘 [偏差–方差](https://hft.md/formulas/regression/bias-variance/)

## P–R

- **Paper trading（模拟交易）**：在实时数据上用模拟资金交易。
- **PCA（主成分分析）**：找出解释大部分同向变动的少数因子。📘 [PCA](https://hft.md/formulas/regression/pca/)
- **Perpetual swap（永续合约）**：没有到期日的期货合约，通过资金费率维持在现货附近。
- **Point-in-time data（时点数据）**：每个历史日期当时实际已知的数据。
- **Position sizing（仓位管理）**：决定交易多少。见[仓位](risk/position-sizing.md)。📘 [仓位管理](https://hft.md/formulas/risk/position-sizing/)
- **p-value（p 值）**：如果没有真实效应，出现至少如此极端结果的概率。📘 [p 值](https://hft.md/formulas/statistics/p-value/)
- **R-multiple（R 倍数）**：交易盈亏除以承担的风险金额（1R = 初始风险）。
- **Rebalance（再平衡）**：把权重重新调回目标。
- **Regime（市场状态）**：行为稳定的市场环境（例如低利率、高通胀）。
- **Risk of ruin（破产风险）**：亏到无法继续的概率。📘 [破产风险](https://hft.md/formulas/risk/risk-of-ruin/)
- **Risk parity（风险平价）**：让每个资产贡献相等风险的加权方式。见[风险平价](strategies/multi-asset/risk-parity.md)。
- **Risk premium（风险溢价）**：承担别人想回避的风险所获得的额外预期收益。

## S–T

- **Sharpe ratio（夏普比率）**：每单位波动率的收益。📘 [Sharpe](https://hft.md/formulas/risk/sharpe-ratio/)
- **Skewness（偏度）**：收益的不对称性；负偏 = 罕见的大额亏损。
- **Slippage（滑点）**：预期成交价与实际成交价之差。
- **Sortino ratio（索提诺比率）**：类似夏普，但只惩罚下行波动。📘 [Sortino](https://hft.md/formulas/risk/sortino-ratio/)
- **Spread（价差）**：卖价减买价；或两个相关资产之间的价格差。
- **Stationarity（平稳性）**：统计性质不随时间改变。
- **Stat arb（统计套利）**：许多对冲掉共同因子的小额均值回归押注。
- **Survivorship bias（幸存者偏差）**：只在存活下来的资产上测试。见[陷阱](backtesting/pitfalls.md#2-幸存者偏差)。
- **t-statistic（t 统计量）**：估计值 ÷ 其标准误；对策略而言 ≈ 夏普 × √年数。📘 [t 统计量](https://hft.md/formulas/statistics/t-statistic/)
- **Theta**：期权每过一天损失的价值。📘 [Theta](https://hft.md/formulas/options/theta/)
- **Time-series momentum（时间序列动量）**：资产自身过去的收益预测其未来收益。见 [TSMOM](strategies/multi-asset/time-series-momentum.md)。
- **Turnover（换手率）**：每期交易掉的组合比例；决定成本。

## U–Z

- **Universe（标的池）**：策略可以交易的资产集合。
- **VaR（风险价值）**：在 x% 置信度下不会超过的损失。📘 [VaR](https://hft.md/formulas/risk/value-at-risk/)
- **Vega**：期权价格对隐含波动率的敏感度。📘 [Vega](https://hft.md/formulas/options/vega/)
- **Volatility（波动率）**：收益的标准差，默认的风险度量。📘 [波动率缩放](https://hft.md/formulas/time-series/volatility-scaling/)
- **Volatility targeting（波动率目标）**：调整敞口以保持风险恒定。见[波动率目标](strategies/multi-asset/volatility-targeting.md)。
- **VWAP（成交量加权平均价）**：既是基准，也是一种执行算法。📘 [VWAP](https://hft.md/formulas/market-making/vwap/)
- **Walk-forward（滚动前推）**：反复用过去的数据优化，并在下一个未见过的时段测试。
- **Z-score（Z 分数）**：一个值偏离均值多少个标准差。📘 [Z 分数](https://hft.md/formulas/distributions/z-score/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E7%94%A8%E9%87%8F%E5%8C%96%E4%BA%A4%E6%98%93%E8%AF%8D%E6%B1%87%E8%80%83%E8%80%83%E6%88%91%E3%80%82%E6%8C%91%2010%20%E4%B8%AA%E6%9C%AF%E8%AF%AD%EF%BC%88%E5%A4%8F%E6%99%AE%E6%AF%94%E7%8E%87%E3%80%81%E5%9B%9E%E6%92%A4%E3%80%81%E9%98%BF%E5%B0%94%E6%B3%95%E3%80%81%E8%B4%9D%E5%A1%94%E3%80%81%E6%9C%9F%E8%B4%A7%E5%8D%87%E6%B0%B4%E3%80%81%E8%B5%84%E9%87%91%E8%B4%B9%E7%8E%87%E3%80%81%E5%89%8D%E8%A7%86%E5%81%8F%E5%B7%AE%E3%80%81%E5%87%AF%E5%88%A9%E5%85%AC%E5%BC%8F%E3%80%81%E9%9A%90%E5%90%AB%E6%B3%A2%E5%8A%A8%E7%8E%87%E3%80%81%E6%8D%A2%E6%89%8B%E7%8E%87%EF%BC%89%EF%BC%8C%E4%B8%80%E6%AC%A1%E4%B8%80%E4%B8%AA%E8%AE%A9%E6%88%91%E7%94%A8%E8%87%AA%E5%B7%B1%E7%9A%84%E8%AF%9D%E5%AE%9A%E4%B9%89%EF%BC%8C%E7%84%B6%E5%90%8E%E7%BA%A0%E6%AD%A3%E5%B9%B6%E5%AE%8C%E5%96%84%E6%88%91%E7%9A%84%E5%AE%9A%E4%B9%89%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](learning-map/README.md)** · **[🏠 首页](../README.zh-CN.md)** · **[📈 策略](strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../glossary.md) · **简体中文** · [日本語](../ja/glossary.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
