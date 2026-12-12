<sub>🌐 [English](../../risk/position-sizing.md) · [简体中文](../../zh-CN/risk/position-sizing.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../risk/position-sizing.md)が優先されます。

<sub>[リスク](README.md)</sub>

# 📐 ポジションサイズ

同じシグナルを使う 2 人のトレーダーでも、サイズの決め方だけで結果がまったく変わります。

## 1. 定率法（1 回あたりのリスク）

1 回の取引ごとに資産の一定割合をリスクにさらします。リスクはストップに達したときの損失で測ります。

> **ポジション =（資産 × リスク %）/（エントリー価格 − ストップ価格）**

例：2 万ドルの口座、リスク 1% = 200 ドル。50 ドルで買い、ストップ 46 ドル → 1 株あたりリスク 4 ドル → **50 株**。

システマティック戦略での一般的なリスク：1 回あたり 0.25〜1%。

## 2. ボラティリティによるサイズ（ポジションごとのリスクパリティ）

金額ではなく、各ポジションの予想ボラティリティを同じにします。

> **ウェイト = 目標ボラティリティ / 資産のボラティリティ**

例：各ポジションの目標を年率 10% のボラティリティとします。ボラティリティ 6% の債券 → ウェイト 1.67（レバレッジが必要）または上限 1。ボラティリティ 60% のビットコイン → ウェイト 0.17。[時系列モメンタム](../strategies/multi-asset/time-series-momentum.md)や[リスクパリティ](../strategies/multi-asset/risk-parity.md)はこの方法でサイズを決めます。

📘 [EWMA ボラティリティ](https://hft.md/formulas/time-series/ewma-volatility/) · [ボラティリティのスケーリング](https://hft.md/formulas/time-series/volatility-scaling/)

## 3. ATR にもとづくストップとサイズ

ATR（アベレージ・トゥルー・レンジ）は、窓を含む典型的な 1 日の値幅を測ります。ストップを k × ATR（例：2 ATR）に置き、定率法の式でサイズを決めると、変動の大きい相場では自動的にポジションが小さくなります。

## 4. ポートフォリオ全体のボラティリティ・ターゲティング

ポートフォリオ全体の推定ボラティリティが目標（例：10〜15%）付近に保たれるよう調整します。[ボラティリティ管理型ポートフォリオ](../strategies/multi-asset/volatility-targeting.md)を参照し、`python code/strategies/volatility_targeting.py` を実行してみてください。

## 5. ケリー（そしてフル・ケリーを使うべきでない理由）

数学的には成長を最大化するサイズですが、ドローダウンに対して過酷で、エッジの推定誤差にとても敏感です。[ケリーのページ](kelly.md)を読んでください。

## ポートフォリオ全体の上限

| 上限 | 妥当な出発点 |
|---|---|
| 1 回あたりの最大リスク | 資産の 0.5〜1% |
| 1 日の最大損失 | 2〜3% → その日は取引をやめる |
| 1 銘柄の最大ポジション | 資産の 10〜20%（レバレッジなし） |
| 最大グロス・レバレッジ | 本番で 1 年過ぎるまでは 1〜2 倍 |
| 見直しを行う最大ドローダウン | 15〜20% → 止めて、見直し、サイズを変える |

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E8%B3%87%E7%94%A3%E3%80%81%E3%83%AA%E3%82%B9%E3%82%AF%20%25%E3%80%81%E3%82%A8%E3%83%B3%E3%83%88%E3%83%AA%E3%83%BC%E4%BE%A1%E6%A0%BC%E3%80%81%E3%82%B9%E3%83%88%E3%83%83%E3%83%97%E4%BE%A1%E6%A0%BC%E3%80%81%E4%BB%BB%E6%84%8F%E3%81%A7%20ATR%20%E3%81%A8%E7%9B%AE%E6%A8%99%E3%83%9C%E3%83%A9%E3%83%86%E3%82%A3%E3%83%AA%E3%83%86%E3%82%A3%E3%82%92%E5%8F%97%E3%81%91%E5%8F%96%E3%82%8A%E3%80%81%E5%AE%9A%E7%8E%87%E6%B3%95%E3%80%81ATR%20%E3%82%B9%E3%83%88%E3%83%83%E3%83%97%E3%80%81%E3%83%9C%E3%83%A9%E3%83%86%E3%82%A3%E3%83%AA%E3%83%86%E3%82%A3%E7%9B%AE%E6%A8%99%E3%80%81%E3%83%8F%E3%83%BC%E3%83%95%E3%83%BB%E3%82%B1%E3%83%AA%E3%83%BC%E3%81%AE%E3%82%B5%E3%82%A4%E3%82%BA%E3%81%A8%E3%80%81%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%AE%E3%82%B9%E3%83%88%E3%83%83%E3%83%97%E6%99%82%E3%81%AE%E3%83%89%E3%83%AB%E6%90%8D%E5%A4%B1%E3%82%92%E4%B8%A6%E3%81%B9%E3%81%A6%E8%A1%A8%E7%A4%BA%E3%81%99%E3%82%8B%E3%83%9D%E3%82%B8%E3%82%B7%E3%83%A7%E3%83%B3%E3%82%B5%E3%82%A4%E3%82%BA%E8%A8%88%E7%AE%97%E6%A9%9F%E3%82%92%20Python%20%E3%81%A7%E4%BD%9C%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E5%85%A5%E5%8A%9B%E3%83%81%E3%82%A7%E3%83%83%E3%82%AF%E3%81%A8%E3%82%8F%E3%81%8B%E3%82%8A%E3%82%84%E3%81%99%E3%81%84%E3%82%B3%E3%83%A1%E3%83%B3%E3%83%88%E3%82%92%E4%BB%98%E3%81%91%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../risk/position-sizing.md) · [简体中文](../../zh-CN/risk/position-sizing.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
