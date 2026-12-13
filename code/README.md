# 🧪 Runnable code

13 small, readable Python backtests sharing one honest engine, [`qtlib.py`](qtlib.py). Every script:

- ✅ trades on the **next bar** after a signal (no look-ahead)
- ✅ charges **costs** on every trade (default 10 bps; crypto 20 bps)
- ✅ prints **net and gross** stats for the **full sample and an untouched last-30% hold-out**
- ✅ runs **offline** with `--synthetic` (random data, so a good strategy should *not* look brilliant)
- ✅ saves an equity curve with `--plot`

## Bybit spot

[bybit_spot.py](bybit_spot.py) reads public Bybit Global V5 data and simulates
spot trades locally. No credentials or additional packages are needed with Python 3.11.
Run these commands from the repository root.

```sh
python code/bybit_spot.py closes --days 365
python code/bybit_spot.py balance
python code/bybit_spot.py buy BTCUSDC 20 --fee-bps 25
python code/bybit_spot.py sell BTCUSDC
python -m unittest discover -s code -p test_bybit_spot.py
```

The CSV contains 1 to 999 consecutive completed UTC days for BTCUSDC and ETHUSDC.
The account starts with 100 USDC and stores fills in data/paper.sqlite3 relative
to the working directory. Use `--db data/second.sqlite3` before the command for
a separate account. Both pairs share one cash balance.

A buy spends up to the specified USDC budget including fees. A sell closes the
entire position if it meets the minimum. The simulator rounds down to the base
increment and rejects trades beyond the displayed best ask or bid size.
Fees are modeled in USDC at 25 basis points per side by default. Adjust them
for your account. Regional markets, fee currency, latency and actual fills can
differ. The simulator has no live order route or automatic strategy.

## Setup (2 minutes)

```bash
git clone https://github.com/maxdeg0/awesome-astra-trading
cd awesome-astra-trading
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r code/requirements.txt
python code/strategies/time_series_momentum.py --synthetic
```

Then try real data (downloads from Yahoo Finance): `python code/strategies/time_series_momentum.py`

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=Run%20every%20script%20in%20code%2Fstrategies%20with%20--synthetic%2C%20collect%20the%20full-sample%20net%20Sharpe%20and%20max%20drawdown%20of%20each%20into%20one%20table%2C%20and%20explain%20why%20results%20on%20random%20data%20should%20be%20close%20to%20zero.%20Then%20pick%20the%20script%20that%20looks%20best%20on%20random%20data%20and%20check%20whether%20that%27s%20a%20bug%20or%20chance.&repo=MAXdeg0%2Fawesome-astra-trading)

## Execution study

[Compare passive entries, rotation, local filtering and independent strategies](EXECUTION.md) or inspect the [flow and open interest tests](FLOW.md).

## The scripts

| Script | Strategy | Guide |
|---|---|---|
| [momentum_cross_sectional.py](strategies/momentum_cross_sectional.py) | 12-1 momentum across sector ETFs, long-short | [guide](../strategies/equities/cross-sectional-momentum.md) |
| [short_term_reversal.py](strategies/short_term_reversal.py) | Weekly losers vs winners: watch costs kill it | [guide](../strategies/equities/short-term-reversal.md) |
| [low_volatility.py](strategies/low_volatility.py) | Hold the calmest 30% of stocks | [guide](../strategies/equities/low-volatility.md) |
| [betting_against_beta.py](strategies/betting_against_beta.py) | Beta-neutral long low-beta / short high-beta | [guide](../strategies/equities/betting-against-beta.md) |
| [pairs_trading.py](strategies/pairs_trading.py) | Rolling hedge ratio + z-score entries/exits | [guide](../strategies/equities/pairs-trading.md) |
| [turn_of_month.py](strategies/turn_of_month.py) | Hold the index only around month-end | [guide](../strategies/equities/turn-of-the-month.md) |
| [overnight_vs_intraday.py](strategies/overnight_vs_intraday.py) | Where do returns come from: night or day? | [guide](../strategies/equities/overnight-vs-intraday.md) |
| [time_series_momentum.py](strategies/time_series_momentum.py) | Trend following across 10 asset classes, vol-sized | [guide](../strategies/multi-asset/time-series-momentum.md) |
| [gtaa_trend_filter.py](strategies/gtaa_trend_filter.py) | 5 asset classes with a 10-month moving-average filter | [guide](../strategies/multi-asset/trend-filter-asset-allocation.md) |
| [dual_momentum.py](strategies/dual_momentum.py) | US vs international stocks, else bonds | [guide](../strategies/multi-asset/dual-momentum.md) |
| [risk_parity.py](strategies/risk_parity.py) | Inverse-volatility weights vs 60/40 | [guide](../strategies/multi-asset/risk-parity.md) |
| [volatility_targeting.py](strategies/volatility_targeting.py) | Constant-risk exposure to one asset | [guide](../strategies/multi-asset/volatility-targeting.md) |
| [crypto_trend.py](strategies/crypto_trend.py) | BTC/ETH above their 50-day average, vol-sized | [guide](../strategies/crypto/crypto-trend-following.md) |

Every script accepts `--tickers`, `--start`, `--end`, `--cost-bps`, `--synthetic`, `--plot`, plus its own parameters (`--help` lists them).

## Futures research

[Run the ETHUSDT study](FUTURES.md) with historical funding, walk-forward selection and cost stress tests.

## Write your own

```python
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from qtlib import base_args, load_prices, backtest, report, rebalance_monthly

a = base_args("my idea", ["SPY", "TLT", "GLD"]).parse_args()
px = load_prices(a.tickers, a.start, a.end, a.synthetic)
signal = (px > px.rolling(200).mean()).astype(float)        # your rule, using past data only
weights = rebalance_monthly(signal / len(a.tickers))
report(backtest(px, weights, a.cost_bps), "my idea")
```

Or let GPT-6.3 Astra do it: open the repo and type `/backtest <your idea in one sentence>`.

## Ten-account comparison

[Compare maker and taker execution on live public depth and trades](LAB.md).

## Autonomous paper account

[Run the local ETHUSDT simulator](PAPER.md) or [compare the strategy trials](PHASE2_STUDY.md).

## Limits (on purpose)

This is a **teaching engine**: daily bars, close-to-close fills, a simple cost model, no slippage modelling by size, free Yahoo data with survivorship bias. For serious research move to the frameworks in [tools](../tools/README.md) and read [backtesting pitfalls](../backtesting/pitfalls.md).

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/code/README.md) · [日本語](../ja/code/README.md)</sub>

</div>
