<sub>🌐 [English](../../code/README.md) · **简体中文** · [日本語](../../ja/code/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../code/README.md)为准。

# 🧪 可运行的代码

13 个小巧易读的 Python 回测，共用一个诚实的引擎 [`qtlib.py`](../../code/qtlib.py)。每个脚本都：

- ✅ 在信号出现后的**下一根 K 线**交易（没有前视）
- ✅ 每笔交易都计**成本**（默认 10 个基点；加密 20 个基点）
- ✅ 打印**全样本和最后 30% 未动用的样本外**的**净值与毛值**统计
- ✅ 用 `--synthetic` **离线**运行（随机数据，所以一个好策略在这里*不应该*看起来很出色）
- ✅ 用 `--plot` 保存净值曲线

## 环境配置（2 分钟）

```bash
git clone https://github.com/maxdeg0/awesome-astra-trading
cd awesome-astra-trading
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r code/requirements.txt
python code/strategies/time_series_momentum.py --synthetic
```

然后试试真实数据（从 Yahoo Finance 下载）：`python code/strategies/time_series_momentum.py`

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=%E7%94%A8%20--synthetic%20%E8%BF%90%E8%A1%8C%20code%2Fstrategies%20%E4%B8%AD%E7%9A%84%E6%AF%8F%E4%B8%AA%E8%84%9A%E6%9C%AC%EF%BC%8C%E6%8A%8A%E6%AF%8F%E4%B8%AA%E8%84%9A%E6%9C%AC%E7%9A%84%E5%85%A8%E6%A0%B7%E6%9C%AC%E5%87%80%E5%A4%8F%E6%99%AE%E6%AF%94%E7%8E%87%E5%92%8C%E6%9C%80%E5%A4%A7%E5%9B%9E%E6%92%A4%E6%B1%87%E6%80%BB%E6%88%90%E4%B8%80%E5%BC%A0%E8%A1%A8%EF%BC%8C%E5%B9%B6%E8%A7%A3%E9%87%8A%E4%B8%BA%E4%BB%80%E4%B9%88%E5%9C%A8%E9%9A%8F%E6%9C%BA%E6%95%B0%E6%8D%AE%E4%B8%8A%E7%BB%93%E6%9E%9C%E5%BA%94%E8%AF%A5%E6%8E%A5%E8%BF%91%E4%BA%8E%E9%9B%B6%E3%80%82%E7%84%B6%E5%90%8E%E6%8C%91%E5%87%BA%E5%9C%A8%E9%9A%8F%E6%9C%BA%E6%95%B0%E6%8D%AE%E4%B8%8A%E7%9C%8B%E8%B5%B7%E6%9D%A5%E6%9C%80%E5%A5%BD%E7%9A%84%E9%82%A3%E4%B8%AA%E8%84%9A%E6%9C%AC%EF%BC%8C%E6%A3%80%E6%9F%A5%E8%BF%99%E6%98%AF%20bug%20%E8%BF%98%E6%98%AF%E5%81%B6%E7%84%B6%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82&repo=MAXdeg0%2Fawesome-astra-trading)

## 脚本列表

| 脚本 | 策略 | 指南 |
|---|---|---|
| [momentum_cross_sectional.py](../../code/strategies/momentum_cross_sectional.py) | 行业 ETF 的 12-1 动量，多空 | [指南](../strategies/equities/cross-sectional-momentum.md) |
| [short_term_reversal.py](../../code/strategies/short_term_reversal.py) | 周度输家 vs 赢家：看成本如何吞噬它 | [指南](../strategies/equities/short-term-reversal.md) |
| [low_volatility.py](../../code/strategies/low_volatility.py) | 持有波动最小的 30% 股票 | [指南](../strategies/equities/low-volatility.md) |
| [betting_against_beta.py](../../code/strategies/betting_against_beta.py) | 贝塔中性：做多低贝塔 / 做空高贝塔 | [指南](../strategies/equities/betting-against-beta.md) |
| [pairs_trading.py](../../code/strategies/pairs_trading.py) | 滚动对冲比率 + z 分数进出场 | [指南](../strategies/equities/pairs-trading.md) |
| [turn_of_month.py](../../code/strategies/turn_of_month.py) | 只在月末前后持有指数 | [指南](../strategies/equities/turn-of-the-month.md) |
| [overnight_vs_intraday.py](../../code/strategies/overnight_vs_intraday.py) | 收益来自哪里：夜间还是日间？ | [指南](../strategies/equities/overnight-vs-intraday.md) |
| [time_series_momentum.py](../../code/strategies/time_series_momentum.py) | 跨 10 个资产类别的趋势跟踪，按波动率配置仓位 | [指南](../strategies/multi-asset/time-series-momentum.md) |
| [gtaa_trend_filter.py](../../code/strategies/gtaa_trend_filter.py) | 5 个资产类别 + 10 个月均线过滤 | [指南](../strategies/multi-asset/trend-filter-asset-allocation.md) |
| [dual_momentum.py](../../code/strategies/dual_momentum.py) | 美股 vs 国际股票，否则持有债券 | [指南](../strategies/multi-asset/dual-momentum.md) |
| [risk_parity.py](../../code/strategies/risk_parity.py) | 波动率倒数加权 vs 60/40 | [指南](../strategies/multi-asset/risk-parity.md) |
| [volatility_targeting.py](../../code/strategies/volatility_targeting.py) | 对单一资产保持恒定风险敞口 | [指南](../strategies/multi-asset/volatility-targeting.md) |
| [crypto_trend.py](../../code/strategies/crypto_trend.py) | BTC/ETH 高于 50 日均线时持有，按波动率配置仓位 | [指南](../strategies/crypto/crypto-trend-following.md) |

每个脚本都接受 `--tickers`、`--start`、`--end`、`--cost-bps`、`--synthetic`、`--plot`，以及各自的参数（`--help` 会列出）。

## 写你自己的

```python
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from qtlib import base_args, load_prices, backtest, report, rebalance_monthly

a = base_args("my idea", ["SPY", "TLT", "GLD"]).parse_args()
px = load_prices(a.tickers, a.start, a.end, a.synthetic)
signal = (px > px.rolling(200).mean()).astype(float)        # 你的规则，只用过去的数据
weights = rebalance_monthly(signal / len(a.tickers))
report(backtest(px, weights, a.cost_bps), "my idea")
```

或者让 GPT-6.3 Astra 来做：打开仓库，输入 `/backtest <用一句话描述你的想法>`。

## 局限（有意为之）

这是一个**教学引擎**：日线、收盘到收盘成交、简单的成本模型、不按规模建模滑点、使用带幸存者偏差的免费 Yahoo 数据。做严肃的研究，请转向[工具](../tools/README.md)中的框架，并阅读[回测陷阱](../backtesting/pitfalls.md)。

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../code/README.md) · **简体中文** · [日本語](../../ja/code/README.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
