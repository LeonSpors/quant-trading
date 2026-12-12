<sub>🌐 [English](../../risk/README.md) · [简体中文](../../zh-CN/risk/README.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../risk/README.md)が優先されます。

# 🛡️ リスクとポジションサイズ

> 「第一のルールは生き残ること」。リターンが複利で増えるのは、ゲームに残っている間だけです。

| ページ | 学べること |
|---|---|
| [📐 ポジションサイズ](position-sizing.md) | 定率法、ボラティリティ基準、ATR、ポートフォリオ全体の上限 |
| [🎯 ケリー基準](kelly.md) | 成長を最大化する賭けのサイズと、半分以下にすべき理由 |
| [📉 ドローダウンと暴落](drawdowns-and-crashes.md) | 損失の数学、暴落の歴史、プロのファンドの守り方 |

## 破産を防ぐ 5 つのルール

1. **取引の前に最大損失を決める**：1 回、1 日、合計で。
2. **確信ではなくリスクでサイズを決める。**変動の大きい資産ほど小さく。
3. **理解していないレバレッジは使わない。**破産のほとんどはレバレッジ＋ファットテールです。
4. **暴落時には相関が上がると想定する。**分散したはずのポートフォリオが 1 つの大きな賭けになることがあります。
5. **キルスイッチを持つ。**戦略を止める条件を書いておく。

📘 hft.md で数学を学ぶ：[ケリーのレッスン](https://hft.md/learn/kelly/) · [ポジションサイズ](https://hft.md/formulas/risk/position-sizing/) · [破産確率](https://hft.md/formulas/risk/risk-of-ruin/) · [VaR](https://hft.md/formulas/risk/value-at-risk/) · [期待ショートフォール](https://hft.md/formulas/risk/expected-shortfall/) · [一流ファンドはどう暴落を乗り切るか](https://hft.md/crash/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=2%20%E4%B8%87%205%2C000%20%E3%83%89%E3%83%AB%E3%81%AE%E5%8F%A3%E5%BA%A7%E3%81%A7%E3%82%B7%E3%82%B9%E3%83%86%E3%83%9E%E3%83%86%E3%82%A3%E3%83%83%E3%82%AF%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%82%92%E3%81%99%E3%82%8B%E3%81%9F%E3%82%81%E3%81%AE%E3%80%811%20%E3%83%9A%E3%83%BC%E3%82%B8%E3%81%AE%E5%80%8B%E4%BA%BA%E3%83%AA%E3%82%B9%E3%82%AF%E6%96%B9%E9%87%9D%E3%82%92%E6%9B%B8%E3%81%84%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%EF%BC%9A1%20%E5%9B%9E%E3%83%BB1%20%E6%97%A5%E3%83%BB1%20%E9%80%B1%E9%96%93%E3%81%AE%E6%9C%80%E5%A4%A7%E3%83%AA%E3%82%B9%E3%82%AF%E3%80%81%E3%83%9D%E3%83%BC%E3%83%88%E3%83%95%E3%82%A9%E3%83%AA%E3%82%AA%E3%81%AE%E6%9C%80%E5%A4%A7%E3%83%AC%E3%83%90%E3%83%AC%E3%83%83%E3%82%B8%E3%80%81%E6%9C%80%E5%A4%A7%E3%83%9D%E3%82%B8%E3%82%B7%E3%83%A7%E3%83%B3%E3%80%81%E7%9B%B8%E9%96%A2%E3%81%99%E3%82%8B%E3%82%A8%E3%82%AF%E3%82%B9%E3%83%9D%E3%83%BC%E3%82%B8%E3%83%A3%E3%83%BC%E3%81%AE%E4%B8%8A%E9%99%90%E3%80%81%E3%82%AD%E3%83%AB%E3%82%B9%E3%82%A4%E3%83%83%E3%83%81%E3%81%AE%E3%83%AB%E3%83%BC%E3%83%AB%E3%80%81%E8%A6%8B%E7%9B%B4%E3%81%97%E3%81%AE%E3%82%B9%E3%82%B1%E3%82%B8%E3%83%A5%E3%83%BC%E3%83%AB%E3%80%82%E5%90%84%E6%95%B0%E5%80%A4%E3%81%AE%E7%90%86%E7%94%B1%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E4%BF%9D%E5%AE%88%E7%9A%84%E3%81%AB%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../risk/README.md) · [简体中文](../../zh-CN/risk/README.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
