<sub>🌐 [English](../../foundations/time-series.md) · [简体中文](../../zh-CN/foundations/time-series.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../foundations/time-series.md)が優先されます。

<sub>[基礎](README.md)</sub>

# ⏱️ トレーダーのための時系列

価格は時間に沿った系列であり、ほとんどのクオンツの概念は今日と昨日の関係についての話です。

---

## リターン：単純リターンと対数リターン

- 単純リターン：rₜ = Pₜ / Pₜ₋₁ − 1（ポートフォリオ内で**資産**をまたいで足せる）
- 対数リターン：ln(Pₜ / Pₜ₋₁)（**時間**をまたいで足せる）

ポートフォリオの計算には単純リターン、複利や統計には対数リターンを使います。必ず**調整済み**価格（株式分割、配当）を使いましょう。

📘 [単純リターンと対数リターン](https://hft.md/formulas/time-series/simple-vs-log-returns/) · [対数リターンの近似](https://hft.md/formulas/mental-math/log-return-approx/)

## ランダムウォーク

価格が純粋なランダムウォークなら、過去の値動きは将来について何も語らず、ほとんどのトレードルールはノイズです。あらゆる戦略は、価格がある特定の意味で完全なランダムウォーク**ではない**と主張しているのです。

📘 [ランダムウォーク（3D）](https://hft.md/formulas/time-series/random-walk/)

## 自己相関：モメンタムと平均回帰

自己相関 = 系列とそれ自身の過去との相関。

- ある期間で**正**の自己相関 → トレンドが続く → [モメンタム](../strategies/multi-asset/time-series-momentum.md)
- **負**の自己相関 → 値動きが反転する → [リバーサル](../strategies/equities/short-term-reversal.md)、[ペアトレード](../strategies/equities/pairs-trading.md)

📘 [自己相関](https://hft.md/formulas/time-series/autocorrelation/) · [AR(1)](https://hft.md/formulas/time-series/ar1/)

## 平均回帰と半減期

sₜ = φ·sₜ₋₁ + ε に従うスプレッドの**半減期**（乖離が半分になるまでの時間）は ln(0.5) / ln(φ) です。ペアトレードにどれくらい時間がかかるかを教えてくれます。半減期が保有できる期間より長いなら、取引すべきではありません。

📘 [平均回帰の半減期](https://hft.md/formulas/time-series/mean-reversion-half-life/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-10A37F?style=flat-square)](https://chatgpt.com/?q=2%20%E3%81%A4%E3%81%AE%E4%BE%A1%E6%A0%BC%E7%B3%BB%E5%88%97%E3%82%92%E5%8F%97%E3%81%91%E5%8F%96%E3%82%8A%E3%80%81%E3%83%AD%E3%83%BC%E3%83%AA%E3%83%B3%E3%82%B0%E3%81%AE%E3%83%98%E3%83%83%E3%82%B8%E6%AF%94%E7%8E%87%E3%81%A7%E5%AF%BE%E6%95%B0%E4%BE%A1%E6%A0%BC%E3%81%AE%E3%82%B9%E3%83%97%E3%83%AC%E3%83%83%E3%83%89%E3%82%92%E4%BD%9C%E3%82%8A%E3%80%81ADF%20%E6%A4%9C%E5%AE%9A%E3%81%A7%E5%AE%9A%E5%B8%B8%E6%80%A7%E3%82%92%E8%AA%BF%E3%81%B9%E3%80%81AR%281%29%20%E4%BF%82%E6%95%B0%E3%81%A8%E5%8D%8A%E6%B8%9B%E6%9C%9F%E3%82%92%E6%8E%A8%E5%AE%9A%E3%81%97%E3%80%81%E3%83%9A%E3%82%A2%E3%81%A8%E3%81%97%E3%81%A6%E5%8F%96%E5%BC%95%E3%81%A7%E3%81%8D%E3%82%8B%E3%81%8B%E3%82%92%E5%B9%B3%E6%98%93%E3%81%AB%E6%95%99%E3%81%88%E3%81%A6%E3%81%8F%E3%82%8C%E3%82%8B%20Python%20%E3%82%92%E6%9B%B8%E3%81%84%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

## ボラティリティ・クラスタリング

静かな時期の後には静かな時期が、荒れた時期の後には荒れた時期が続きます。だから直近のボラティリティが近い将来のボラティリティを予測でき、[ボラティリティ・ターゲティング](../strategies/multi-asset/volatility-targeting.md)やほとんどのポジションサイズの土台になっています。

- **EWMA ボラティリティ：**σ²ₜ = λ·σ²ₜ₋₁ + (1 − λ)·r²ₜ₋₁（RiskMetrics は λ = 0.94 を使用）
- **GARCH(1,1)：**推定値が回帰していく長期平均ボラティリティを加えたもの

📘 [EWMA ボラティリティ](https://hft.md/formulas/time-series/ewma-volatility/) · [GARCH](https://hft.md/formulas/time-series/garch/) · [ボラティリティのスケーリング](https://hft.md/formulas/time-series/volatility-scaling/)

## 定常性

ほとんどの統計手法は、過程が時間とともに変わらないと仮定します。価格は定常ではなく、リターンはおおよそ定常で、スプレッドは場合によります。市場は**レジーム**も変わります（低金利の時代と高金利の時代、呼び値の 10 進法化の前後）。あるレジームでの結果が次のレジームでも通用するとは限りません。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E5%AE%9A%E5%B8%B8%E6%80%A7%E3%80%81%E3%83%AC%E3%82%B8%E3%83%BC%E3%83%A0%E3%80%81%E6%A7%8B%E9%80%A0%E5%A4%89%E5%8C%96%E3%82%92%E3%83%88%E3%83%AC%E3%83%BC%E3%83%80%E3%83%BC%E3%81%A8%E3%81%97%E3%81%A6%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E3%83%AC%E3%82%B8%E3%83%BC%E3%83%A0%E3%81%AE%E5%A4%89%E5%8C%96%E3%81%A7%E6%88%A6%E7%95%A5%E3%81%8C%E6%A9%9F%E8%83%BD%E3%81%97%E3%81%AA%E3%81%8F%E3%81%AA%E3%81%A3%E3%81%9F%E6%AD%B4%E5%8F%B2%E7%9A%84%E3%81%AA%E4%BE%8B%E3%82%92%203%20%E3%81%A4%E6%8C%99%E3%81%92%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%E3%80%81%E6%88%A6%E7%95%A5%E3%81%AE%E3%83%AA%E3%82%BF%E3%83%BC%E3%83%B3%E3%81%AE%E6%A7%8B%E9%80%A0%E5%A4%89%E5%8C%96%E3%82%92%E6%A4%9C%E5%87%BA%E3%81%99%E3%82%8B%20Python%20%E3%82%92%E8%A6%8B%E3%81%9B%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

---

**次へ：**[🤖 機械学習 →](machine-learning.md)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/time-series.md) · [简体中文](../../zh-CN/foundations/time-series.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
