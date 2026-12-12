<sub>🌐 [English](../../onchain/README.md) · [简体中文](../../zh-CN/onchain/README.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../onchain/README.md)が優先されます。

# 🪙 オンチェーンと暗号資産のクオンツ

暗号資産市場は 24 時間 365 日動き、板や取引を公開し、他の市場にはない商品（パーペチュアル・スワップ、AMM、オンチェーンの予測市場）があります。新米クオンツにとって最高の練習場であり、最も破産しやすい場所でもあります。

| ページ | 内容 |
|---|---|
| [🔄 DeFi と AMM](defi-and-amms.md) | 自動マーケットメイカーの値付け、インパーマネント・ロス、LP はボラティリティ売り、MEV |
| [🔎 オンチェーンデータ](onchain-data.md) | オンチェーンで測れるもの、無料のデータソース、証拠のあるシグナル |
| [🎲 予測市場](prediction-markets.md) | Polymarket と Kalshi：価格は確率、較正、サイズ |

## ライブラリにある暗号資産の戦略

- [暗号資産のトレンドフォロー](../strategies/crypto/crypto-trend-following.md)（[実行できるコード](../../code/strategies/crypto_trend.py)付き）
- [暗号資産のファクター：サイズとモメンタム](../strategies/crypto/crypto-cross-sectional-factors.md)
- [資金調達率キャリー / 現先ベーシス](../strategies/crypto/funding-rate-basis.md)
- [マーケットメイク](../strategies/market-microstructure/market-making.md) · [板の不均衡](../strategies/market-microstructure/order-book-imbalance.md) · [予測市場のミスプライシング](../strategies/market-microstructure/prediction-market-mispricing.md)

## 暗号資産はどこが違うか（取引の前に読む）

| 違い | あなたにとっての意味 |
|---|---|
| 24 時間 365 日の市場 | 年率換算は 365 日。週末にも窓が開く。自動化か上限設定が必要 |
| ボラティリティは株の 3〜5 倍 | 同じリスクならポジションをずっと小さく |
| パーペチュアル＋資金調達率 | レバレッジが簡単で清算は自動。あなたのストップが取引所の清算エンジンになりうる |
| 取引所 / カウンターパーティのリスク | Mt. Gox、FTX：取引所が潰れればエッジは無意味。取引所を分散し、利益は引き出す |
| 生存者バイアスが極端 | 何千もの消えたコインが今日のリストにはない |
| スマートコントラクトのリスク | DeFi のコードは攻撃されうる。監査はリスクを減らすが消しはしない |
| データ品質がまちまち | 一部の取引所では水増し取引や偽の出来高。信頼できる取引所のデータを使う |

## 暗号資産向けの GPT-6.3 Astra ツール

- データ：[CoinGecko MCP](https://quants.md/mcps/coingecko-mcp/)（キー不要）· [DexPaprika MCP](https://quants.md/mcps/dexpaprika-mcp/) · [Bitquery MCP](https://quants.md/mcps/bitquery-mcp/) · [0xArchive MCP](https://quants.md/mcps/0xarchive-mcp/)（Hyperliquid/Lighter の履歴）
- 取引先：[CCXT](https://quants.md/brokers/ccxt/) · [Hyperliquid](https://quants.md/brokers/hyperliquid/) · [OKX](https://quants.md/brokers/okx/) · [Binance](https://quants.md/brokers/binance/) · [Kraken](https://quants.md/brokers/kraken/) · [Coinbase AgentKit](https://quants.md/brokers/coinbase/)
- クジラとスマートマネーを無料で追跡：[hft.md/insider](https://hft.md/insider/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E7%A7%81%E3%81%AF%E3%82%B7%E3%82%B9%E3%83%86%E3%83%9E%E3%83%86%E3%82%A3%E3%83%83%E3%82%AF%E3%81%AB%E3%81%AA%E3%82%8A%E3%81%9F%E3%81%84%E6%9A%97%E5%8F%B7%E8%B3%87%E7%94%A3%E3%83%88%E3%83%AC%E3%83%BC%E3%83%80%E3%83%BC%E3%81%A7%E3%81%99%E3%80%82%E6%9A%97%E5%8F%B7%E8%B3%87%E7%94%A3%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%82%92%E5%AD%A6%E3%81%B6%204%20%E9%80%B1%E9%96%93%E3%81%AE%E3%83%97%E3%83%A9%E3%83%B3%E3%82%92%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%EF%BC%9A1%20%E9%80%B1%E7%9B%AE%E3%81%AF%E3%83%87%E3%83%BC%E3%82%BF%E3%81%A8%E3%83%AA%E3%82%BF%E3%83%BC%E3%83%B3%E3%80%812%20%E9%80%B1%E7%9B%AE%E3%81%AF%E3%83%88%E3%83%AC%E3%83%B3%E3%83%89%E3%81%A8%E3%83%9C%E3%83%A9%E3%83%86%E3%82%A3%E3%83%AA%E3%83%86%E3%82%A3%E3%81%AB%E3%82%88%E3%82%8B%E3%82%B5%E3%82%A4%E3%82%BA%E3%80%813%20%E9%80%B1%E7%9B%AE%E3%81%AF%E8%B3%87%E9%87%91%E8%AA%BF%E9%81%94%E7%8E%87%E3%81%A8%E3%83%99%E3%83%BC%E3%82%B7%E3%82%B9%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%80%814%20%E9%80%B1%E7%9B%AE%E3%81%AF%E3%83%AA%E3%82%B9%E3%82%AF%E3%81%A8%E5%8F%96%E5%BC%95%E6%89%80%E3%81%AE%E5%AE%89%E5%85%A8%E6%80%A7%E3%80%82%E5%90%84%E9%80%B1%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%E3%80%81%E6%A6%82%E5%BF%B5%E3%80%81ccxt%20%E3%81%8B%E7%84%A1%E6%96%99%E3%83%87%E3%83%BC%E3%82%BF%E3%82%92%E4%BD%BF%E3%81%86%20Python%20%E3%81%AE%E3%83%9F%E3%83%8B%E3%83%97%E3%83%AD%E3%82%B8%E3%82%A7%E3%82%AF%E3%83%88%E3%80%81%E9%81%BF%E3%81%91%E3%82%8B%E3%81%B9%E3%81%8D%E3%82%88%E3%81%8F%E3%81%82%E3%82%8B%E9%96%93%E9%81%95%E3%81%84%E3%82%92%201%20%E3%81%A4%E6%8C%99%E3%81%92%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../onchain/README.md) · [简体中文](../../zh-CN/onchain/README.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
