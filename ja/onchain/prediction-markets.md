<sub>🌐 [English](../../onchain/prediction-markets.md) · [简体中文](../../zh-CN/onchain/prediction-markets.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../onchain/prediction-markets.md)が優先されます。

<sub>[オンチェーン・クオンツ](README.md)</sub>

# 🎲 予測市場

「事象が起きたら 1 ドル払う」契約は 0〜1 ドルの間で取引されます。その価格は群衆の暗黙の確率です。Polymarket（暗号資産ベース）と Kalshi（米国の規制下）が最大の取引所です。

## 大事な問いはただ 1 つ

> 自分の確率の見積もりは、手数料＋スプレッドを上回る差で、市場より**よく較正されている**か？

確率 p と考える事象の 1 ドル契約を価格 q で買うとき、1 枚あたりの期待値：**EV = p − q**（手数料前）。

## 規律あるプロセス

1. 価格を見る**前に自分の確率を書く**（アンカリングを避ける）。
2. **基準率**（この種の事象はどれくらいの頻度で起きるか？）から始め、証拠で更新する。これが[ベイズ](../foundations/probability.md#ベイズの定理)です。
3. |p − q| がコストと安全余裕を上回るときだけ取引する。
4. **フラクショナル・ケリー**でサイズを決める：二値の契約で「はい」を買うなら f\* = (p − q) / (1 − q)。その 4 分の 1〜2 分の 1 を使う。[ケリー](../risk/kelly.md)を参照。
5. **較正度を記録する**：70% と予想したすべての事象のうち、約 70% が実際に起きたか？ これがなければ、自分に実力があるのかわかりません。
6. **決済ルール**を読む。何が該当するかを誤解して負けることはよくあります。

## 知られているパターン

- **本命–大穴バイアス：**賭け事型の市場では大穴が割高になりがち。
- 薄い市場はニュースの後の**更新が遅い**。
- 同じ事象の**取引所間の価格差**（決済ルールが完全に同じなら純粋な裁定）。

📘 [レッスン 01 · ベイズ](https://hft.md/learn/bayes/) · [レッスン 02 · 期待値](https://hft.md/learn/expectation/) · [レッスン 20 · ケリー](https://hft.md/learn/kelly/)

## GPT-6.3 Astra のツール

[Polymarket のツール](https://quants.md/brokers/polymarket/) · [Kalshi のツール](https://quants.md/brokers/kalshi/) · kalshi-ai-trading-bot（まずエッジが本物かを測る）· [prediction-market-mcp](https://quants.md/mcps/prediction-market-mcp/)（複数の取引所のオッズ）· [DepthFeed MCP](https://quants.md/mcps/depthfeed-mcp/)（板の厚み）

戦略ページ：[予測市場のミスプライシング](../strategies/market-microstructure/prediction-market-mispricing.md)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E4%BA%88%E6%B8%AC%E5%B8%82%E5%A0%B4%E3%81%AE%E4%BA%88%E6%83%B3%E3%82%B3%E3%83%BC%E3%83%81%E3%81%AB%E3%81%AA%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E4%BA%88%E6%83%B3%E7%94%A8%E3%81%AE%E3%83%AF%E3%83%BC%E3%82%AF%E3%82%B7%E3%83%BC%E3%83%88%E3%82%92%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%EF%BC%9A%E5%9F%BA%E6%BA%96%E7%8E%87%E3%80%81%E8%B3%9B%E6%88%90%E3%81%A8%E5%8F%8D%E5%AF%BE%E3%81%AE%E4%B8%BB%E3%81%AA%E8%A8%BC%E6%8B%A0%E3%80%81%E8%87%AA%E5%88%86%E3%81%AE%E7%A2%BA%E7%8E%87%E3%80%81%E5%B8%82%E5%A0%B4%E4%BE%A1%E6%A0%BC%E3%80%812%25%20%E3%81%AE%E6%89%8B%E6%95%B0%E6%96%99%E6%8E%A7%E9%99%A4%E5%BE%8C%E3%81%AE%E3%82%A8%E3%83%83%E3%82%B8%E3%80%81%E8%B3%87%E9%87%91%201%2C000%20%E3%83%89%E3%83%AB%E3%81%A7%E3%81%AE%E3%82%AF%E3%82%A9%E3%83%BC%E3%82%BF%E3%83%BC%E3%83%BB%E3%82%B1%E3%83%AA%E3%83%BC%E3%81%AE%E3%82%B5%E3%82%A4%E3%82%BA%E3%80%82%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%E3%80%81%E3%81%82%E3%81%AA%E3%81%9F%E3%81%8C%E9%81%B8%E3%82%93%E3%81%A0%E4%BB%AE%E6%83%B3%E3%81%AE%E4%BA%8B%E8%B1%A1%E3%81%A7%E4%B8%80%E7%B7%92%E3%81%AB%E9%80%B2%E3%82%81%E3%80%815%20%E5%95%8F%E3%81%AE%E7%B7%B4%E7%BF%92%E3%81%A7%E7%A7%81%E3%81%AE%E8%BC%83%E6%AD%A3%E5%BA%A6%E3%82%92%E6%8E%A1%E7%82%B9%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!CAUTION]
> 予測市場があなたの住む地域で合法か確認してください。使ってはいけない情報で取引しないこと。

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../onchain/prediction-markets.md) · [简体中文](../../zh-CN/onchain/prediction-markets.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
