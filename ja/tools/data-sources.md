<sub>🌐 [English](../../tools/data-sources.md) · [简体中文](../../zh-CN/tools/data-sources.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../tools/data-sources.md)が優先されます。

<sub>[ツール](README.md)</sub>

# 📡 データソース

良い研究は、本当に理解しているデータから始まります。学習には無料データで十分です。結果を信じる前に、その限界を知っておきましょう。

## 株式と ETF

| ソース | コスト | メモ |
|---|---|---|
| Yahoo Finance（[yfinance](https://github.com/ranaroussi/yfinance) 経由） | 無料 | 調整済み日次価格、長い履歴。非公式で時々欠損あり。**現在の**ティッカーのみ（サバイバーシップ・バイアス） |
| [Alpha Vantage](https://quants.md/mcps/alpha-vantage-mcp/) | 無料キー / 有料 | 価格、ファンダメンタルズ、グリークス付きオプション、指標。GPT-6.3 Astra 向けの公式 MCP あり |
| [Massive（旧 Polygon）](https://quants.md/mcps/mcp-massive/) | 無料枠 / 有料 | 株式、オプション、為替、暗号資産、ニュース。公式 MCP |
| [Financial Datasets](https://quants.md/mcps/financial-datasets-mcp-server/) | 有料 | AI エージェント向けに整えた価格、財務諸表、提出書類 |
| [SEC EDGAR](https://www.sec.gov/edgar/search/) | 無料 | 米国の公式提出書類。[edgartools](https://github.com/dgunning/edgartools) か [SEC EDGAR MCP](https://quants.md/mcps/sec-edgar-mcp/) を使う |
| ブローカー API（Alpaca、IBKR、Zerodha など） | 口座が必要 | 多くの場合、無料で最良のリアルタイムデータ。[ブローカーと API](brokers-and-apis.md)を参照 |
| [quants.md のインド市場](https://quants.md/brokers/zerodha/) | 無料 / 口座 | Kite MCP とコミュニティサーバー経由の NSE/BSE |

## ファクターと学術データ

| ソース | メモ |
|---|---|
| [Ken French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) | 1926 年まで遡る無料のファクターリターン（市場、サイズ、バリュー、モメンタム、収益性、投資）。「自分のアルファは単なるファクターでは？」を確かめる必須ツール |
| [AQR datasets](https://www.aqr.com/Insights/Datasets) | 無料のファクター・戦略リターン系列（バリュー、モメンタム、クオリティ、BAB、時系列モメンタム） |
| [Open Source Asset Pricing](https://www.openassetpricing.com/) | 公表済みの株式リターン予測因子 200 以上の無料再現 |

## マクロ

| ソース | メモ |
|---|---|
| [FRED](https://fred.stlouisfed.org/) | 80 万以上の米国・世界のマクロ系列。GPT-6.3 Astra 向けの [FRED MCP](https://quants.md/mcps/fred-mcp-server/) あり。データ改定に注意：当時点のデータが必要なら ALFRED の過去版を使う |
| [World Bank](https://data.worldbank.org/)、[IMF](https://data.imf.org/)、[OECD](https://data.oecd.org/) | 国際比較のマクロデータ |

## 先物、為替、オプション

| ソース | メモ |
|---|---|
| ブローカー API（IBKR） | 口座があれば先物とオプションのデータ |
| [CBOE](https://www.cboe.com/) | VIX と指数オプションのデータ。一部無料 |
| [QuantConnect](https://quants.md/brokers/quantconnect/) | プラットフォーム内の大規模な複数資産データ。公式 MCP |

## 暗号資産とオンチェーン

| ソース | メモ |
|---|---|
| [CCXT](https://github.com/ccxt/ccxt) 経由の取引所 API | 100 以上の取引所の無料ローソク足、板、資金調達率 |
| [CoinGecko](https://quants.md/mcps/coingecko-mcp/) | 無料・キー不要のマーケットデータ。ホスト型 MCP |
| [DexPaprika](https://quants.md/mcps/dexpaprika-mcp/) | 30 以上のチェーンの DEX プールと取引。キー不要 |
| [Bitquery](https://quants.md/mcps/bitquery-mcp/) | オンチェーン取引の分析 |
| [0xArchive](https://quants.md/mcps/0xarchive-mcp/) | Hyperliquid と Lighter の過去の板、約定、資金調達率 |

何を測る価値があるかは[オンチェーンデータ](../onchain/onchain-data.md)を参照。

## 誰が何を取引しているか（公開提出書類）

13F 保有、インサイダー取引、議員の取引、空売りポジション、クジラのウォレット：hft.md には **[58 個の無料トラッカー](https://hft.md/insider/)** の一覧があり、**[Jane Street ライブ端末](https://hft.md/js-live/)** では Jane Street の提出済みポジションを見られます。

## データ衛生チェックリスト

- [ ] 株式分割・配当で調整済み（または自分で調整した）
- [ ] 消滅/上場廃止した資産を含む、またはサバイバーシップ・バイアスを認めている
- [ ] タイムスタンプとタイムゾーンが揃っている
- [ ] ポイント・イン・タイム：ファンダメンタルズ/マクロは**当時**わかっていた値で、後の改定値ではない
- [ ] 目視確認済み：プロットしてスパイクや平らな線を探した

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E4%BA%88%E7%AE%97%E3%82%BC%E3%83%AD%E3%81%A7%E3%80%81%E7%B1%B3%E5%9B%BD%E6%A0%AA%E6%88%A6%E7%95%A5%E3%82%92%E3%83%90%E3%83%83%E3%82%AF%E3%83%86%E3%82%B9%E3%83%88%E3%81%99%E3%82%8B%E3%81%9F%E3%82%81%E3%81%AE%E3%81%8D%E3%82%8C%E3%81%84%E3%81%AA%E6%97%A5%E6%AC%A1%E3%83%87%E3%83%BC%E3%82%BF%E3%82%BB%E3%83%83%E3%83%88%E3%82%92%E4%BD%9C%E3%82%8A%E3%81%9F%E3%81%84%E3%81%A7%E3%81%99%E3%80%82%E6%9C%80%E8%89%AF%E3%81%AE%E7%84%A1%E6%96%99%E3%82%BD%E3%83%BC%E3%82%B9%E3%80%81%E3%82%B5%E3%83%90%E3%82%A4%E3%83%90%E3%83%BC%E3%82%B7%E3%83%83%E3%83%97%E3%83%BB%E3%83%90%E3%82%A4%E3%82%A2%E3%82%B9%E3%83%BB%E6%A0%AA%E5%BC%8F%E5%88%86%E5%89%B2%E3%83%BB%E9%85%8D%E5%BD%93%E3%83%BB%E4%B8%8A%E5%A0%B4%E5%BB%83%E6%AD%A2%E3%81%AE%E6%89%B1%E3%81%84%E6%96%B9%E3%80%81%E4%BF%9D%E5%AD%98%E6%96%B9%E6%B3%95%EF%BC%88parquet%20%2B%20DuckDB%EF%BC%89%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E3%83%87%E3%83%BC%E3%82%BF%E3%82%92%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89%E3%83%BB%E6%A4%9C%E8%A8%BC%E3%83%BB%E3%82%AD%E3%83%A3%E3%83%83%E3%82%B7%E3%83%A5%E3%81%99%E3%82%8B%20Python%20%E3%82%B3%E3%83%BC%E3%83%89%E3%82%92%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../tools/data-sources.md) · [简体中文](../../zh-CN/tools/data-sources.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
