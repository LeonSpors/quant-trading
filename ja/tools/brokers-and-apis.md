<sub>🌐 [English](../../tools/brokers-and-apis.md) · [简体中文](../../zh-CN/tools/brokers-and-apis.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../tools/brokers-and-apis.md)が優先されます。

<sub>[ツール](README.md)</sub>

# 🏦 システマティックトレーダーのためのブローカーと API

ブローカーは **API**、**ペーパートレード**、**コスト**、**必要な市場**で選びます。GPT-6.3 Astra に接続するのは、[ガードレール](../astra/guardrails.md)を整えてからにしましょう。

| プラットフォーム | 市場 | ペーパー | GPT-6.3 Astra ツール |
|---|---|---|---|
| **Alpaca** | 米国株、ETF、オプション、暗号資産 | ✅ 無料 | [quants.md/brokers/alpaca](https://quants.md/brokers/alpaca/) |
| **Interactive Brokers** | 世界の株式、先物、オプション、為替、債券 | ✅ | [quants.md/brokers/interactive-brokers](https://quants.md/brokers/interactive-brokers/) |
| **tastytrade** | 米国オプション、先物、株式 | サンドボックス | [quants.md/brokers/tastytrade](https://quants.md/brokers/tastytrade/) |
| **Charles Schwab** | 米国株、オプション | 場合による | [schwab-mcp](https://quants.md/mcps/schwab-mcp/) |
| **Public / Webull / Robinhood** | 米国の複数資産 | 場合による | [Public](https://quants.md/brokers/public/) · [Webull](https://quants.md/brokers/webull/) · [Robinhood](https://quants.md/brokers/robinhood/) |
| **Zerodha（Kite）** | インド NSE/BSE、先物オプション | サードパーティ経由 | [quants.md/brokers/zerodha](https://quants.md/brokers/zerodha/) |
| **Trading 212** | 欧州/英国の株式と ETF | デモ口座 | [quants.md/brokers/trading212](https://quants.md/brokers/trading212/) |
| **MetaTrader 5** | 為替、CFD | デモ口座 | [quants.md/brokers/metatrader](https://quants.md/brokers/metatrader/) |
| **Binance / OKX / Kraken / Bitget / Coinbase** | 暗号資産の現物とデリバティブ | テストネット | [Binance](https://quants.md/brokers/binance/) · [OKX](https://quants.md/brokers/okx/) · [Kraken](https://quants.md/brokers/kraken/) · [Bitget](https://quants.md/brokers/bitget/) · [Coinbase](https://quants.md/brokers/coinbase/) |
| **CCXT**（100 以上の取引所） | 暗号資産 | 取引所のテストネット | [quants.md/brokers/ccxt](https://quants.md/brokers/ccxt/) |
| **Hyperliquid** | オンチェーン無期限先物 | テストネット | [quants.md/brokers/hyperliquid](https://quants.md/brokers/hyperliquid/) |
| **Polymarket / Kalshi** | 予測市場 | — | [Polymarket](https://quants.md/brokers/polymarket/) · [Kalshi](https://quants.md/brokers/kalshi/) |
| **QuantConnect** | 研究 + 複数ブローカー経由の実運用 | ✅ | [quants.md/brokers/quantconnect](https://quants.md/brokers/quantconnect/) |
| **TradingView** | チャート、Pine Script、アラート | ペーパー | [quants.md/brokers/tradingview](https://quants.md/brokers/tradingview/) |

> 機能、手数料、利用可否は変わり、国によっても異なります。口座開設の前に各プラットフォームの公式サイトを確認してください。

## 選ぶ前に確認すること

- [ ] API はドキュメントが整い、安定していて、レート制限に余裕があるか？
- [ ] 本番 API と同じ**ペーパー/サンドボックス**環境があるか？
- [ ] API キーの権限を制限できるか（出金不可、IP 許可リスト、サブアカウント）？
- [ ] 実際のコスト：手数料、スプレッド、為替、貸株料、資金調達率、データ料金
- [ ] 自分の地域で規制されているか？顧客資産はどう保護されているか？

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E7%A7%81%E3%81%AF%20%5B%E5%9B%BD%5D%20%E3%81%AB%E4%BD%8F%E3%82%93%E3%81%A7%E3%81%84%E3%81%A6%E3%80%81%5B%E9%87%91%E9%A1%8D%5D%20%E3%81%AE%E5%8F%A3%E5%BA%A7%E3%81%A7%20%5B%E5%B8%82%E5%A0%B4%5D%20%E3%82%92%E3%82%B7%E3%82%B9%E3%83%86%E3%83%9E%E3%83%86%E3%82%A3%E3%83%83%E3%82%AF%E3%81%AB%E5%8F%96%E5%BC%95%E3%81%97%E3%81%9F%E3%81%84%E3%81%A7%E3%81%99%E3%80%82API%20%E3%81%AE%E5%93%81%E8%B3%AA%E3%80%81%E3%83%9A%E3%83%BC%E3%83%91%E3%83%BC%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%80%81%E3%82%B3%E3%82%B9%E3%83%88%E3%80%81%E8%A6%8F%E5%88%B6%E3%80%81GPT-6.3%20Astra%2FMCP%20%E9%80%A3%E6%90%BA%E3%81%AE%E8%A6%B3%E7%82%B9%E3%81%A7%E9%81%A9%E3%81%97%E3%81%9F%E3%83%96%E3%83%AD%E3%83%BC%E3%82%AB%E3%83%BC%E3%82%92%E6%AF%94%E8%BC%83%E3%81%97%E3%80%81%E3%83%9A%E3%83%BC%E3%83%91%E3%83%BC%E3%81%8B%E3%82%89%E5%A7%8B%E3%82%81%E3%82%8B%E3%83%97%E3%83%A9%E3%83%B3%E3%82%92%E6%8F%90%E6%A1%88%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%9C%80%E6%96%B0%E3%81%AE%E6%89%8B%E6%95%B0%E6%96%99%E3%81%A8%E5%88%A9%E7%94%A8%E5%8F%AF%E5%90%A6%E3%81%AF%E5%85%AC%E5%BC%8F%E3%82%B5%E3%82%A4%E3%83%88%E3%81%A7%E7%A2%BA%E8%AA%8D%E3%81%99%E3%82%8B%E3%82%88%E3%81%86%E5%BF%B5%E3%82%92%E6%8A%BC%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

24 のプラットフォームすべてと、その MCP サーバー・スキル：**[quants.md/brokers](https://quants.md/brokers/)**

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../tools/brokers-and-apis.md) · [简体中文](../../zh-CN/tools/brokers-and-apis.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
