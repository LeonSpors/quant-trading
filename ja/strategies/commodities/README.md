<sub>🌐 [English](../../../strategies/commodities/README.md) · [简体中文](../../../zh-CN/strategies/commodities/README.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../../strategies/commodities/README.md)が優先されます。

<sub>[戦略](../README.md)</sub>

# 🛢️ コモディティ

先物カーブ、モメンタム、歪度の戦略。

| 戦略 | ひとことで | 難易度 | コード |
|---|---|---|---|
| [コモディティ・キャリー（期間構造）](commodity-term-structure.md) | バックワーデーションの商品を買い、コンタンゴの商品を売る。 | 🟡 中級 | — |
| [コモディティ・モメンタム](commodity-momentum.md) | 上がってきた商品は、しばらく上がり続けやすい。 | 🟢 初級 | — |
| [コモディティの歪度](commodity-skewness.md) | 宝くじのような商品を売り、負の歪度の商品を買う。 | 🔴 上級 | — |

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%82%92%E5%AD%A6%E3%82%93%E3%81%A7%E3%81%84%E3%81%BE%E3%81%99%E3%80%82%E3%82%B3%E3%83%A2%E3%83%87%E3%82%A3%E3%83%86%E3%82%A3%E3%81%AE%E6%88%A6%E7%95%A5%E3%81%AE%E4%B8%80%E8%A6%A7%E3%81%A7%E3%81%99%EF%BC%9A%E3%82%B3%E3%83%A2%E3%83%87%E3%82%A3%E3%83%86%E3%82%A3%E3%83%BB%E3%82%AD%E3%83%A3%E3%83%AA%E3%83%BC%EF%BC%88%E6%9C%9F%E9%96%93%E6%A7%8B%E9%80%A0%EF%BC%89%E3%80%81%E3%82%B3%E3%83%A2%E3%83%87%E3%82%A3%E3%83%86%E3%82%A3%E3%83%BB%E3%83%A2%E3%83%A1%E3%83%B3%E3%82%BF%E3%83%A0%E3%80%81%E3%82%B3%E3%83%A2%E3%83%87%E3%82%A3%E3%83%86%E3%82%A3%E3%81%AE%E6%AD%AA%E5%BA%A6%E3%80%82%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%8C%E3%81%A9%E3%81%AE%E3%83%95%E3%82%A1%E3%83%9F%E3%83%AA%E3%83%BC%EF%BC%88%E3%83%A2%E3%83%A1%E3%83%B3%E3%82%BF%E3%83%A0%E3%80%81%E3%83%90%E3%83%AA%E3%83%A5%E3%83%BC%E3%80%81%E3%82%AD%E3%83%A3%E3%83%AA%E3%83%BC%E3%80%81%E3%83%AA%E3%82%B9%E3%82%AF%E3%83%97%E3%83%AC%E3%83%9F%E3%82%A2%E3%83%A0%E3%80%81%E8%A3%81%E5%AE%9A%E3%80%81%E5%AD%A3%E7%AF%80%E6%80%A7%EF%BC%89%E3%81%AB%E5%B1%9E%E3%81%99%E3%82%8B%E3%81%8B%E3%82%92%E3%82%84%E3%81%95%E3%81%97%E3%81%8F%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E5%88%9D%E5%BF%83%E8%80%85%E3%81%8C%E6%9C%80%E5%88%9D%E3%81%AB%E5%AD%A6%E3%81%B6%E3%81%B9%E3%81%8D%202%20%E3%81%A4%E3%81%A8%E3%81%9D%E3%81%AE%E7%90%86%E7%94%B1%E3%80%81%E3%81%9D%E3%81%97%E3%81%A6%202%20%E9%80%B1%E9%96%93%E3%81%AE%E5%AD%A6%E7%BF%92%E3%83%97%E3%83%A9%E3%83%B3%E3%82%92%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../../learning-map/README.md)** · **[🏠 ホーム](../../../README.ja.md)** · **[📈 戦略](../README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../../strategies/commodities/README.md) · [简体中文](../../../zh-CN/strategies/commodities/README.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
