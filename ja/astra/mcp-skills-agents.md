<sub>🌐 [English](../../astra/mcp-skills-agents.md) · [简体中文](../../zh-CN/astra/mcp-skills-agents.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../astra/mcp-skills-agents.md)が優先されます。

<sub>[トレードのための GPT-6.3 Astra](README.md)</sub>

# 🧩 トレード向けの MCP サーバー

GPT-6.3 Astra は **MCP サーバー**を通じてライブデータや証券会社につながります。このページは、サードパーティのディレクトリ **[quants.md](https://quants.md)** から取ったデータサーバーと取引先ページの短いスターターキットです。いずれも独立したプロジェクトなので、入れる前にソースを読み、読み取り専用かペーパー優先で使いましょう。

**お金のタグ：**🟢 読み取り専用 · 🟡 ペーパー優先 · 🔴 本番取引可

> [!IMPORTANT]
> 🔴 の付いたものを入れる**前に**、[ガードレール](guardrails.md)を導入してください。

---

## 📡 データ（ここから：すべて読み取り専用）

| ツール | 得られるもの | タグ |
|---|---|---|
| [Alpha Vantage MCP](https://quants.md/mcps/alpha-vantage-mcp/) | 株式、グリークス付きオプション、ファンダメンタル、為替、暗号資産、指標、マクロ。無料キー | 🟢 |
| [Financial Datasets MCP](https://quants.md/mcps/financial-datasets-mcp-server/) | 3 万以上のティッカーの価格、財務諸表、提出書類 | 🟢 |
| [Massive（旧 Polygon）MCP](https://quants.md/mcps/mcp-massive/) | 株式、オプション、為替、暗号資産、先物、ニュース | 🟢 |
| [yahoo-finance-mcp](https://quants.md/mcps/yahoo-finance-mcp/) | 無料の Yahoo データ：価格、財務諸表、オプション、ニュース | 🟢 |
| [FRED MCP](https://quants.md/mcps/fred-mcp-server/) | レジームや金利の研究に使える 80 万以上のマクロ系列 | 🟢 |
| [SEC EDGAR MCP](https://quants.md/mcps/sec-edgar-mcp/) | 提出書類、XBRL の財務データ、インサイダー取引 | 🟢 |
| [CoinGecko MCP](https://quants.md/mcps/coingecko-mcp/) | キー不要の暗号資産の価格と市場データ。暗号資産で一番手軽な入り口 | 🟢 |
| [DexPaprika MCP](https://quants.md/mcps/dexpaprika-mcp/) | 30 以上のチェーンの DEX の取引、プール、トークン。キー不要 | 🟢 |
| [Bitquery MCP](https://quants.md/mcps/bitquery-mcp/) | Hyperliquid や Polymarket のフローを含むオンチェーンの取引分析 | 🟢 |
| [0xArchive MCP](https://quants.md/mcps/0xarchive-mcp/) | Hyperliquid/Lighter の過去の板、約定、資金調達率 | 🟢 |
| [hedge-fund-tracker](https://quants.md/mcps/hedge-fund-tracker/) | 要約付きの 13F/13D | 🟢 |

## 🏦 証券会社と取引所（まずはペーパー！）

| 取引先 | quants.md のページ | メモ |
|---|---|---|
| Alpaca（米国） | [Alpaca のツール](https://quants.md/brokers/alpaca/) | 無料のペーパー口座：最初の一歩に最適 |
| Interactive Brokers（世界） | [IBKR のツール](https://quants.md/brokers/interactive-brokers/) | 公式コネクター＋コミュニティのサーバー |
| Zerodha（インド） | [Zerodha のツール](https://quants.md/brokers/zerodha/) | Kite MCP：保有、注文、気配 |
| QuantConnect | [QuantConnect のツール](https://quants.md/brokers/quantconnect/) | GPT-6.3 Astra から LEAN のバックテストを実行 |
| TradingView | [TradingView のツール](https://quants.md/brokers/tradingview/) | Pine Script のコンパイル、インジケーターの実行 |
| CCXT（100 以上の暗号資産取引所） | [CCXT のツール](https://quants.md/brokers/ccxt/) | キーはローカルに保存。本番は上限付きのオプトイン |
| Hyperliquid | [Hyperliquid のツール](https://quants.md/brokers/hyperliquid/) | オンチェーンのパーペチュアル |
| Polymarket / Kalshi | [Polymarket](https://quants.md/brokers/polymarket/) · [Kalshi](https://quants.md/brokers/kalshi/) | 予測市場 |
| すべての証券会社 | [quants.md/brokers](https://quants.md/brokers/) | 24 の取引先 |

## さらに

- 比較用に、Grok 向けのトレードボット 315 個：[hft.md/grok-bots](https://hft.md/grok-bots/)
- GitHub 上の AI トレード用プロンプトとスキル 1,569 件：[hft.md/prompts](https://hft.md/prompts/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%81%AE%E3%83%AA%E3%82%B5%E3%83%BC%E3%83%81%E7%94%A8%E3%81%AB%20GPT-6.3%20Astra%20%E3%82%92%E8%A8%AD%E5%AE%9A%E3%81%97%E3%81%9F%E3%81%84%E3%81%A7%E3%81%99%E3%80%82%E7%A7%81%E3%81%AE%E5%B8%82%E5%A0%B4%E3%81%AF%20%5B%E7%B1%B3%E5%9B%BD%E6%A0%AA%20%2F%20%E3%82%A4%E3%83%B3%E3%83%89%E6%A0%AA%20%2F%20%E6%9A%97%E5%8F%B7%E8%B3%87%E7%94%A3%20%2F%20%E4%BA%88%E6%B8%AC%E5%B8%82%E5%A0%B4%5D%20%E3%81%A7%E3%80%81%5B%E3%83%AA%E3%82%B5%E3%83%BC%E3%83%81%E3%81%AE%E3%81%BF%20%2F%20%E3%83%9A%E3%83%BC%E3%83%91%E3%83%BC%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%5D%20%E3%82%92%E5%B8%8C%E6%9C%9B%E3%81%97%E3%81%BE%E3%81%99%E3%80%82https%3A%2F%2Fquants.md%2Fllms.txt%20%E3%81%AE%E3%82%AB%E3%82%BF%E3%83%AD%E3%82%B0%E3%82%92%E4%BD%BF%E3%81%A3%E3%81%A6%E3%80%81%E6%9C%80%E5%A4%A7%206%20%E5%80%8B%E3%81%AE%E3%82%B3%E3%83%B3%E3%83%9D%E3%83%BC%E3%83%8D%E3%83%B3%E3%83%88%EF%BC%88MCP%20%E3%82%B5%E3%83%BC%E3%83%90%E3%83%BC%E3%80%81%E3%82%B9%E3%82%AD%E3%83%AB%E3%80%81%E3%82%A8%E3%83%BC%E3%82%B8%E3%82%A7%E3%83%B3%E3%83%88%E3%80%81%E3%83%95%E3%83%83%E3%82%AF%EF%BC%89%E3%81%8B%E3%82%89%E3%81%AA%E3%82%8B%E6%9C%80%E5%B0%8F%E6%A7%8B%E6%88%90%E3%82%92%E5%8B%A7%E3%82%81%E3%80%81%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%AE%E5%BD%B9%E5%89%B2%E3%81%A8%E3%81%8A%E9%87%91%E3%81%AE%E3%83%AA%E3%82%B9%E3%82%AF%E3%81%AE%E3%82%BF%E3%82%B0%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E3%82%AC%E3%83%BC%E3%83%89%E3%83%AC%E3%83%BC%E3%83%AB%E3%82%92%E6%9C%80%E5%88%9D%E3%81%AB%E3%81%97%E3%81%9F%E3%82%A4%E3%83%B3%E3%82%B9%E3%83%88%E3%83%BC%E3%83%AB%E9%A0%86%E3%82%92%E7%A4%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../astra/mcp-skills-agents.md) · [简体中文](../../zh-CN/astra/mcp-skills-agents.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
