<sub>🌐 [English](../../tools/README.md) · **简体中文** · [日本語](../../ja/tools/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../tools/README.md)为准。

# 🧰 量化交易开源库

一份经过精选、有主见的清单。每一项都用一句话说明**什么时候用它**。⭐ = 很好的起点。在依赖某个项目之前，先在 GitHub 上查看它最近的提交日期；很多交易库会逐渐停止维护。

**跳转：**[回测](#回测与研究框架) · [实盘与机器人](#实盘引擎与机器人) · [加密](#加密) · [指标](#指标与技术分析) · [绩效与风险](#绩效风险与组合分析) · [组合优化](#组合优化) · [定价与衍生品](#定价与衍生品) · [数据](#数据获取) · [机器学习与 AI](#机器学习与-ai) · [时间序列](#时间序列与统计) · [存储与计算](#存储与计算) · [可视化](#可视化) · [AI 智能体](#ai-交易智能体)

> [!TIP]
> 想找能直接接入 **GPT-6.3 Astra** 的工具？见 [MCP 服务器](../astra/mcp-skills-agents.md)。93 个开源「仓库里的对冲基金」系统及其许可证和活跃度评级，见 **[hft.md/open-hf](https://hft.md/open-hf/)**。

## 回测与研究框架

| 项目 | 语言 | 适用场景 |
|---|---|---|
| ⭐ [backtesting.py](https://github.com/kernc/backtesting.py) | Python | 你想要一个小巧易读的单资产回测器；非常适合作为 GPT-6.3 Astra 编写策略的第一个目标 |
| ⭐ [vectorbt](https://github.com/polakowo/vectorbt) | Python | 你想用 pandas/NumPy/Numba 快速测试成千上万种参数组合 |
| [bt](https://github.com/pmorissette/bt) | Python | 你以组合和调仓「算法」的方式思考，而不是单笔交易 |
| [pysystemtrade](https://github.com/robcarver17/pysystemtrade) | Python | 你想要一套 Rob Carver 书中风格的完整期货趋势跟踪系统 |
| [Backtrader](https://github.com/mementum/backtrader) | Python | 你需要一个教程丰富的经典事件驱动框架（开发已放缓） |
| [Zipline (reloaded)](https://github.com/stefan-jansen/zipline-reloaded) | Python | 你想要 Quantopian 风格的 pipeline API，由 ML4T 作者维护 |
| [PyBroker](https://github.com/edtechre/pybroker) | Python | 你想要内置滚动前推和自助法指标的机器学习驱动策略 |
| [QuantConnect LEAN](https://github.com/QuantConnect/Lean) | C# / Python | 你想用一个引擎完成跨多资产类别的研究、回测和实盘 |
| [NautilusTrader](https://github.com/nautechsystems/nautilus_trader) | Rust / Python | 你需要高性能，并且回测和实盘使用完全相同的代码 |
| [hftbacktest](https://github.com/nkaz001/hftbacktest) | Rust / Python | 你要测试考虑排队位置和延迟的高频 / 做市策略 |
| [Qlib](https://github.com/microsoft/qlib) | Python | 你在做端到端的机器学习因子研究（微软） |
| [cvxportfolio](https://github.com/cvxgrp/cvxportfolio) | Python | 你想要斯坦福凸优化团队的多期优化 + 回测 |

## 实盘引擎与机器人

| 项目 | 语言 | 适用场景 |
|---|---|---|
| [Hummingbot](https://github.com/hummingbot/hummingbot) | Python | 在 CEX 和 DEX 上做市和套利 |
| [Lumibot](https://github.com/Lumiwealth/lumibot) | Python | 在多家券商上从回测平滑过渡到实盘 |
| [vn.py](https://github.com/vnpy/vnpy) | Python | 在中国市场很流行的全功能平台 |
| [ib_async](https://github.com/ib-api-reloaded/ib_async) | Python | 用 Python 连接盈透证券（ib_insync 的继任者） |
| [alpaca-py](https://github.com/alpacahq/alpaca-py) | Python | Alpaca 官方 SDK，提供免费模拟交易 |

## 加密

| 项目 | 语言 | 适用场景 |
|---|---|---|
| ⭐ [CCXT](https://github.com/ccxt/ccxt) | JS / Python / 更多 | 一个 API 对接 100 多家交易所：数据、订单、资金费率 |
| [Freqtrade](https://github.com/freqtrade/freqtrade) | Python | 带回测、超参数优化和模拟运行的完整加密机器人 |
| [Jesse](https://github.com/jesse-ai/jesse) | Python | 清晰的加密策略「研究 → 实盘」工作流 |
| [Cryptofeed](https://github.com/bmoscon/cryptofeed) | Python | 来自多家交易所的标准化实时 websocket 行情 |
| [OctoBot](https://github.com/Drakkar-Software/OctoBot) | Python | 带网页界面的可配置机器人 |

## 指标与技术分析

| 项目 | 语言 | 适用场景 |
|---|---|---|
| [TA-Lib (Python wrapper)](https://github.com/TA-Lib/ta-lib-python) | C / Python | 150 多个指标的标准库，速度快 |
| [pandas-ta-classic](https://github.com/xgboosted/pandas-ta-classic) | Python | 直接在 pandas DataFrame 上计算指标（社区维护的分支） |
| [ta](https://github.com/bukosabino/ta) | Python | 轻量的纯 pandas 指标库 |

## 绩效、风险与组合分析

| 项目 | 语言 | 适用场景 |
|---|---|---|
| ⭐ [QuantStats](https://github.com/ranaroussi/quantstats) | Python | 一行代码生成收益序列的完整分析报告 |
| [ffn](https://github.com/pmorissette/ffn) | Python | 快速的绩效统计和辅助函数 |
| [empyrical-reloaded](https://github.com/stefan-jansen/empyrical-reloaded) | Python | 标准的风险/收益指标（维护中的分支） |
| [pyfolio-reloaded](https://github.com/stefan-jansen/pyfolio-reloaded) | Python | 经典的 Quantopian 风格分析报告（维护中的分支） |

## 组合优化

| 项目 | 语言 | 适用场景 |
|---|---|---|
| ⭐ [skfolio](https://github.com/skfolio/skfolio) | Python | scikit-learn 风格、带正确交叉验证的组合模型 |
| [PyPortfolioOpt](https://github.com/robertmartin8/PyPortfolioOpt) | Python | 几行代码实现均值–方差、Black–Litterman、HRP |
| [Riskfolio-Lib](https://github.com/dcajasn/Riskfolio-Lib) | Python | 数十种风险度量（CVaR、回撤）和风险平价变体 |

## 定价与衍生品

| 项目 | 语言 | 适用场景 |
|---|---|---|
| [QuantLib](https://github.com/lballabio/QuantLib) | C++（Python 绑定） | 工业级的债券、互换、期权定价 |
| [FinancePy](https://github.com/domokane/FinancePy) | Python | 易读的固定收益、股票、外汇、信用衍生品定价与风险 |
| [py_vollib](https://github.com/vollib/py_vollib) | Python | 快速计算 Black–Scholes、隐含波动率和希腊字母 |

## 数据获取

| 项目 | 语言 | 适用场景 |
|---|---|---|
| ⭐ [yfinance](https://github.com/ranaroussi/yfinance) | Python | 来自 Yahoo 的免费日度/日内价格（非官方；学习足够用） |
| [OpenBB](https://github.com/OpenBB-finance/OpenBB) | Python | 一个接口对接数十家数据提供商 |
| [pandas-datareader](https://github.com/pydata/pandas-datareader) | Python | FRED、Fama–French 因子和其他远程数据源 |
| [edgartools](https://github.com/dgunning/edgartools) | Python | SEC 申报、XBRL 基本面、13F、内部人交易 |
| [AKShare](https://github.com/akfamily/akshare) | Python | 庞大的免费数据目录，中国市场数据最强 |
| [FinanceDatabase](https://github.com/JerBouma/FinanceDatabase) | Python | 查找代码：30 多万个已分类的标的 |
| [FinanceToolkit](https://github.com/JerBouma/FinanceToolkit) | Python | 从原始财报透明地计算比率和模型 |

更多：[数据源指南](data-sources.md)

## 机器学习与 AI

| 项目 | 语言 | 适用场景 |
|---|---|---|
| [scikit-learn](https://github.com/scikit-learn/scikit-learn) | Python | 线性模型、树模型、流水线：从这里开始 |
| [LightGBM](https://github.com/microsoft/LightGBM) / [XGBoost](https://github.com/dmlc/xgboost) | C++ / Python | 表格特征上的梯度提升 |
| [PyTorch](https://github.com/pytorch/pytorch) | Python | 真正需要时才用深度学习 |
| [Machine Learning for Trading (code)](https://github.com/stefan-jansen/machine-learning-for-trading) | Python | ML4T 一书配套的数百个 notebook |
| [FinRL](https://github.com/AI4Finance-Foundation/FinRL) | Python | 强化学习交易实验 |
| [FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) | Python | 开源金融语言模型与数据集 |

## 时间序列与统计

| 项目 | 语言 | 适用场景 |
|---|---|---|
| ⭐ [statsmodels](https://github.com/statsmodels/statsmodels) | Python | 带 t 统计量的回归、ADF 检验、ARIMA、协整 |
| [arch](https://github.com/bashtage/arch) | Python | GARCH 模型、自助法、单位根检验 |
| [Prophet](https://github.com/facebook/prophet) | Python | 带季节性的商业预测（对收益预测很少有用） |
| [tsfresh](https://github.com/blue-yonder/tsfresh) | Python | 自动提取时间序列特征 |

## 存储与计算

| 项目 | 语言 | 适用场景 |
|---|---|---|
| ⭐ [DuckDB](https://github.com/duckdb/duckdb) | C++ | 在笔记本电脑上对 parquet 文件运行快速 SQL |
| [ArcticDB](https://github.com/man-group/ArcticDB) | C++ / Python | 带版本控制的高性能时间序列存储（Man Group） |
| [Polars](https://github.com/pola-rs/polars) | Rust / Python | 处理大数据集更快的 DataFrame 引擎 |
| [Ray](https://github.com/ray-project/ray) / [Dask](https://github.com/dask/dask) | Python | 并行运行大规模参数扫描 |

## 可视化

| 项目 | 语言 | 适用场景 |
|---|---|---|
| [mplfinance](https://github.com/matplotlib/mplfinance) | Python | 用 matplotlib 画K线图 |
| [Plotly](https://github.com/plotly/plotly.py) | Python | 交互式图表和仪表盘 |
| [Lightweight Charts](https://github.com/tradingview/lightweight-charts) | JS | 在你自己的网页应用里画 TradingView 风格的图表 |
| [Streamlit](https://github.com/streamlit/streamlit) | Python | 几分钟内把研究脚本变成仪表盘 |

## AI 交易智能体

| 项目 | 适用场景 |
|---|---|
| [TradingAgents](https://github.com/TauricResearch/TradingAgents) | 研究多智能体交易台（分析师、研究员、交易员、风控） |
| [ai-hedge-fund](https://github.com/virattt/ai-hedge-fund) | 学习模仿知名投资人的智能体如何辩论（仅供学习） |


[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E5%9C%A8%E9%80%89%E6%8B%A9%20Python%20%E5%9B%9E%E6%B5%8B%E6%A1%86%E6%9E%B6%E3%80%82%E8%AF%B7%E4%BB%8E%E5%AD%A6%E4%B9%A0%E6%9B%B2%E7%BA%BF%E3%80%81%E9%80%9F%E5%BA%A6%E3%80%81%E5%A4%9A%E8%B5%84%E4%BA%A7%E6%94%AF%E6%8C%81%E3%80%81%E9%80%9A%E5%BE%80%E5%AE%9E%E7%9B%98%E7%9A%84%E8%B7%AF%E5%BE%84%E3%80%81%E7%BB%B4%E6%8A%A4%E7%8A%B6%E6%80%81%E5%92%8C%E6%9C%80%E4%BD%B3%E7%94%A8%E9%80%94%E5%87%A0%E4%B8%AA%E6%96%B9%E9%9D%A2%EF%BC%8C%E6%AF%94%E8%BE%83%20backtesting.py%E3%80%81vectorbt%E3%80%81bt%E3%80%81Backtrader%E3%80%81Zipline-reloaded%E3%80%81LEAN%20%E5%92%8C%20NautilusTrader%E3%80%82%E5%88%86%E5%88%AB%E6%8E%A8%E8%8D%90%E4%B8%80%E4%B8%AA%E9%80%82%E5%90%88%E6%96%B0%E6%89%8B%E7%9A%84%E3%80%81%E4%B8%80%E4%B8%AA%E9%80%82%E5%90%88%E5%9B%A0%E5%AD%90%E7%A0%94%E7%A9%B6%E7%9A%84%E3%80%81%E4%B8%80%E4%B8%AA%E9%80%82%E5%90%88%E5%8A%A0%E5%AF%86%E5%AE%9E%E7%9B%98%E7%9A%84%E3%80%82%E6%B3%A8%E6%84%8F%E7%BB%B4%E6%8A%A4%E7%8A%B6%E6%80%81%E5%8F%AF%E8%83%BD%E5%B7%B2%E7%BB%8F%E5%8F%98%E5%8C%96%EF%BC%8C%E5%B9%B6%E5%91%8A%E8%AF%89%E6%88%91%E5%A6%82%E4%BD%95%E6%A3%80%E6%9F%A5%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../tools/README.md) · **简体中文** · [日本語](../../ja/tools/README.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
