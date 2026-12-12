<sub>🌐 [English](../../../strategies/multi-asset/README.md) · [简体中文](../../../zh-CN/strategies/multi-asset/README.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../../strategies/multi-asset/README.md)が優先されます。

<sub>[戦略](../README.md)</sub>

# 🌍 マルチアセット

資産クラスをまたいだ配分、トレンド、リスクバランス。

| 戦略 | ひとことで | 難易度 | コード |
|---|---|---|---|
| [時系列モメンタム（トレンドフォロー）](time-series-momentum.md) | 市場ごとに単独で：上がっていれば買い、下がっていれば売る。 | 🟢 初級 | ✅ |
| [トレンドフィルター付き資産配分（10 か月移動平均）](trend-filter-asset-allocation.md) | 10 か月平均を上回っている間だけ、その資産クラスを持つ。 | 🟢 初級 | ✅ |
| [デュアル・モメンタム](dual-momentum.md) | 米国株と世界株の強い方を選ぶ。ただし現金に勝つ場合だけ。 | 🟢 初級 | ✅ |
| [どこにでもあるバリューとモメンタム](value-and-momentum-everywhere.md) | すべての資産クラスで割安さとトレンドを組み合わせる。互いにヘッジし合う。 | 🟡 中級 | — |
| [リスクパリティ](risk-parity.md) | 金額ではなくリスクを資産クラス間でバランスさせる。 | 🟢 初級 | ✅ |
| [ボラティリティ管理型ポートフォリオ](volatility-targeting.md) | 相場が荒れているときはリスクを減らし、落ち着いているときは増やす。 | 🟢 初級 | ✅ |
| [ハロウィーン効果（「5 月に売れ」）](halloween-sell-in-may.md) | 株のリターンの大半は 11 月〜4 月に生まれてきた。 | 🟢 初級 | — |

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%82%92%E5%AD%A6%E3%82%93%E3%81%A7%E3%81%84%E3%81%BE%E3%81%99%E3%80%82%E3%83%9E%E3%83%AB%E3%83%81%E3%82%A2%E3%82%BB%E3%83%83%E3%83%88%E3%81%AE%E6%88%A6%E7%95%A5%E3%81%AE%E4%B8%80%E8%A6%A7%E3%81%A7%E3%81%99%EF%BC%9A%E6%99%82%E7%B3%BB%E5%88%97%E3%83%A2%E3%83%A1%E3%83%B3%E3%82%BF%E3%83%A0%EF%BC%88%E3%83%88%E3%83%AC%E3%83%B3%E3%83%89%E3%83%95%E3%82%A9%E3%83%AD%E3%83%BC%EF%BC%89%E3%80%81%E3%83%88%E3%83%AC%E3%83%B3%E3%83%89%E3%83%95%E3%82%A3%E3%83%AB%E3%82%BF%E3%83%BC%E4%BB%98%E3%81%8D%E8%B3%87%E7%94%A3%E9%85%8D%E5%88%86%EF%BC%8810%20%E3%81%8B%E6%9C%88%E7%A7%BB%E5%8B%95%E5%B9%B3%E5%9D%87%EF%BC%89%E3%80%81%E3%83%87%E3%83%A5%E3%82%A2%E3%83%AB%E3%83%BB%E3%83%A2%E3%83%A1%E3%83%B3%E3%82%BF%E3%83%A0%E3%80%81%E3%81%A9%E3%81%93%E3%81%AB%E3%81%A7%E3%82%82%E3%81%82%E3%82%8B%E3%83%90%E3%83%AA%E3%83%A5%E3%83%BC%E3%81%A8%E3%83%A2%E3%83%A1%E3%83%B3%E3%82%BF%E3%83%A0%E3%80%81%E3%83%AA%E3%82%B9%E3%82%AF%E3%83%91%E3%83%AA%E3%83%86%E3%82%A3%E3%80%81%E3%83%9C%E3%83%A9%E3%83%86%E3%82%A3%E3%83%AA%E3%83%86%E3%82%A3%E7%AE%A1%E7%90%86%E5%9E%8B%E3%83%9D%E3%83%BC%E3%83%88%E3%83%95%E3%82%A9%E3%83%AA%E3%82%AA%E3%80%81%E3%83%8F%E3%83%AD%E3%82%A6%E3%82%A3%E3%83%BC%E3%83%B3%E5%8A%B9%E6%9E%9C%EF%BC%88%E3%80%8C5%20%E6%9C%88%E3%81%AB%E5%A3%B2%E3%82%8C%E3%80%8D%EF%BC%89%E3%80%82%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%8C%E3%81%A9%E3%81%AE%E3%83%95%E3%82%A1%E3%83%9F%E3%83%AA%E3%83%BC%EF%BC%88%E3%83%A2%E3%83%A1%E3%83%B3%E3%82%BF%E3%83%A0%E3%80%81%E3%83%90%E3%83%AA%E3%83%A5%E3%83%BC%E3%80%81%E3%82%AD%E3%83%A3%E3%83%AA%E3%83%BC%E3%80%81%E3%83%AA%E3%82%B9%E3%82%AF%E3%83%97%E3%83%AC%E3%83%9F%E3%82%A2%E3%83%A0%E3%80%81%E8%A3%81%E5%AE%9A%E3%80%81%E5%AD%A3%E7%AF%80%E6%80%A7%EF%BC%89%E3%81%AB%E5%B1%9E%E3%81%99%E3%82%8B%E3%81%8B%E3%82%92%E3%82%84%E3%81%95%E3%81%97%E3%81%8F%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E5%88%9D%E5%BF%83%E8%80%85%E3%81%8C%E6%9C%80%E5%88%9D%E3%81%AB%E5%AD%A6%E3%81%B6%E3%81%B9%E3%81%8D%202%20%E3%81%A4%E3%81%A8%E3%81%9D%E3%81%AE%E7%90%86%E7%94%B1%E3%80%81%E3%81%9D%E3%81%97%E3%81%A6%202%20%E9%80%B1%E9%96%93%E3%81%AE%E5%AD%A6%E7%BF%92%E3%83%97%E3%83%A9%E3%83%B3%E3%82%92%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../../learning-map/README.md)** · **[🏠 ホーム](../../../README.ja.md)** · **[📈 戦略](../README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../../strategies/multi-asset/README.md) · [简体中文](../../../zh-CN/strategies/multi-asset/README.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
