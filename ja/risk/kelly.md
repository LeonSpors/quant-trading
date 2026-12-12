<sub>🌐 [English](../../risk/kelly.md) · [简体中文](../../zh-CN/risk/kelly.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../risk/kelly.md)が優先されます。

<sub>[リスク](README.md)</sub>

# 🎯 ケリー基準

エッジがあるとき、資金のどれだけを賭けるべきでしょうか？ 少なすぎれば成長は遅く、多すぎればエッジがあっても破産します。ケリーは長期的な成長を最大にするサイズです。

## 数式

確率 p で賭け金の b 倍を得て、確率 q = 1 − p で賭け金を失う賭けでは：

> **f\* = p − q / b**

平均超過リターン μ、ボラティリティ σ の連続的なリターンでは：

> **f\* ≈ μ / σ²**（シャープを使った成長最適ポートフォリオ版：レバレッジ ≈ シャープ / σ）

## 例

勝率 55%、オッズ 1:1（b = 1）→ f\* = 0.55 − 0.45 / 1 = **毎回資金の 10%**。

超過リターン 8%、ボラティリティ 16% の戦略 → f\* ≈ 0.08 / 0.16² = **3.1 倍のレバレッジ**。この数字こそ、フル・ケリーが危険な理由です。

## 実務家がハーフ・ケリー（以下）を使う理由

- **エッジの推定は間違っている。**エッジを過大評価するとケリーは賭けすぎ、致命的になりえます。賭け不足なら、失うのは成長の一部だけです。
- **ドローダウンが巨大。**フル・ケリーでは、どこかで資金が半分になる確率がおよそ 50% あります。
- **ハーフ・ケリー**は成長率の約 75% を保ちながら、ドローダウンをずっと小さくします。

| ケリーの割合 | 成長率（フル比） | ボラティリティ（フル比） |
|---|---|---|
| 0.25 | 約 44% | 25% |
| 0.5 | 約 75% | 50% |
| 1.0 | 100% | 100% |
| 2.0 | **0%**（成長が消える） | 200% |

ケリーの **2 倍**を賭けると長期的な成長はゼロになり、それを超えるとエッジがプラスでも確実に破産します。

📘 インタラクティブ：[レッスン 20 · ケリー基準（3D）](https://hft.md/learn/kelly/) · [ケリーの数式](https://hft.md/formulas/risk/kelly-criterion/) · [破産確率](https://hft.md/formulas/risk/risk-of-ruin/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=Python%20%E3%81%A7%E3%82%B1%E3%83%AA%E3%83%BC%E5%9F%BA%E6%BA%96%E3%82%92%E3%82%B7%E3%83%9F%E3%83%A5%E3%83%AC%E3%83%BC%E3%82%B7%E3%83%A7%E3%83%B3%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%EF%BC%9A%E5%8B%9D%E7%8E%87%2055%25%E3%80%81%E3%82%AA%E3%83%83%E3%82%BA%201%3A1%20%E3%81%AE%E8%B3%AD%E3%81%91%E3%82%92%201%2C000%20%E5%9B%9E%E3%80%812%2C000%20%E6%9C%AC%E3%81%AE%E3%83%91%E3%82%B9%E3%81%A7%E3%80%81%E3%82%B1%E3%83%AA%E3%83%BC%E3%81%AE%200.25%20%E5%80%8D%E3%80%810.5%20%E5%80%8D%E3%80%811%20%E5%80%8D%E3%80%812%20%E5%80%8D%E3%81%AE%E8%B3%AD%E3%81%91%E7%8E%87%E3%82%92%E6%AF%94%E8%BC%83%E3%80%82%E8%B3%87%E7%94%A3%E3%81%AE%E4%B8%AD%E5%A4%AE%E5%80%A4%E3%81%A8%205%20%E3%83%91%E3%83%BC%E3%82%BB%E3%83%B3%E3%82%BF%E3%82%A4%E3%83%AB%E3%82%92%E3%83%97%E3%83%AD%E3%83%83%E3%83%88%E3%81%97%E3%80%81%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%A7%2050%25%20%E3%81%AE%E3%83%89%E3%83%AD%E3%83%BC%E3%83%80%E3%82%A6%E3%83%B3%E3%81%8C%E8%B5%B7%E3%81%8D%E3%82%8B%E7%A2%BA%E7%8E%87%E3%82%92%E5%A0%B1%E5%91%8A%E3%81%97%E3%80%81%E7%B5%90%E6%9E%9C%E3%82%92%E5%B9%B3%E6%98%93%E3%81%AB%E8%AA%AC%E6%98%8E%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

## どこで出てくるか

- [予測市場](../onchain/prediction-markets.md)でのサイズ決め（自分の確率のエッジにフラクショナル・ケリー）
- [リスクパリティ](../strategies/multi-asset/risk-parity.md)でのレバレッジの判断
- 面接の定番問題：[hft.md 問題集](https://hft.md/questions/)を参照

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../risk/kelly.md) · [简体中文](../../zh-CN/risk/kelly.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
