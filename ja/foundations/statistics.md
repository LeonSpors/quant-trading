<sub>🌐 [English](../../foundations/statistics.md) · [简体中文](../../zh-CN/foundations/statistics.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../foundations/statistics.md)が優先されます。

<sub>[基礎](README.md)</sub>

# 📊 トレーダーのための統計

統計は、あなたのエッジが本物か運か、そしてそれを知るためにどれだけのデータが必要かを教えてくれます。

---

## 大数の法則と中心極限定理

**大数の法則：**独立した多数の賭けの平均は期待値に収束します。1 か月の好成績はほとんど何も語りませんが、数百回のトレードになると語り始めます。

**中心極限定理：**多数のランダムなものの平均はおおよそ正規分布に従うので、戦略の平均リターンに信頼区間を作れます。

📘 [レッスン 06 · 大数の法則と CLT](https://hft.md/learn/lln-clt/) · [大数の法則の数式](https://hft.md/formulas/probability/law-of-large-numbers/) · [CLT の数式](https://hft.md/formulas/probability/central-limit-theorem/)

---

## 信頼区間と t 統計量

平均の標準誤差は √n で小さくなります：SE = σ / √n。

年単位で測る戦略には、便利な経験則があります：

> **t 統計量 ≈ シャープレシオ × √(年数)**

| 年率シャープ | t = 2 に必要な年数 | 意味 |
|---|---|---|
| 2.0 | 1 | 強いエッジはすぐに現れる |
| 1.0 | 4 | 良い戦略でも何年分もの証拠が必要 |
| 0.5 | 16 | 公表されたファクターの多くはここ |
| 0.3 | 44 | データだけでは永遠に証明できないかも |

つまりエッジを「証明」するのにかかる時間はおよそ **(2 / シャープ)² 年**です。t 統計量 2 は最低ラインで、多くのアイデアを試したあとは**もっと**必要です（下の多重検定を参照）。

📘 [レッスン 07 · 信頼区間](https://hft.md/learn/confidence-intervals/) · [標準誤差](https://hft.md/formulas/statistics/standard-error/) · [t 統計量](https://hft.md/formulas/statistics/t-statistic/) · [√n の法則](https://hft.md/formulas/statistics/sqrt-n-rule/) · [p 値](https://hft.md/formulas/statistics/p-value/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=%E7%A7%81%E3%81%AE%E6%88%A6%E7%95%A5%E3%81%AF%206%20%E5%B9%B4%E5%88%86%E3%81%AE%E6%97%A5%E6%AC%A1%E3%83%87%E3%83%BC%E3%82%BF%E3%81%A7%E5%B9%B4%E7%8E%87%E3%82%B7%E3%83%A3%E3%83%BC%E3%83%97%200.8%20%E3%81%A7%E3%81%99%E3%80%82%E3%81%8A%E3%81%8A%E3%82%88%E3%81%9D%E3%81%AE%20t%20%E7%B5%B1%E8%A8%88%E9%87%8F%E3%81%A8%E3%82%B7%E3%83%A3%E3%83%BC%E3%83%97%E3%81%AE%2095%25%20%E4%BF%A1%E9%A0%BC%E5%8C%BA%E9%96%93%E3%82%92%E8%A8%88%E7%AE%97%E3%81%97%E3%80%81%E4%BF%A1%E3%81%98%E3%81%A6%E3%82%88%E3%81%84%E3%81%8B%E8%AA%AC%E6%98%8E%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%81%95%E3%82%89%E3%81%AB%E3%80%81%E3%81%93%E3%82%8C%E3%82%92%E9%81%B8%E3%81%B6%E5%89%8D%E3%81%AB%2050%20%E9%80%9A%E3%82%8A%E3%81%AE%E6%B4%BE%E7%94%9F%E6%A1%88%E3%82%92%E8%A9%A6%E3%81%97%E3%81%A6%E3%81%84%E3%81%9F%E5%A0%B4%E5%90%88%E3%80%81%E7%AD%94%E3%81%88%E3%81%8C%E3%81%A9%E3%81%86%E5%A4%89%E3%82%8F%E3%82%8B%E3%81%8B%E3%82%82%E8%AA%AC%E6%98%8E%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

---

## 多重検定（静かな殺し屋）

ランダムな戦略を 20 個試すと、平均して 1 個は運だけで「5% 水準で有意」に見えます。パラメータの組み合わせを 1,000 通り試せば、最良のものは素晴らしく見えるでしょう。これが**データスヌーピング**で、バックテストが本番で失敗する最大の原因です。

防ぎ方：
- 結果を見る**前に**仮説を決めて書き出す。
- 手をつけていない**ホールドアウト**期間を残し、見るのは 1 回だけ。
- 基準を上げる：新しいファクターには t > 2 ではなく t > 3 が必要だと多くの研究者が主張しています。
- 試した派生案をすべて数え、報告する。

詳しくは：[バックテストの落とし穴](../backtesting/pitfalls.md#5-データスヌーピング--p-ハッキング)

---

## 回帰

**直感：**X から Y を最もよく説明する直線を見つけること。トレードではベータ、ヘッジ比率、ファクター・エクスポージャー、アルファの推定に使います。

y = α + β·x + ε

- **β（ベータ）：**感応度。株の市場に対するベータ、ペアトレードのヘッジ比率。
- **α（アルファ）：**エクスポージャーを差し引いた残り。本物の「エッジ」は、十分な t 統計量を伴うプラスの α として現れます。
- **R²：**説明される分散の割合。

📘 [レッスン 10 · 回帰](https://hft.md/learn/regression/) · [OLS の傾き](https://hft.md/formulas/regression/ols-slope/) · [R²](https://hft.md/formulas/regression/r-squared/) · [レッスン 13 · 計量経済学](https://hft.md/learn/econometrics/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=statsmodels%20%E3%82%92%E4%BD%BF%E3%81%A3%E3%81%A6%E7%A7%81%E3%81%AE%E6%88%A6%E7%95%A5%E3%81%AE%E6%97%A5%E6%AC%A1%E3%83%AA%E3%82%BF%E3%83%BC%E3%83%B3%E3%82%92%20S%26P%20500%EF%BC%88SPY%EF%BC%89%E3%81%AE%E3%83%AA%E3%82%BF%E3%83%BC%E3%83%B3%E3%81%A7%E5%9B%9E%E5%B8%B0%E3%81%97%E3%80%81%E3%82%A2%E3%83%AB%E3%83%95%E3%82%A1%EF%BC%88%E5%B9%B4%E7%8E%87%EF%BC%89%E3%80%81%E3%83%99%E3%83%BC%E3%82%BF%E3%80%81%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%AE%20t%20%E7%B5%B1%E8%A8%88%E9%87%8F%E3%80%81R%C2%B2%20%E3%82%92%E5%A0%B1%E5%91%8A%E3%81%99%E3%82%8B%20Python%20%E3%82%92%E6%9B%B8%E3%81%84%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%81%9D%E3%81%97%E3%81%A6%E3%80%81%E3%81%93%E3%81%AE%E6%88%A6%E7%95%A5%E3%81%AB%E6%9C%AC%E7%89%A9%E3%81%AE%E3%82%A2%E3%83%AB%E3%83%95%E3%82%A1%E3%81%8C%E3%81%82%E3%82%8B%E3%81%AE%E3%81%8B%E3%80%81%E3%81%9F%E3%81%A0%E3%81%AE%E3%83%AC%E3%83%90%E3%83%AC%E3%83%83%E3%82%B8%E4%BB%98%E3%81%8D%E5%B8%82%E5%A0%B4%E3%82%A8%E3%82%AF%E3%82%B9%E3%83%9D%E3%83%BC%E3%82%B8%E3%83%A3%E3%83%BC%E3%81%AA%E3%81%AE%E3%81%8B%E3%82%92%E5%B9%B3%E6%98%93%E3%81%AB%E8%AA%AC%E6%98%8E%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

---

**次へ：**[⏱️ 時系列 →](time-series.md)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/statistics.md) · [简体中文](../../zh-CN/foundations/statistics.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
