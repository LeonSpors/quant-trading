<sub>🌐 [English](../../foundations/README.md) · [简体中文](../../zh-CN/foundations/README.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../foundations/README.md)が優先されます。

# 🧮 基礎

このリポジトリのすべての戦略の裏にある数学を、数学者ではなくトレーダー向けに解説します。各ページには**直感**、**本当に大事な 1 つの数式**、**トレーダーにとってなぜ重要か**、**[hft.md](https://hft.md) のインタラクティブな 3D 版**へのリンク、そして練習用の **Ask GPT-6.3 Astra** ボタンがあります。

| ページ | 内容 | インタラクティブ |
|---|---|---|
| [🎲 確率](probability.md) | ベイズ、期待値、分散、ファットテール、相関 | [hft.md レッスン 1〜5](https://hft.md/learn/) |
| [📊 統計](statistics.md) | 大数の法則と CLT、信頼区間、t 統計量、回帰、多重検定 | [レッスン 6〜7、10](https://hft.md/learn/) |
| [⏱️ 時系列](time-series.md) | リターン、自己相関、平均回帰、ボラティリティ・クラスタリング、GARCH | [時系列の数式](https://hft.md/formulas/time-series/) |
| [🤖 機械学習](machine-learning.md) | 過学習、バイアスとバリアンス、正則化、PCA、正しい検証 | [レッスン 8〜12](https://hft.md/learn/) |
| [🎢 オプションの数学](options-math.md) | ペイオフ、ブラック–ショールズ、グリークス、インプライド・ボラティリティ | [オプションの数式](https://hft.md/formulas/options/) |

> [!TIP]
> 本で学びたい？ hft.md の **[クオンツ本棚](https://hft.md/quant-books/)** には、数学とクオンツの本 216 冊が読書マップ順に並んでいます。本棚全体を 1 つのリンクで GPT-6.3 Astra に渡すこともできます：**[hft.md/books/llms](https://hft.md/books/llms/)**。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%81%AB%E5%BF%85%E8%A6%81%E3%81%AA%E6%95%B0%E5%AD%A6%E3%82%92%E5%AD%A6%E3%81%B3%E3%81%9F%E3%81%84%E3%81%A7%E3%81%99%E3%80%82%E4%BB%A3%E6%95%B0%E3%80%81%E7%A2%BA%E7%8E%87%E3%80%81%E7%B5%B1%E8%A8%88%E3%80%81%E7%B7%9A%E5%BD%A2%E4%BB%A3%E6%95%B0%E3%80%81%E5%BE%AE%E7%A9%8D%E5%88%86%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%E3%80%81%E8%A8%BA%E6%96%AD%E3%81%AE%E3%81%9F%E3%82%81%E3%81%AE%E8%B3%AA%E5%95%8F%E3%82%92%205%20%E3%81%A4%E3%80%811%20%E3%81%A4%E3%81%9A%E3%81%A4%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E7%A7%81%E3%81%AE%E7%AD%94%E3%81%88%E3%82%92%E3%82%82%E3%81%A8%E3%81%AB%E3%80%81%E9%A3%9B%E3%81%B0%E3%81%97%E3%81%A6%E3%82%88%E3%81%84%E3%83%86%E3%83%BC%E3%83%9E%E3%81%A8%E6%9C%80%E5%88%9D%E3%81%AB%E5%AD%A6%E3%81%B6%E3%81%B9%E3%81%8D%E3%83%86%E3%83%BC%E3%83%9E%E3%82%92%E6%AD%A3%E7%A2%BA%E3%81%AB%E7%A4%BA%E3%81%97%E3%80%813%20%E9%80%B1%E9%96%93%E3%81%AE%E3%83%97%E3%83%A9%E3%83%B3%E3%82%92%E4%BD%9C%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

## チートシート

| 概念 | 数式 | ひとことで |
|---|---|---|
| 期待値 | E[X] = Σ pᵢ·xᵢ | その賭けを永遠に繰り返したときの平均結果 |
| 分散 | Var(X) = E[(X − μ)²] | 結果のばらつき |
| ボラティリティのスケーリング | σ_T = σ_daily · √T | リスクは時間の平方根で増える |
| シャープレシオ | （平均リターン − 無リスク金利）/ ボラティリティ | リスク 1 単位あたりのリターン |
| 戦略の t 統計量 | ≈ シャープ × √年数 | エッジが運ではないとどれだけ確信できるか |
| 相関 | ρ = Cov(X,Y) / (σₓσᵧ) | 2 つのものが一緒に動くか（−1〜+1） |
| ポートフォリオの分散（2 資産） | w₁²σ₁² + w₂²σ₂² + 2w₁w₂ρσ₁σ₂ | 分散投資が効く理由 |
| ベータ | Cov(株, 市場) / Var(市場) | 市場への感応度 |
| ケリー比率 | f* = エッジ / オッズ = p − q/b | 成長を最大化する賭けのサイズ（半分を使う） |
| 損失からの回復 | 必要な上昇率 = 1/(1 − 損失) − 1 | −50% からの回復には +100% が必要 |

すべてライブの 3D モデル付き：**[hft.md/formulas](https://hft.md/formulas/)**

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/README.md) · [简体中文](../../zh-CN/foundations/README.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
