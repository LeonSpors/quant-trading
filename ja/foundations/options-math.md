<sub>🌐 [English](../../foundations/options-math.md) · [简体中文](../../zh-CN/foundations/options-math.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../foundations/options-math.md)が優先されます。

<sub>[基礎](README.md)</sub>

# 🎢 トレーダーのためのオプションの数学

オプションを使うと、方向だけでなくボラティリティを取引できます。必要なのは少数のアイデアで、確率解析をすべて学ぶ必要はありません。

---

## ペイオフ

- **コール：**権利行使価格 K で買う権利 → ペイオフ max(S − K, 0)
- **プット：**K で売る権利 → ペイオフ max(K − S, 0)
- 買い手の損失は限定的（プレミアム）。売り手の利益は限定的で、損失は大きくなりえます。

📘 [ペイオフ図（3D）](https://hft.md/formulas/options/payoff/)

## プット・コール・パリティ

C − P = S − K·e^(−rT)（ヨーロピアン、配当なし）。これが崩れたら裁定機会があります。また、コールはプットに株を足して債券を引いたものに等しいということでもあります。

📘 [プット・コール・パリティ](https://hft.md/formulas/options/put-call-parity/) · [フォワード価格](https://hft.md/formulas/options/forward-price/)

## ブラック–ショールズを 1 段落で

株価がボラティリティ一定の幾何ブラウン運動に従うと仮定します。すると株を連続的に売買することでオプションを完全にヘッジできるため、オプション価格は期待リターンに依存せず、S、K、T、r、σ だけで決まります。直接観測できない入力は **σ** だけです。

📘 [幾何ブラウン運動](https://hft.md/formulas/options/geometric-brownian-motion/) · [ブラック–ショールズ（コール）](https://hft.md/formulas/options/black-scholes-call/) · [プット](https://hft.md/formulas/options/black-scholes-put/) · [二項ツリー](https://hft.md/formulas/options/binomial-tree/)

## インプライド・ボラティリティ

市場価格をブラック–ショールズに入れて σ を逆算したものが、インプライド・ボラティリティ（IV）です。将来のボラティリティに対する市場の予想にリスクプレミアムが加わったものです。IV と実現ボラティリティの比較が、[ボラティリティ・リスクプレミアム](../strategies/options-volatility/volatility-risk-premium.md)の土台です。

📘 [インプライド・ボラティリティ](https://hft.md/formulas/options/implied-volatility/)

## グリークス

| グリーク | 何に対する感応度 | トレーダーにとっての意味 |
|---|---|---|
| [デルタ](https://hft.md/formulas/options/delta/) | 原資産価格 | 同等の株数、ヘッジ比率 |
| [ガンマ](https://hft.md/formulas/options/gamma/) | デルタの変化 | ヘッジがどれだけ早く古くなるか。ロングガンマは大きな値動きを好む |
| [ベガ](https://hft.md/formulas/options/vega/) | インプライド・ボラティリティ | ボラティリティへの賭け |
| [セータ](https://hft.md/formulas/options/theta/) | 時間の経過 | オプションの買い手が売り手に毎日払う「家賃」 |
| [ロー](https://hft.md/formulas/options/rho/) | 金利 | 短期オプションでは通常は小さい |

**ガンマとセータ**が中心的なトレードオフです。オプションの買い = ロングガンマでセータを払う。オプションの売り = セータを受け取りショートガンマ。[ガンマ・スキャルピング](https://hft.md/formulas/options/gamma-scalping/)は、デルタヘッジが実現ボラティリティを損益に変える仕組みを示します。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=1%20%E3%81%A4%E3%81%AE%E4%BE%8B%E3%82%92%E9%80%9A%E3%81%97%E3%81%A6%E3%82%AA%E3%83%97%E3%82%B7%E3%83%A7%E3%83%B3%E3%81%AE%E3%82%B0%E3%83%AA%E3%83%BC%E3%82%AF%E3%82%B9%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%EF%BC%9A100%20%E3%83%89%E3%83%AB%E3%81%AE%E6%A0%AA%E3%81%AE%2030%20%E6%97%A5%E7%89%A9%E3%82%A2%E3%83%83%E3%83%88%E3%83%BB%E3%82%B6%E3%83%BB%E3%83%9E%E3%83%8D%E3%83%BC%E3%81%AE%E3%82%B3%E3%83%BC%E3%83%AB%E3%80%81%E3%82%A4%E3%83%B3%E3%83%97%E3%83%A9%E3%82%A4%E3%83%89%E3%83%BB%E3%83%9C%E3%83%A9%E3%83%86%E3%82%A3%E3%83%AA%E3%83%86%E3%82%A3%2020%25%E3%80%82%E3%83%87%E3%83%AB%E3%82%BF%E3%80%81%E3%82%AC%E3%83%B3%E3%83%9E%E3%80%81%E3%83%99%E3%82%AC%E3%80%81%E3%82%BB%E3%83%BC%E3%82%BF%E3%81%AE%E3%81%8A%E3%81%8A%E3%82%88%E3%81%9D%E3%81%AE%E5%80%A4%E3%80%81%E6%98%8E%E6%97%A5%E6%A0%AA%E4%BE%A1%E3%81%8C%205%25%20%E5%8B%95%E3%81%84%E3%81%9F%E5%A0%B4%E5%90%88%E3%81%A8%201%20%E9%80%B1%E9%96%93%E6%A8%AA%E3%81%B0%E3%81%84%E3%81%AE%E5%A0%B4%E5%90%88%E3%81%AE%E6%90%8D%E7%9B%8A%E3%80%81%E3%81%9D%E3%81%97%E3%81%A6%E3%82%AA%E3%83%97%E3%82%B7%E3%83%A7%E3%83%B3%E3%81%AE%E5%A3%B2%E3%82%8A%E6%89%8B%E3%81%8C%E3%80%8C%E3%82%B7%E3%83%A7%E3%83%BC%E3%83%88%E3%82%AC%E3%83%B3%E3%83%9E%E3%80%8D%E3%81%A7%E3%81%82%E3%82%8B%E7%90%86%E7%94%B1%E3%82%92%E7%A4%BA%E3%81%97%E3%80%81%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%E3%82%AF%E3%82%A4%E3%82%BA%E3%82%92%E5%87%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

## オプション向けの GPT-6.3 Astra ツール

- [Alpha Vantage MCP](https://quants.md/mcps/alpha-vantage-mcp/)：無料キーでグリークス付きのオプションデータ

---

[🧮 基礎](README.md)に戻る · [📈 戦略](../strategies/README.md)へ進む

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/options-math.md) · [简体中文](../../zh-CN/foundations/options-math.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
