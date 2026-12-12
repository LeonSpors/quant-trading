<sub>🌐 [English](../../tools/README.md) · [简体中文](../../zh-CN/tools/README.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../tools/README.md)が優先されます。

# 🧰 クオンツトレーディングのオープンソースライブラリ

厳選した、意見のはっきりしたリストです。各項目に**どんなときに使うか**を一文で書いています。⭐ = 最初の一歩に最適。依存する前に GitHub で最新コミットの日付を確認してください。トレーディング系ライブラリはメンテナンスが止まることがよくあります。

**ジャンプ：**[バックテスト](#バックテストと研究フレームワーク) · [実運用とボット](#実運用エンジンとボット) · [暗号資産](#暗号資産) · [指標](#指標とテクニカル分析) · [パフォーマンスとリスク](#パフォーマンスリスクポートフォリオ分析) · [ポートフォリオ最適化](#ポートフォリオ最適化) · [プライシングとデリバティブ](#プライシングとデリバティブ) · [データ](#データ取得) · [機械学習と AI](#機械学習と-ai) · [時系列](#時系列と統計) · [保存と計算](#保存と計算) · [可視化](#可視化) · [AI エージェント](#ai-トレーディングエージェント)

> [!TIP]
> **GPT-6.3 Astra** に直接つなげるツールを探していますか？[MCP サーバー](../astra/mcp-skills-agents.md)を見てください。ライセンスと活動度の評価付きの、93 個のオープンソース「リポジトリの中のヘッジファンド」は **[hft.md/open-hf](https://hft.md/open-hf/)** へ。

## バックテストと研究フレームワーク

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| ⭐ [backtesting.py](https://github.com/kernc/backtesting.py) | Python | 小さくて読みやすい単一資産バックテスターが欲しい。GPT-6.3 Astra に戦略を書かせる最初のターゲットに最適 |
| ⭐ [vectorbt](https://github.com/polakowo/vectorbt) | Python | pandas/NumPy/Numba で何千ものパラメータの組み合わせを高速に試したい |
| [bt](https://github.com/pmorissette/bt) | Python | 個々の取引ではなく、ポートフォリオとリバランス「アルゴ」で考える |
| [pysystemtrade](https://github.com/robcarver17/pysystemtrade) | Python | Rob Carver の本のスタイルの、完全な先物トレンドフォローシステムが欲しい |
| [Backtrader](https://github.com/mementum/backtrader) | Python | チュートリアルが豊富な定番のイベント駆動フレームワークが必要（開発は鈍化） |
| [Zipline (reloaded)](https://github.com/stefan-jansen/zipline-reloaded) | Python | Quantopian 風の pipeline API が欲しい。ML4T の著者がメンテナンス |
| [PyBroker](https://github.com/edtechre/pybroker) | Python | ウォークフォワードとブートストラップ指標を内蔵した機械学習ベースの戦略 |
| [QuantConnect LEAN](https://github.com/QuantConnect/Lean) | C# / Python | 1 つのエンジンで複数資産クラスの研究、バックテスト、実運用をしたい |
| [NautilusTrader](https://github.com/nautechsystems/nautilus_trader) | Rust / Python | 高性能が必要で、バックテストと実運用でまったく同じコードを使いたい |
| [hftbacktest](https://github.com/nkaz001/hftbacktest) | Rust / Python | キュー位置とレイテンシを考慮した HFT / マーケットメイク戦略をテストする |
| [Qlib](https://github.com/microsoft/qlib) | Python | エンドツーエンドの機械学習ファクター研究（Microsoft） |
| [cvxportfolio](https://github.com/cvxgrp/cvxportfolio) | Python | スタンフォードの凸最適化グループによる多期間最適化 + バックテスト |

## 実運用エンジンとボット

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| [Hummingbot](https://github.com/hummingbot/hummingbot) | Python | CEX と DEX でのマーケットメイクと裁定取引 |
| [Lumibot](https://github.com/Lumiwealth/lumibot) | Python | 複数のブローカーでバックテストから実運用へスムーズに移行 |
| [vn.py](https://github.com/vnpy/vnpy) | Python | 中国市場で人気のフル機能プラットフォーム |
| [ib_async](https://github.com/ib-api-reloaded/ib_async) | Python | Python からインタラクティブ・ブローカーズに接続（ib_insync の後継） |
| [alpaca-py](https://github.com/alpacahq/alpaca-py) | Python | 無料のペーパートレードがある Alpaca 公式 SDK |

## 暗号資産

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| ⭐ [CCXT](https://github.com/ccxt/ccxt) | JS / Python / ほか | 1 つの API で 100 以上の取引所：データ、注文、資金調達率 |
| [Freqtrade](https://github.com/freqtrade/freqtrade) | Python | バックテスト、ハイパーパラメータ最適化、ドライランを備えた完全な暗号資産ボット |
| [Jesse](https://github.com/jesse-ai/jesse) | Python | 暗号資産戦略の「研究 → 実運用」がすっきりしたワークフロー |
| [Cryptofeed](https://github.com/bmoscon/cryptofeed) | Python | 多数の取引所からの正規化されたリアルタイム websocket データ |
| [OctoBot](https://github.com/Drakkar-Software/OctoBot) | Python | Web UI 付きの設定可能なボット |

## 指標とテクニカル分析

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| [TA-Lib (Python wrapper)](https://github.com/TA-Lib/ta-lib-python) | C / Python | 150 以上の指標の標準ライブラリ。高速 |
| [pandas-ta-classic](https://github.com/xgboosted/pandas-ta-classic) | Python | pandas の DataFrame 上で直接指標を計算（コミュニティ維持のフォーク） |
| [ta](https://github.com/bukosabino/ta) | Python | 軽量な純 pandas の指標ライブラリ |

## パフォーマンス、リスク、ポートフォリオ分析

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| ⭐ [QuantStats](https://github.com/ranaroussi/quantstats) | Python | リターン系列の完全なレポートを 1 行で |
| [ffn](https://github.com/pmorissette/ffn) | Python | 手早いパフォーマンス統計と補助関数 |
| [empyrical-reloaded](https://github.com/stefan-jansen/empyrical-reloaded) | Python | 標準的なリスク/リターン指標（メンテナンス中のフォーク） |
| [pyfolio-reloaded](https://github.com/stefan-jansen/pyfolio-reloaded) | Python | 定番の Quantopian 風レポート（メンテナンス中のフォーク） |

## ポートフォリオ最適化

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| ⭐ [skfolio](https://github.com/skfolio/skfolio) | Python | scikit-learn 流で、正しい交差検証付きのポートフォリオモデル |
| [PyPortfolioOpt](https://github.com/robertmartin8/PyPortfolioOpt) | Python | 数行で平均分散、Black–Litterman、HRP |
| [Riskfolio-Lib](https://github.com/dcajasn/Riskfolio-Lib) | Python | 数十種類のリスク尺度（CVaR、ドローダウン）とリスクパリティの変種 |

## プライシングとデリバティブ

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| [QuantLib](https://github.com/lballabio/QuantLib) | C++（Python バインディング） | 実務レベルの債券、スワップ、オプションのプライシング |
| [FinancePy](https://github.com/domokane/FinancePy) | Python | 読みやすい債券・株式・為替・クレジットデリバティブの評価とリスク |
| [py_vollib](https://github.com/vollib/py_vollib) | Python | Black–Scholes、インプライド・ボラティリティ、グリークスを高速に計算 |

## データ取得

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| ⭐ [yfinance](https://github.com/ranaroussi/yfinance) | Python | Yahoo からの無料の日次/日中価格（非公式。学習には十分） |
| [OpenBB](https://github.com/OpenBB-finance/OpenBB) | Python | 1 つのインターフェースで数十のデータ提供元 |
| [pandas-datareader](https://github.com/pydata/pandas-datareader) | Python | FRED、Fama–French ファクター、その他のリモートソース |
| [edgartools](https://github.com/dgunning/edgartools) | Python | SEC 提出書類、XBRL ファンダメンタルズ、13F、インサイダー取引 |
| [AKShare](https://github.com/akfamily/akshare) | Python | 巨大な無料データカタログ。中国市場データに最も強い |
| [FinanceDatabase](https://github.com/JerBouma/FinanceDatabase) | Python | ティッカー探し：分類済みの 30 万以上の銘柄 |
| [FinanceToolkit](https://github.com/JerBouma/FinanceToolkit) | Python | 生の財務諸表から比率やモデルを透明に計算 |

さらに：[データソースガイド](data-sources.md)

## 機械学習と AI

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| [scikit-learn](https://github.com/scikit-learn/scikit-learn) | Python | 線形モデル、木モデル、パイプライン：ここから始める |
| [LightGBM](https://github.com/microsoft/LightGBM) / [XGBoost](https://github.com/dmlc/xgboost) | C++ / Python | 表形式の特徴量に対する勾配ブースティング |
| [PyTorch](https://github.com/pytorch/pytorch) | Python | 本当に必要なときだけディープラーニング |
| [Machine Learning for Trading (code)](https://github.com/stefan-jansen/machine-learning-for-trading) | Python | 書籍 ML4T に付属する数百のノートブック |
| [FinRL](https://github.com/AI4Finance-Foundation/FinRL) | Python | 強化学習によるトレーディング実験 |
| [FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) | Python | オープンな金融言語モデルとデータセット |

## 時系列と統計

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| ⭐ [statsmodels](https://github.com/statsmodels/statsmodels) | Python | t 値付きの回帰、ADF 検定、ARIMA、共和分 |
| [arch](https://github.com/bashtage/arch) | Python | GARCH モデル、ブートストラップ、単位根検定 |
| [Prophet](https://github.com/facebook/prophet) | Python | 季節性のあるビジネス予測（リターン予測にはほとんど役立たない） |
| [tsfresh](https://github.com/blue-yonder/tsfresh) | Python | 時系列特徴量の自動抽出 |

## 保存と計算

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| ⭐ [DuckDB](https://github.com/duckdb/duckdb) | C++ | ノート PC 上で parquet ファイルに高速 SQL |
| [ArcticDB](https://github.com/man-group/ArcticDB) | C++ / Python | バージョン管理付きの高性能時系列ストレージ（Man Group） |
| [Polars](https://github.com/pola-rs/polars) | Rust / Python | 大きなデータセットでより速い DataFrame エンジン |
| [Ray](https://github.com/ray-project/ray) / [Dask](https://github.com/dask/dask) | Python | 大規模なパラメータ探索を並列実行 |

## 可視化

| プロジェクト | 言語 | 使いどき |
|---|---|---|
| [mplfinance](https://github.com/matplotlib/mplfinance) | Python | matplotlib でローソク足チャート |
| [Plotly](https://github.com/plotly/plotly.py) | Python | インタラクティブなチャートとダッシュボード |
| [Lightweight Charts](https://github.com/tradingview/lightweight-charts) | JS | 自分の Web アプリで TradingView 風チャート |
| [Streamlit](https://github.com/streamlit/streamlit) | Python | 研究スクリプトを数分でダッシュボードに |

## AI トレーディングエージェント

| プロジェクト | 使いどき |
|---|---|
| [TradingAgents](https://github.com/TauricResearch/TradingAgents) | マルチエージェントのトレーディングデスク（アナリスト、リサーチャー、トレーダー、リスク）を研究する |
| [ai-hedge-fund](https://github.com/virattt/ai-hedge-fund) | 有名投資家を模したエージェントがどう議論するかを学ぶ（教育用のみ） |


[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Python%20%E3%81%AE%E3%83%90%E3%83%83%E3%82%AF%E3%83%86%E3%82%B9%E3%83%88%E3%83%95%E3%83%AC%E3%83%BC%E3%83%A0%E3%83%AF%E3%83%BC%E3%82%AF%E3%82%92%E9%81%B8%E3%82%93%E3%81%A7%E3%81%84%E3%81%BE%E3%81%99%E3%80%82backtesting.py%E3%80%81vectorbt%E3%80%81bt%E3%80%81Backtrader%E3%80%81Zipline-reloaded%E3%80%81LEAN%E3%80%81NautilusTrader%20%E3%82%92%E3%80%81%E5%AD%A6%E7%BF%92%E3%82%B3%E3%82%B9%E3%83%88%E3%80%81%E9%80%9F%E5%BA%A6%E3%80%81%E8%A4%87%E6%95%B0%E8%B3%87%E7%94%A3%E5%AF%BE%E5%BF%9C%E3%80%81%E5%AE%9F%E9%81%8B%E7%94%A8%E3%81%B8%E3%81%AE%E9%81%93%E3%80%81%E3%83%A1%E3%83%B3%E3%83%86%E3%83%8A%E3%83%B3%E3%82%B9%E7%8A%B6%E6%B3%81%E3%80%81%E6%9C%80%E9%81%A9%E3%81%AA%E7%94%A8%E9%80%94%E3%81%A7%E6%AF%94%E8%BC%83%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E5%88%9D%E5%BF%83%E8%80%85%E5%90%91%E3%81%91%E3%80%81%E3%83%95%E3%82%A1%E3%82%AF%E3%82%BF%E3%83%BC%E7%A0%94%E7%A9%B6%E5%90%91%E3%81%91%E3%80%81%E6%9A%97%E5%8F%B7%E8%B3%87%E7%94%A3%E3%81%AE%E5%AE%9F%E9%81%8B%E7%94%A8%E5%90%91%E3%81%91%E3%81%AB%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%201%20%E3%81%A4%E3%81%9A%E3%81%A4%E6%8E%A8%E8%96%A6%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%83%A1%E3%83%B3%E3%83%86%E3%83%8A%E3%83%B3%E3%82%B9%E7%8A%B6%E6%B3%81%E3%81%AF%E5%A4%89%E3%82%8F%E3%81%A3%E3%81%A6%E3%81%84%E3%82%8B%E5%8F%AF%E8%83%BD%E6%80%A7%E3%81%8C%E3%81%82%E3%82%8B%E3%81%AE%E3%81%A7%E3%80%81%E3%81%9D%E3%81%AE%E7%A2%BA%E8%AA%8D%E6%96%B9%E6%B3%95%E3%82%82%E6%95%99%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../tools/README.md) · [简体中文](../../zh-CN/tools/README.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
