<sub>🌐 [English](../../code/README.md) · [简体中文](../../zh-CN/code/README.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../code/README.md)が優先されます。

# 🧪 実行できるコード

1 つの誠実なエンジン [`qtlib.py`](../../code/qtlib.py) を共有する、小さくて読みやすい 13 の Python バックテスト。どのスクリプトも：

- ✅ シグナルの**次の足**で取引する（先読みなし）
- ✅ すべての取引に**コスト**を課す（デフォルト 10 bp、暗号資産 20 bp）
- ✅ **全期間と、手つかずの直近 30% のホールドアウト**について**ネットとグロス**の統計を表示
- ✅ `--synthetic` で**オフライン**実行（ランダムデータなので、良い戦略でもここでは素晴らしく見えて*はいけない*）
- ✅ `--plot` で資産曲線を保存

## セットアップ（2 分）

```bash
git clone https://github.com/maxdeg0/awesome-astra-trading
cd awesome-astra-trading
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r code/requirements.txt
python code/strategies/time_series_momentum.py --synthetic
```

次に実データを試しましょう（Yahoo Finance からダウンロード）：`python code/strategies/time_series_momentum.py`

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=code%2Fstrategies%20%E5%86%85%E3%81%AE%E3%81%99%E3%81%B9%E3%81%A6%E3%81%AE%E3%82%B9%E3%82%AF%E3%83%AA%E3%83%97%E3%83%88%E3%82%92%20--synthetic%20%E3%81%A7%E5%AE%9F%E8%A1%8C%E3%81%97%E3%80%81%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%AE%E5%85%A8%E6%9C%9F%E9%96%93%E3%83%8D%E3%83%83%E3%83%88%E3%81%AE%E3%82%B7%E3%83%A3%E3%83%BC%E3%83%97%E3%83%AC%E3%82%B7%E3%82%AA%E3%81%A8%E6%9C%80%E5%A4%A7%E3%83%89%E3%83%AD%E3%83%BC%E3%83%80%E3%82%A6%E3%83%B3%E3%82%92%201%20%E3%81%A4%E3%81%AE%E8%A1%A8%E3%81%AB%E3%81%BE%E3%81%A8%E3%82%81%E3%80%81%E3%83%A9%E3%83%B3%E3%83%80%E3%83%A0%E3%83%87%E3%83%BC%E3%82%BF%E3%81%A7%E3%81%AF%E7%B5%90%E6%9E%9C%E3%81%8C%E3%82%BC%E3%83%AD%E3%81%AB%E8%BF%91%E3%81%8F%E3%81%AA%E3%82%8B%E3%81%AF%E3%81%9A%E3%81%AE%E7%90%86%E7%94%B1%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%81%9D%E3%81%AE%E3%81%86%E3%81%88%E3%81%A7%E3%80%81%E3%83%A9%E3%83%B3%E3%83%80%E3%83%A0%E3%83%87%E3%83%BC%E3%82%BF%E3%81%A7%E6%9C%80%E3%82%82%E8%89%AF%E3%81%8F%E8%A6%8B%E3%81%88%E3%82%8B%E3%82%B9%E3%82%AF%E3%83%AA%E3%83%97%E3%83%88%E3%82%92%E9%81%B8%E3%81%B3%E3%80%81%E3%81%9D%E3%82%8C%E3%81%8C%E3%83%90%E3%82%B0%E3%81%8B%E5%81%B6%E7%84%B6%E3%81%8B%E3%82%92%E7%A2%BA%E8%AA%8D%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82&repo=MAXdeg0%2Fawesome-astra-trading)

## スクリプト一覧

| スクリプト | 戦略 | ガイド |
|---|---|---|
| [momentum_cross_sectional.py](../../code/strategies/momentum_cross_sectional.py) | セクター ETF の 12-1 モメンタム、ロングショート | [ガイド](../strategies/equities/cross-sectional-momentum.md) |
| [short_term_reversal.py](../../code/strategies/short_term_reversal.py) | 週次の負け組 vs 勝ち組：コストが利益を食いつぶす様子を見る | [ガイド](../strategies/equities/short-term-reversal.md) |
| [low_volatility.py](../../code/strategies/low_volatility.py) | 最も値動きの穏やかな 30% の銘柄を保有 | [ガイド](../strategies/equities/low-volatility.md) |
| [betting_against_beta.py](../../code/strategies/betting_against_beta.py) | ベータ中立：低ベータを買い / 高ベータを売り | [ガイド](../strategies/equities/betting-against-beta.md) |
| [pairs_trading.py](../../code/strategies/pairs_trading.py) | ローリングのヘッジ比率 + z スコアでの仕掛け/手仕舞い | [ガイド](../strategies/equities/pairs-trading.md) |
| [turn_of_month.py](../../code/strategies/turn_of_month.py) | 月末前後だけ指数を保有 | [ガイド](../strategies/equities/turn-of-the-month.md) |
| [overnight_vs_intraday.py](../../code/strategies/overnight_vs_intraday.py) | リターンはどこから来る？夜か昼か | [ガイド](../strategies/equities/overnight-vs-intraday.md) |
| [time_series_momentum.py](../../code/strategies/time_series_momentum.py) | 10 の資産クラスでのトレンドフォロー、ボラティリティでサイジング | [ガイド](../strategies/multi-asset/time-series-momentum.md) |
| [gtaa_trend_filter.py](../../code/strategies/gtaa_trend_filter.py) | 5 つの資産クラス + 10 か月移動平均フィルター | [ガイド](../strategies/multi-asset/trend-filter-asset-allocation.md) |
| [dual_momentum.py](../../code/strategies/dual_momentum.py) | 米国株 vs 海外株、それ以外は債券 | [ガイド](../strategies/multi-asset/dual-momentum.md) |
| [risk_parity.py](../../code/strategies/risk_parity.py) | ボラティリティの逆数ウェイト vs 60/40 | [ガイド](../strategies/multi-asset/risk-parity.md) |
| [volatility_targeting.py](../../code/strategies/volatility_targeting.py) | 1 つの資産へのリスク一定のエクスポージャー | [ガイド](../strategies/multi-asset/volatility-targeting.md) |
| [crypto_trend.py](../../code/strategies/crypto_trend.py) | BTC/ETH が 50 日平均を上回るときに保有、ボラティリティでサイジング | [ガイド](../strategies/crypto/crypto-trend-following.md) |

どのスクリプトも `--tickers`、`--start`、`--end`、`--cost-bps`、`--synthetic`、`--plot` と、それぞれ固有のパラメータを受け付けます（`--help` で一覧表示）。

## 自分で書く

```python
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from qtlib import base_args, load_prices, backtest, report, rebalance_monthly

a = base_args("my idea", ["SPY", "TLT", "GLD"]).parse_args()
px = load_prices(a.tickers, a.start, a.end, a.synthetic)
signal = (px > px.rolling(200).mean()).astype(float)        # あなたのルール。過去データのみを使う
weights = rebalance_monthly(signal / len(a.tickers))
report(backtest(px, weights, a.cost_bps), "my idea")
```

または GPT-6.3 Astra に任せましょう：リポジトリを開いて `/backtest <アイデアを一文で>` と入力します。

## 制約（意図的なもの）

これは**教育用エンジン**です：日足、終値から終値での約定、単純なコストモデル、サイズに応じたスリッページのモデル化なし、サバイバーシップ・バイアスのある無料の Yahoo データ。本格的な研究には[ツール](../tools/README.md)のフレームワークに移り、[バックテストの落とし穴](../backtesting/pitfalls.md)を読んでください。

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../code/README.md) · [简体中文](../../zh-CN/code/README.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
