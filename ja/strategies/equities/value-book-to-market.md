<sub>🌐 [English](../../../strategies/equities/value-book-to-market.md) · [简体中文](../../../zh-CN/strategies/equities/value-book-to-market.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../../strategies/equities/value-book-to-market.md)が優先されます。

<sub>[戦略](../README.md) › [📊 株式](README.md)</sub>

# バリュー（簿価時価比率）

> **長期的には、割安株が割高株を上回ってきた。**

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fja%2Fstrategies%2Fequities%2Fvalue-book-to-market.md%20%E3%82%92%E8%AA%AD%E3%82%93%E3%81%A7%E3%80%81%E9%A0%AD%E3%81%AE%E3%81%84%E3%81%84%2015%20%E6%AD%B3%E3%81%AB%E6%95%99%E3%81%88%E3%82%8B%E3%82%88%E3%81%86%E3%81%AB%E3%80%8C%E3%83%90%E3%83%AA%E3%83%A5%E3%83%BC%EF%BC%88%E7%B0%BF%E4%BE%A1%E6%99%82%E4%BE%A1%E6%AF%94%E7%8E%87%EF%BC%89%E3%80%8D%E3%81%A8%E3%81%84%E3%81%86%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E6%88%A6%E7%95%A5%E3%82%92%E6%95%99%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E5%85%B7%E4%BD%93%E7%9A%84%E3%81%AA%E6%95%B0%E5%80%A4%E4%BE%8B%E3%82%92%201%20%E3%81%A4%E4%BD%BF%E3%81%84%E3%80%81%E3%81%AA%E3%81%9C%E6%A9%9F%E8%83%BD%E3%81%97%E3%81%86%E3%82%8B%E3%81%AE%E3%81%8B%E3%80%81%E3%81%A9%E3%81%86%E5%A4%B1%E6%95%97%E3%81%99%E3%82%8B%E3%81%AE%E3%81%8B%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%203%20%E3%81%A4%E3%81%AE%E8%B3%AA%E5%95%8F%E3%82%92%201%20%E3%81%A4%E3%81%9A%E3%81%A4%E5%87%BA%E3%81%97%E3%81%A6%E7%A7%81%E3%81%AE%E7%AD%94%E3%81%88%E3%82%92%E5%BE%85%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

| 難易度 | 保有期間 | 市場 | 実行できるコード |
|---|---|---|---|
| 🟢 初級 | 毎月〜毎年 | 株式 | GPT-6.3 Astra に作ってもらう ↓ |

## 💡 やさしい説明

各企業の会計上の純資産（簿価）と市場価格を比べます。簿価に対して割安な株が「バリュー」、割高な株が「グロース」です。バリュー投資は割安側を保有し、ロングショート版では割高側を売ります。

## 🤔 なぜ機能しうるのか？

- リスクによる説明：割安な企業は苦境にありリスクが高いことが多く、投資家は高いリターンを求めます。
- 行動による説明：投資家は割安企業の悪いニュースと人気企業の良いニュースを過度に外挿します。

## 📐 ルール

1. 簿価時価比率 = 簿価純資産 / 時価総額。当時入手できたデータのみ使用（会計データは約 6 か月遅らせる）。
2. 毎年（または毎月）順位付けし、上位 30% を買い、下位 30% を売る。
3. 現代版は複数の指標を組み合わせます：益回り、キャッシュフロー/価格、売上/価格。

## 🗂️ 必要なデータ

- 公表日付きのファンダメンタルデータ（当時時点）
- 価格と発行済株式数

## ⚠️ 失敗パターン（2 回読んでください）

- バリューは 10 年にわたって負け続けることがあります（2007〜2020 年頃は厳しい時期でした）。
- 修正後の、あるいはまだ公表されていない会計数値を使うと先読みバイアスになります。
- 簿価はソフトウェアやブランドなどの無形資産を反映しないため、シグナルが弱まったという見方もあります。

## 🤖 GPT-6.3 Astra で学ぶ：ワンクリックで

| やりたいこと | クリック |
|---|---|
| やさしく解説 + クイズ | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fja%2Fstrategies%2Fequities%2Fvalue-book-to-market.md%20%E3%82%92%E8%AA%AD%E3%82%93%E3%81%A7%E3%80%81%E9%A0%AD%E3%81%AE%E3%81%84%E3%81%84%2015%20%E6%AD%B3%E3%81%AB%E6%95%99%E3%81%88%E3%82%8B%E3%82%88%E3%81%86%E3%81%AB%E3%80%8C%E3%83%90%E3%83%AA%E3%83%A5%E3%83%BC%EF%BC%88%E7%B0%BF%E4%BE%A1%E6%99%82%E4%BE%A1%E6%AF%94%E7%8E%87%EF%BC%89%E3%80%8D%E3%81%A8%E3%81%84%E3%81%86%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E6%88%A6%E7%95%A5%E3%82%92%E6%95%99%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E5%85%B7%E4%BD%93%E7%9A%84%E3%81%AA%E6%95%B0%E5%80%A4%E4%BE%8B%E3%82%92%201%20%E3%81%A4%E4%BD%BF%E3%81%84%E3%80%81%E3%81%AA%E3%81%9C%E6%A9%9F%E8%83%BD%E3%81%97%E3%81%86%E3%82%8B%E3%81%AE%E3%81%8B%E3%80%81%E3%81%A9%E3%81%86%E5%A4%B1%E6%95%97%E3%81%99%E3%82%8B%E3%81%AE%E3%81%8B%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%203%20%E3%81%A4%E3%81%AE%E8%B3%AA%E5%95%8F%E3%82%92%201%20%E3%81%A4%E3%81%9A%E3%81%A4%E5%87%BA%E3%81%97%E3%81%A6%E7%A7%81%E3%81%AE%E7%AD%94%E3%81%88%E3%82%92%E5%BE%85%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82) |
| 完全な Python バックテストを書く | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fja%2Fstrategies%2Fequities%2Fvalue-book-to-market.md%20%E3%82%92%E4%BB%95%E6%A7%98%E3%81%A8%E3%81%97%E3%81%A6%E3%80%81pandas%20%E3%81%A8%20yfinance%20%E3%81%A7%E3%80%8C%E3%83%90%E3%83%AA%E3%83%A5%E3%83%BC%EF%BC%88%E7%B0%BF%E4%BE%A1%E6%99%82%E4%BE%A1%E6%AF%94%E7%8E%87%EF%BC%89%E3%80%8D%E3%81%AE%E5%AE%8C%E5%85%A8%E3%81%AB%E5%8B%95%E3%81%8F%20Python%20%E3%83%90%E3%83%83%E3%82%AF%E3%83%86%E3%82%B9%E3%83%88%E3%82%92%E6%9B%B8%E3%81%84%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%83%AB%E3%83%BC%E3%83%AB%EF%BC%9A%E3%82%B7%E3%82%B0%E3%83%8A%E3%83%AB%E3%81%AF%E9%81%8E%E5%8E%BB%E3%81%AE%E3%83%87%E3%83%BC%E3%82%BF%E3%81%AE%E3%81%BF%E4%BD%BF%E7%94%A8%E3%80%81%E7%B4%84%E5%AE%9A%E3%81%AF%E6%AC%A1%E3%81%AE%E8%B6%B3%E3%80%81%E3%82%B3%E3%82%B9%E3%83%88%E3%81%AF%2010bps%E3%80%81%E5%85%A8%E6%9C%9F%E9%96%93%E3%81%A8%E6%9C%80%E5%BE%8C%E3%81%AE%2030%25%20%E3%81%AE%E3%83%9B%E3%83%BC%E3%83%AB%E3%83%89%E3%82%A2%E3%82%A6%E3%83%88%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%20CAGR%E3%83%BB%E3%82%B7%E3%83%A3%E3%83%BC%E3%83%97%E3%83%AC%E3%82%B7%E3%82%AA%E3%83%BB%E6%9C%80%E5%A4%A7%E3%83%89%E3%83%AD%E3%83%BC%E3%83%80%E3%82%A6%E3%83%B3%E3%83%BB%E5%9B%9E%E8%BB%A2%E7%8E%87%E3%82%92%E5%A0%B1%E5%91%8A%E3%80%82%E3%82%B3%E3%83%BC%E3%83%89%E3%81%AE%E5%90%84%E3%83%96%E3%83%AD%E3%83%83%E3%82%AF%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82) |
| 厳しいファンドマネージャーとして徹底批判 | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=%E6%87%90%E7%96%91%E7%9A%84%E3%81%AA%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%81%AE%E3%83%AC%E3%83%93%E3%83%A5%E3%82%A2%E3%83%BC%E3%81%A8%E3%81%97%E3%81%A6%E6%8C%AF%E3%82%8B%E8%88%9E%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fja%2Fstrategies%2Fequities%2Fvalue-book-to-market.md%20%E3%81%AE%E3%80%8C%E3%83%90%E3%83%AA%E3%83%A5%E3%83%BC%EF%BC%88%E7%B0%BF%E4%BE%A1%E6%99%82%E4%BE%A1%E6%AF%94%E7%8E%87%EF%BC%89%E3%80%8D%E6%88%A6%E7%95%A5%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%E3%80%81%E3%83%90%E3%83%83%E3%82%AF%E3%83%86%E3%82%B9%E3%83%88%E3%81%8C%E7%8F%BE%E5%AE%9F%E3%82%88%E3%82%8A%E8%89%AF%E3%81%8F%E8%A6%8B%E3%81%88%E3%82%8B%E6%9C%80%E3%82%82%E5%8F%AF%E8%83%BD%E6%80%A7%E3%81%AE%E9%AB%98%E3%81%84%E7%90%86%E7%94%B1%E3%82%92%207%20%E3%81%A4%EF%BC%88%E5%85%88%E8%AA%AD%E3%81%BF%E3%80%81%E7%94%9F%E5%AD%98%E8%80%85%E3%83%90%E3%82%A4%E3%82%A2%E3%82%B9%E3%80%81%E3%82%B3%E3%82%B9%E3%83%88%E3%80%81%E3%82%AD%E3%83%A3%E3%83%91%E3%82%B7%E3%83%86%E3%82%A3%E3%80%81%E3%83%87%E3%83%BC%E3%82%BF%E3%83%9E%E3%82%A4%E3%83%8B%E3%83%B3%E3%82%B0%E3%80%81%E3%83%AC%E3%82%B8%E3%83%BC%E3%83%A0%E5%A4%89%E5%8C%96%E3%80%81%E6%B7%B7%E9%9B%91%EF%BC%89%E6%8C%99%E3%81%92%E3%80%81%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%AB%E5%85%B7%E4%BD%93%E7%9A%84%E3%81%AA%E6%A4%9C%E8%A8%BC%E6%96%B9%E6%B3%95%E3%82%92%E7%A4%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82) |
| 検証する価値のある派生案 | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=%E3%80%8C%E3%83%90%E3%83%AA%E3%83%A5%E3%83%BC%EF%BC%88%E7%B0%BF%E4%BE%A1%E6%99%82%E4%BE%A1%E6%AF%94%E7%8E%87%EF%BC%89%E3%80%8D%E6%88%A6%E7%95%A5%EF%BC%88https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fja%2Fstrategies%2Fequities%2Fvalue-book-to-market.md%EF%BC%89%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%E3%80%81%E6%A4%9C%E8%A8%BC%E3%81%99%E3%82%8B%E4%BE%A1%E5%80%A4%E3%81%AE%E3%81%82%E3%82%8B%E6%B4%BE%E7%94%9F%E6%A1%88%E3%82%92%205%20%E3%81%A4%E3%80%81%E9%81%8E%E5%AD%A6%E7%BF%92%E3%81%A7%E3%81%AF%E3%81%AA%E3%81%8F%E9%A0%91%E5%81%A5%E3%81%A7%E3%81%82%E3%82%8B%E5%8F%AF%E8%83%BD%E6%80%A7%E3%81%AE%E9%AB%98%E3%81%84%E9%A0%86%E3%81%AB%E6%8C%99%E3%81%92%E3%80%81%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%A9%E3%82%93%E3%81%AA%E7%B5%90%E6%9E%9C%E3%81%AA%E3%82%89%E5%8D%B4%E4%B8%8B%E3%81%99%E3%81%B9%E3%81%8D%E3%81%8B%E3%82%92%E7%A4%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82) |

## 📘 背景にある数学（hft.md の無料インタラクティブ 3D）

- [CAPM](https://hft.md/formulas/risk/capm/)
- [レッスン 10 · 回帰](https://hft.md/learn/regression/)
- [ウォーレン・バフェット ツールキット](https://hft.md/warren-buffett/)
- [クオンツ数式 94 個すべて](https://hft.md/formulas/) · [全 21 レッスンのコース](https://hft.md/learn/)

## 📄 元の研究

Fama, E. F. & French, K. R. (1992). *The Cross-Section of Expected Stock Returns.* Journal of Finance, 47(2).

<sub>タイトルを Google Scholar や SSRN で検索すると無料版が見つかります。[strategy-from-paper ワークフロー](../../astra/workflows.md#2-論文--ルール)で GPT-6.3 Astra に要約してもらうこともできます。</sub>

## 🔗 関連する戦略

[クロスセクショナル・モメンタム](cross-sectional-momentum.md) · [短期リバーサル](short-term-reversal.md) · [サイズ（小型株プレミアム）](size-small-caps.md) · [低ボラティリティ・アノマリー](low-volatility.md) · [ベッティング・アゲインスト・ベータ（BAB）](betting-against-beta.md) · [クオリティ / 売上総利益率](quality-profitability.md) · [ピオトロスキー F スコア](piotroski-f-score.md) · [アクルーアル・アノマリー](accrual-anomaly.md) · [資産成長効果](asset-growth.md) · [52 週高値モメンタム](52-week-high.md) · [決算発表後ドリフト（PEAD）](post-earnings-drift.md) · [決算発表プレミアム](earnings-announcement-premium.md) · [残差モメンタム](residual-momentum.md) · [業種 / セクター・モメンタム](industry-momentum.md) · [月末効果](turn-of-the-month.md) · [オーバーナイト対日中リターン](overnight-vs-intraday.md) · [ペアトレード](pairs-trading.md) · [PCA による統計的裁定](pca-statistical-arbitrage.md) · [空売り残高シグナル](short-interest.md)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

> [!CAUTION]
> 学習目的のコンテンツであり、投資助言ではありません。論文やバックテストの過去の成績は将来の結果を保証しません。まずはペーパートレードから。

---

<div align="center">

**[🗺️ 学習マップ](../../learning-map/README.md)** · **[🏠 ホーム](../../../README.ja.md)** · **[📈 戦略](../README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../../strategies/equities/value-book-to-market.md) · [简体中文](../../../zh-CN/strategies/equities/value-book-to-market.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
