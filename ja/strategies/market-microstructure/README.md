<sub>🌐 [English](../../../strategies/market-microstructure/README.md) · [简体中文](../../../zh-CN/strategies/market-microstructure/README.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../../strategies/market-microstructure/README.md)が優先されます。

<sub>[戦略](../README.md)</sub>

# ⚡ マーケットマイクロストラクチャーと HFT

マーケットメイク、オーダーフロー、執行、予測市場。

| 戦略 | ひとことで | 難易度 | コード |
|---|---|---|---|
| [マーケットメイク（アベラネダ–ストイコフ）](market-making.md) | 両側に気配を出し、スプレッドを稼ぎ、在庫を管理する。 | 🔴 上級 | — |
| [オーダーフロー / 板の不均衡](order-book-imbalance.md) | 最良気配の買い圧力が強いと、上昇の前触れになりやすい。 | 🔴 上級 | — |
| [最適執行（VWAP / インプリメンテーション・ショートフォール）](optimal-execution.md) | 自分に不利な方向へ価格を動かさずに大きなポジションを買う方法。 | 🟡 中級 | — |
| [予測市場のミスプライシング](prediction-market-mispricing.md) | 価格は確率。自分の確率の方が正確なときに取引する。 | 🟡 中級 | — |

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%82%92%E5%AD%A6%E3%82%93%E3%81%A7%E3%81%84%E3%81%BE%E3%81%99%E3%80%82%E3%83%9E%E3%83%BC%E3%82%B1%E3%83%83%E3%83%88%E3%83%9E%E3%82%A4%E3%82%AF%E3%83%AD%E3%82%B9%E3%83%88%E3%83%A9%E3%82%AF%E3%83%81%E3%83%A3%E3%83%BC%E3%81%A8%20HFT%E3%81%AE%E6%88%A6%E7%95%A5%E3%81%AE%E4%B8%80%E8%A6%A7%E3%81%A7%E3%81%99%EF%BC%9A%E3%83%9E%E3%83%BC%E3%82%B1%E3%83%83%E3%83%88%E3%83%A1%E3%82%A4%E3%82%AF%EF%BC%88%E3%82%A2%E3%83%99%E3%83%A9%E3%83%8D%E3%83%80%E2%80%93%E3%82%B9%E3%83%88%E3%82%A4%E3%82%B3%E3%83%95%EF%BC%89%E3%80%81%E3%82%AA%E3%83%BC%E3%83%80%E3%83%BC%E3%83%95%E3%83%AD%E3%83%BC%20%2F%20%E6%9D%BF%E3%81%AE%E4%B8%8D%E5%9D%87%E8%A1%A1%E3%80%81%E6%9C%80%E9%81%A9%E5%9F%B7%E8%A1%8C%EF%BC%88VWAP%20%2F%20%E3%82%A4%E3%83%B3%E3%83%97%E3%83%AA%E3%83%A1%E3%83%B3%E3%83%86%E3%83%BC%E3%82%B7%E3%83%A7%E3%83%B3%E3%83%BB%E3%82%B7%E3%83%A7%E3%83%BC%E3%83%88%E3%83%95%E3%82%A9%E3%83%BC%E3%83%AB%EF%BC%89%E3%80%81%E4%BA%88%E6%B8%AC%E5%B8%82%E5%A0%B4%E3%81%AE%E3%83%9F%E3%82%B9%E3%83%97%E3%83%A9%E3%82%A4%E3%82%B7%E3%83%B3%E3%82%B0%E3%80%82%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%8C%E3%81%A9%E3%81%AE%E3%83%95%E3%82%A1%E3%83%9F%E3%83%AA%E3%83%BC%EF%BC%88%E3%83%A2%E3%83%A1%E3%83%B3%E3%82%BF%E3%83%A0%E3%80%81%E3%83%90%E3%83%AA%E3%83%A5%E3%83%BC%E3%80%81%E3%82%AD%E3%83%A3%E3%83%AA%E3%83%BC%E3%80%81%E3%83%AA%E3%82%B9%E3%82%AF%E3%83%97%E3%83%AC%E3%83%9F%E3%82%A2%E3%83%A0%E3%80%81%E8%A3%81%E5%AE%9A%E3%80%81%E5%AD%A3%E7%AF%80%E6%80%A7%EF%BC%89%E3%81%AB%E5%B1%9E%E3%81%99%E3%82%8B%E3%81%8B%E3%82%92%E3%82%84%E3%81%95%E3%81%97%E3%81%8F%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E5%88%9D%E5%BF%83%E8%80%85%E3%81%8C%E6%9C%80%E5%88%9D%E3%81%AB%E5%AD%A6%E3%81%B6%E3%81%B9%E3%81%8D%202%20%E3%81%A4%E3%81%A8%E3%81%9D%E3%81%AE%E7%90%86%E7%94%B1%E3%80%81%E3%81%9D%E3%81%97%E3%81%A6%202%20%E9%80%B1%E9%96%93%E3%81%AE%E5%AD%A6%E7%BF%92%E3%83%97%E3%83%A9%E3%83%B3%E3%82%92%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../../learning-map/README.md)** · **[🏠 ホーム](../../../README.ja.md)** · **[📈 戦略](../README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../../strategies/market-microstructure/README.md) · [简体中文](../../../zh-CN/strategies/market-microstructure/README.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
