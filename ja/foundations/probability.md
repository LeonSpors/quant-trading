<sub>🌐 [English](../../foundations/probability.md) · [简体中文](../../zh-CN/foundations/probability.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../foundations/probability.md)が優先されます。

<sub>[基礎](README.md)</sub>

# 🎲 トレーダーのための確率

トレードとは、不確実性の中で何度も賭けをすることです。確率はその言語です。

---

## ベイズの定理

**直感：**新しい証拠が出てきたら信念を更新する。その幅は「自分が間違っていたら、その証拠はどれだけ意外か」に比例します。

P(A | B) = P(B | A) · P(A) / P(B)

**トレーダーにとってなぜ重要か：**「機能する」バックテストは証拠ですが、試すアイデアの 95% が無価値なら、合格したものの大半もやはり無価値です（基準率の問題）。ベイズは予測市場のトレードや、データ発表後の予測の更新の土台でもあります。

**例：**戦略のアイデア 20 個のうち 1 個に本物のエッジがあるとします。あなたの検証は本物のエッジの 80% を合格させ、偽物の 10% も合格させます。ある戦略が合格したとき、それが本物である確率は 0.05·0.8 / (0.05·0.8 + 0.95·0.1) ≈ **30%**。「勝った」バックテストの多くはやはり偽陽性なのです。

📘 [レッスン 01 · ベイズ（3D）](https://hft.md/learn/bayes/) · [条件付き確率](https://hft.md/formulas/probability/conditional-probability/) · [ベイズの公式](https://hft.md/formulas/probability/bayes-theorem/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=%E3%82%A2%E3%82%A4%E3%83%87%E3%82%A2%E3%81%AE%205%25%20%E3%81%A0%E3%81%91%E3%81%AB%E6%9C%AC%E7%89%A9%E3%81%AE%E3%82%A8%E3%83%83%E3%82%B8%E3%81%8C%E3%81%82%E3%82%8B%E3%81%A8%E3%81%84%E3%81%86%E6%88%A6%E7%95%A5%E6%A4%9C%E8%A8%BC%E3%81%AE%E4%BE%8B%E3%81%A7%E3%83%99%E3%82%A4%E3%82%BA%E3%81%AE%E5%AE%9A%E7%90%86%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%81%AB%E3%81%8A%E3%81%91%E3%82%8B%E5%9F%BA%E6%BA%96%E7%8E%87%E3%81%AE%E7%B7%B4%E7%BF%92%E5%95%8F%E9%A1%8C%E3%82%92%203%20%E3%81%A4%E3%80%811%20%E3%81%A4%E3%81%9A%E3%81%A4%E5%87%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

---

## 期待値

**直感：**1 回の賭けあたりの長期的な平均結果。

E[X] = Σ pᵢ · xᵢ

**トレーダーにとってなぜ重要か：**勝率 40% のトレードでも、利益が損失の 3 倍なら優秀かもしれません。勝率 90% でも、残り 10% の損失が巨大なら最悪かもしれません。期待値は必ず**コスト控除後**で計算しましょう。

**例：**40% の確率で +300 ドル、60% の確率で −100 ドル、1 回のコスト 10 ドル → EV = 0.4·300 − 0.6·100 − 10 = **+50 ドル**。

📘 [レッスン 02 · 期待値](https://hft.md/learn/expectation/) · [期待値の線形性](https://hft.md/formulas/probability/linearity-of-expectation/) · [損益分岐の勝率](https://hft.md/formulas/mental-math/breakeven-win-rate/)

---

## 分散とボラティリティ

**直感：**分散は結果が平均の周りにどれだけ散らばるかを測り、ボラティリティ（σ）はその平方根で、リターンと同じ単位です。

Var(X) = E[(X − μ)²]、σ_年率 ≈ σ_日次 · √252

**トレーダーにとってなぜ重要か：**ボラティリティはリスクの標準的な単位です。ポジションサイズ、シャープレシオ、オプション価格を決めます。そして σ は √時間 で増えるので、短期の結果はほとんどノイズに支配されます。

📘 [レッスン 03 · 分散](https://hft.md/learn/variance/) · [和の分散](https://hft.md/formulas/probability/variance-of-sum/) · [ボラティリティのスケーリング](https://hft.md/formulas/time-series/volatility-scaling/)

---

## 分布とファットテール

**直感：**分布は各結果がどれくらい起こりやすいかを表します。市場のリターンはおおむね釣鐘型に見えますが、**ファットテール**があります。極端な日が正規分布の予測よりずっと頻繁に起きるのです。

**トレーダーにとってなぜ重要か：**正規分布では S&P 500 の 1 日 −20%（1987 年 10 月）はほぼ起こりえません。しかし実際に起きました。正規分布を仮定するリスクモデルは暴落を過小評価します。[期待ショートフォール](https://hft.md/formulas/risk/expected-shortfall/)、ストレステスト、ポジション上限を使いましょう。

📘 [レッスン 04 · 分布](https://hft.md/learn/distributions/) · [正規分布](https://hft.md/formulas/distributions/normal-distribution/) · [対数正規分布](https://hft.md/formulas/distributions/log-normal/) · [t 分布](https://hft.md/formulas/distributions/student-t/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=Python%20%E3%81%A7%20SPY%20%E3%81%AE%2020%20%E5%B9%B4%E5%88%86%E3%81%AE%E6%97%A5%E6%AC%A1%E3%83%AA%E3%82%BF%E3%83%BC%E3%83%B3%E3%82%92%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89%E3%81%97%E3%81%A6%E6%AD%A3%E8%A6%8F%E5%88%86%E5%B8%83%E3%82%92%E5%BD%93%E3%81%A6%E3%81%AF%E3%82%81%E3%80%814%20%E6%A8%99%E6%BA%96%E5%81%8F%E5%B7%AE%E3%82%92%E8%B6%85%E3%81%88%E3%82%8B%E6%97%A5%E6%95%B0%E3%82%92%E6%AD%A3%E8%A6%8F%E5%88%86%E5%B8%83%E3%81%AE%E4%BA%88%E6%B8%AC%E3%81%A8%E5%AE%9F%E9%9A%9B%E3%81%A8%E3%81%A7%E6%AF%94%E3%81%B9%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%81%9D%E3%82%8C%E3%81%8C%E3%83%AA%E3%82%B9%E3%82%AF%E7%AE%A1%E7%90%86%E3%81%AB%E3%81%A8%E3%81%A3%E3%81%A6%E4%BD%95%E3%82%92%E6%84%8F%E5%91%B3%E3%81%99%E3%82%8B%E3%81%8B%E8%AA%AC%E6%98%8E%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

---

## 相関

**直感：**2 つのものが一緒に動く傾向があるか？ +1 = 完全に同調、0 = 無関係、−1 = 逆方向。

ρ = Cov(X, Y) / (σₓ · σᵧ)

**トレーダーにとってなぜ重要か：**分散投資は相関が低いときだけ効きますが、**暴落時には相関が 1 に向かって跳ね上がります**。まさに分散が一番必要なときにです。ペアトレード、リスクパリティ、ディスパージョンはすべて相関のトレードです。

📘 [レッスン 05 · 相関](https://hft.md/learn/correlation/) · [共分散](https://hft.md/formulas/probability/covariance/) · [ポートフォリオの分散](https://hft.md/formulas/risk/portfolio-variance/)

---

## 練習

- 🎯 実際の面接問題：[hft.md 問題集](https://hft.md/questions/)
- 🧠 暗算トレーニング：[hft.md の暗算の数式](https://hft.md/formulas/mental-math/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%81%AE%E9%9D%A2%E6%8E%A5%E3%81%A7%E5%87%BA%E3%82%8B%E3%82%88%E3%81%86%E3%81%AA%E7%A2%BA%E7%8E%87%E3%81%AE%E3%83%91%E3%82%BA%E3%83%AB%EF%BC%88%E3%82%B5%E3%82%A4%E3%82%B3%E3%83%AD%E3%80%81%E3%82%B3%E3%82%A4%E3%83%B3%E3%80%81%E6%9C%9F%E5%BE%85%E5%80%A4%E3%80%81%E6%9D%A1%E4%BB%B6%E4%BB%98%E3%81%8D%E7%A2%BA%E7%8E%87%EF%BC%89%E3%82%92%E3%80%81%E6%98%93%E3%81%97%E3%81%84%E3%82%82%E3%81%AE%E3%81%8B%E3%82%89%E9%9B%A3%E3%81%97%E3%81%84%E3%82%82%E3%81%AE%E3%81%B8%208%20%E5%95%8F%E5%87%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%821%20%E5%95%8F%E3%81%9A%E3%81%A4%E3%80%81%E8%A9%B0%E3%81%BE%E3%81%A3%E3%81%9F%E3%82%89%E3%83%92%E3%83%B3%E3%83%88%E3%82%92%E3%80%81%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%E7%9B%B4%E6%84%9F%E4%BB%98%E3%81%8D%E3%81%AE%E5%AE%8C%E5%85%A8%E3%81%AA%E8%A7%A3%E7%AD%94%E3%82%92%E7%A4%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

**次へ：**[📊 統計 →](statistics.md)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/probability.md) · [简体中文](../../zh-CN/foundations/probability.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
