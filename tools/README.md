# 🧰 Open-source libraries for quant trading

A curated, opinionated list. Each entry gets one line on **when you'd use it**. ⭐ = good starting point. Before depending on a project, check its last commit date on GitHub; many trading libraries go quiet.

**Jump to:** [Backtesting](#backtesting--research-frameworks) · [Live trading & bots](#live-trading-engines--bots) · [Crypto](#crypto) · [Indicators](#indicators--technical-analysis) · [Performance & risk](#performance-risk--portfolio-analytics) · [Portfolio optimisation](#portfolio-optimisation) · [Pricing & derivatives](#pricing--derivatives) · [Data](#data-access) · [ML & AI](#machine-learning--ai) · [Time series](#time-series--statistics) · [Storage & compute](#storage--compute) · [Visualisation](#visualisation) · [AI agents](#ai-trading-agents)

> [!TIP]
> Looking for tools that plug straight into **GPT-6.3 Astra**? See [MCP servers](../astra/mcp-skills-agents.md). For 93 open-source “hedge fund in a repo” systems with licences and activity ratings, see **[hft.md/open-hf](https://hft.md/open-hf/)**.

## Backtesting & research frameworks

| Project | Lang | Use it when… |
|---|---|---|
| ⭐ [backtesting.py](https://github.com/kernc/backtesting.py) | Python | You want a small, readable single-asset backtester; great first target for GPT-6.3 Astra-written strategies |
| ⭐ [vectorbt](https://github.com/polakowo/vectorbt) | Python | You want to test thousands of parameter combos fast with pandas/NumPy/Numba |
| [bt](https://github.com/pmorissette/bt) | Python | You think in portfolios and rebalancing “algos” rather than single trades |
| [pysystemtrade](https://github.com/robcarver17/pysystemtrade) | Python | You want a full futures trend-following system in the style of Rob Carver's books |
| [Backtrader](https://github.com/mementum/backtrader) | Python | You need an event-driven classic with lots of tutorials (development has slowed) |
| [Zipline (reloaded)](https://github.com/stefan-jansen/zipline-reloaded) | Python | You want the Quantopian-style pipeline API, maintained by the ML4T author |
| [PyBroker](https://github.com/edtechre/pybroker) | Python | You want ML-driven strategies with walk-forward and bootstrap metrics built in |
| [QuantConnect LEAN](https://github.com/QuantConnect/Lean) | C# / Python | You want one engine for research, backtest and live across many asset classes |
| [NautilusTrader](https://github.com/nautechsystems/nautilus_trader) | Rust / Python | You need high performance and identical code for backtest and live |
| [hftbacktest](https://github.com/nkaz001/hftbacktest) | Rust / Python | You're testing HFT / market making with queue position and latency |
| [Qlib](https://github.com/microsoft/qlib) | Python | You're doing ML factor research end-to-end (Microsoft) |
| [cvxportfolio](https://github.com/cvxgrp/cvxportfolio) | Python | You want multi-period optimisation + backtesting from Stanford's convex-optimisation group |

## Live trading engines & bots

| Project | Lang | Use it when… |
|---|---|---|
| [Hummingbot](https://github.com/hummingbot/hummingbot) | Python | Market making and arbitrage on CEXs and DEXs |
| [Lumibot](https://github.com/Lumiwealth/lumibot) | Python | Simple path from backtest to live on several brokers |
| [vn.py](https://github.com/vnpy/vnpy) | Python | Full-featured platform popular in Chinese markets |
| [ib_async](https://github.com/ib-api-reloaded/ib_async) | Python | Talking to Interactive Brokers from Python (successor of ib_insync) |
| [alpaca-py](https://github.com/alpacahq/alpaca-py) | Python | Official Alpaca SDK, with free paper trading |

## Crypto

| Project | Lang | Use it when… |
|---|---|---|
| ⭐ [CCXT](https://github.com/ccxt/ccxt) | JS / Python / more | One API for 100+ exchanges: data, orders, funding |
| [Freqtrade](https://github.com/freqtrade/freqtrade) | Python | A complete crypto bot with backtesting, hyper-optimisation and dry-run |
| [Jesse](https://github.com/jesse-ai/jesse) | Python | Clean research → live workflow for crypto strategies |
| [Cryptofeed](https://github.com/bmoscon/cryptofeed) | Python | Normalised real-time websocket feeds from many exchanges |
| [OctoBot](https://github.com/Drakkar-Software/OctoBot) | Python | Configurable bot with a web interface |

## Indicators & technical analysis

| Project | Lang | Use it when… |
|---|---|---|
| [TA-Lib (Python wrapper)](https://github.com/TA-Lib/ta-lib-python) | C / Python | The standard library of 150+ indicators, fast |
| [pandas-ta-classic](https://github.com/xgboosted/pandas-ta-classic) | Python | Indicators directly on pandas DataFrames (community-maintained fork) |
| [ta](https://github.com/bukosabino/ta) | Python | Lightweight pure-pandas indicators |

## Performance, risk & portfolio analytics

| Project | Lang | Use it when… |
|---|---|---|
| ⭐ [QuantStats](https://github.com/ranaroussi/quantstats) | Python | One line to get a full tear sheet of a return series |
| [ffn](https://github.com/pmorissette/ffn) | Python | Quick performance statistics and helpers |
| [empyrical-reloaded](https://github.com/stefan-jansen/empyrical-reloaded) | Python | Standard risk/return metrics (maintained fork) |
| [pyfolio-reloaded](https://github.com/stefan-jansen/pyfolio-reloaded) | Python | Classic Quantopian-style tear sheets (maintained fork) |

## Portfolio optimisation

| Project | Lang | Use it when… |
|---|---|---|
| ⭐ [skfolio](https://github.com/skfolio/skfolio) | Python | Scikit-learn-style portfolio models with proper cross-validation |
| [PyPortfolioOpt](https://github.com/robertmartin8/PyPortfolioOpt) | Python | Mean-variance, Black–Litterman, HRP in a few lines |
| [Riskfolio-Lib](https://github.com/dcajasn/Riskfolio-Lib) | Python | Dozens of risk measures (CVaR, drawdown) and risk-parity variants |

## Pricing & derivatives

| Project | Lang | Use it when… |
|---|---|---|
| [QuantLib](https://github.com/lballabio/QuantLib) | C++ (Python bindings) | Industrial-grade pricing of bonds, swaps, options |
| [FinancePy](https://github.com/domokane/FinancePy) | Python | Readable pricing and risk for fixed income, equity, FX, credit derivatives |
| [py_vollib](https://github.com/vollib/py_vollib) | Python | Fast Black–Scholes, implied vol and Greeks |

## Data access

| Project | Lang | Use it when… |
|---|---|---|
| ⭐ [yfinance](https://github.com/ranaroussi/yfinance) | Python | Free daily/intraday prices from Yahoo (unofficial; fine for learning) |
| [OpenBB](https://github.com/OpenBB-finance/OpenBB) | Python | One interface to dozens of data providers |
| [pandas-datareader](https://github.com/pydata/pandas-datareader) | Python | FRED, Fama–French factors and other remote sources |
| [edgartools](https://github.com/dgunning/edgartools) | Python | SEC filings, XBRL fundamentals, 13F, insider trades |
| [AKShare](https://github.com/akfamily/akshare) | Python | Huge free catalogue, strongest on Chinese markets |
| [FinanceDatabase](https://github.com/JerBouma/FinanceDatabase) | Python | Finding tickers: 300k+ symbols categorised |
| [FinanceToolkit](https://github.com/JerBouma/FinanceToolkit) | Python | Transparent ratios and models from raw statements |

More: [data sources guide](data-sources.md)

## Machine learning & AI

| Project | Lang | Use it when… |
|---|---|---|
| [scikit-learn](https://github.com/scikit-learn/scikit-learn) | Python | Linear models, trees, pipelines: start here |
| [LightGBM](https://github.com/microsoft/LightGBM) / [XGBoost](https://github.com/dmlc/xgboost) | C++ / Python | Gradient boosting on tabular features |
| [PyTorch](https://github.com/pytorch/pytorch) | Python | Deep learning when you really need it |
| [Machine Learning for Trading (code)](https://github.com/stefan-jansen/machine-learning-for-trading) | Python | Hundreds of notebooks accompanying the ML4T book |
| [FinRL](https://github.com/AI4Finance-Foundation/FinRL) | Python | Reinforcement-learning trading experiments |
| [FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) | Python | Open financial language models and datasets |

## Time series & statistics

| Project | Lang | Use it when… |
|---|---|---|
| ⭐ [statsmodels](https://github.com/statsmodels/statsmodels) | Python | Regressions with t-stats, ADF tests, ARIMA, cointegration |
| [arch](https://github.com/bashtage/arch) | Python | GARCH models, bootstraps, unit-root tests |
| [Prophet](https://github.com/facebook/prophet) | Python | Business-style forecasting with seasonality (rarely useful for returns) |
| [tsfresh](https://github.com/blue-yonder/tsfresh) | Python | Automatic time-series feature extraction |

## Storage & compute

| Project | Lang | Use it when… |
|---|---|---|
| ⭐ [DuckDB](https://github.com/duckdb/duckdb) | C++ | Fast SQL over parquet files on your laptop |
| [ArcticDB](https://github.com/man-group/ArcticDB) | C++ / Python | Versioned, high-performance time-series storage (Man Group) |
| [Polars](https://github.com/pola-rs/polars) | Rust / Python | A much faster DataFrame engine for big datasets |
| [Ray](https://github.com/ray-project/ray) / [Dask](https://github.com/dask/dask) | Python | Parallelising large parameter sweeps |

## Visualisation

| Project | Lang | Use it when… |
|---|---|---|
| [mplfinance](https://github.com/matplotlib/mplfinance) | Python | Candlestick charts with matplotlib |
| [Plotly](https://github.com/plotly/plotly.py) | Python | Interactive charts and dashboards |
| [Lightweight Charts](https://github.com/tradingview/lightweight-charts) | JS | TradingView-style charts in your own web app |
| [Streamlit](https://github.com/streamlit/streamlit) | Python | Turn a research script into a dashboard in minutes |

## AI trading agents

| Project | Use it when… |
|---|---|
| [TradingAgents](https://github.com/TauricResearch/TradingAgents) | Studying multi-agent trading desks (analysts, researchers, trader, risk) |
| [ai-hedge-fund](https://github.com/virattt/ai-hedge-fund) | Learning how investor-persona agents debate (education only) |


[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=I%27m%20choosing%20a%20Python%20backtesting%20framework.%20Compare%20backtesting.py%2C%20vectorbt%2C%20bt%2C%20Backtrader%2C%20Zipline-reloaded%2C%20LEAN%20and%20NautilusTrader%20on%3A%20learning%20curve%2C%20speed%2C%20multi-asset%20support%2C%20live-trading%20path%2C%20maintenance%20status%2C%20and%20best%20use%20case.%20Recommend%20one%20for%20a%20beginner%2C%20one%20for%20factor%20research%20and%20one%20for%20crypto%20live%20trading.%20Note%20that%20maintenance%20status%20may%20have%20changed%20and%20tell%20me%20how%20to%20check.)

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/tools/README.md) · [日本語](../ja/tools/README.md)</sub>

</div>
