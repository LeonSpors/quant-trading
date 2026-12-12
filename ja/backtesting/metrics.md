<sub>🌐 [English](../../backtesting/metrics.md) · [简体中文](../../zh-CN/backtesting/metrics.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../backtesting/metrics.md)が優先されます。

<sub>[バックテスト](README.md)</sub>

# 📏 本当に重要な指標

| 指標 | 数式 / 意味 | 知っておくこと | 学ぶ |
|---|---|---|---|
| **CAGR（年率成長率）** | (最終 / 開始)^(1/年数) − 1 | リスクを無視している。単独で使わない | [複利成長](https://hft.md/formulas/mental-math/compound-growth/) |
| **ボラティリティ** | 日次リターンの標準偏差 × √252 | リスクの標準的な単位 | [ボラティリティのスケーリング](https://hft.md/formulas/time-series/volatility-scaling/) |
| **シャープレシオ** | 平均超過リターン / ボラティリティ（年率） | 0.5 でまずまず、1.0 でとても良い、日次戦略で 2 超は要注意 | [シャープ](https://hft.md/formulas/risk/sharpe-ratio/) |
| **ソルティノレシオ** | シャープに似ているが下方ボラティリティだけを使う | 歪んだ分布の戦略に有用 | [ソルティノ](https://hft.md/formulas/risk/sortino-ratio/) |
| **t 統計量** | ≈ シャープ × √年数 | 2 未満 = 運の可能性が十分ある | [t 統計量](https://hft.md/formulas/statistics/t-statistic/) |
| **最大ドローダウン** | 高値から底値までの最大の下落 | 自問しよう：本当に持ち続けられたか？ | [最大ドローダウン](https://hft.md/formulas/risk/max-drawdown/) |
| **水面下期間** | 以前の高値を下回っていた最長期間 | 感情面では深さより重要なことが多い | — |
| **カルマーレシオ** | CAGR ÷ 最大ドローダウンの大きさ | 痛み 1 単位あたりのリターン | — |
| **回転率** | 1 年あたりのウェイト変化の絶対値の合計 | コストを決める。回転率 10 倍 × 10bps = 年 1% | — |
| **勝率とペイオフ** | 勝ちトレードの割合、平均利益 / 平均損失 | 単独では無意味。組み合わせて期待値を見る | [損益分岐の勝率](https://hft.md/formulas/mental-math/breakeven-win-rate/) |
| **ベータ / アルファ** | 市場への回帰 | 実力か、ただの市場エクスポージャーか？ | [ベータ](https://hft.md/formulas/risk/beta/) · [CAPM](https://hft.md/formulas/risk/capm/) |
| **VaR / 期待ショートフォール** | 95/99% の裾の損失、それを超えた場合の平均損失 | ファットテールには ES の方が良い | [VaR](https://hft.md/formulas/risk/value-at-risk/) · [ES](https://hft.md/formulas/risk/expected-shortfall/) |
| **歪度** | リターンの非対称性 | 負の歪度 = 小さな利益が多く、まれに大損（ボラ売り、キャリー） | — |

## 結果の表の読み方

[`code/`](../code/README.md) のスクリプトは、このような表を表示します（数値は例示）：

```
                                 years  CAGR %  Vol %  Sharpe  t-stat  MaxDD %  Hit rate %
strategy (net, full)              20.7    7.96  14.22    0.61    2.77   -37.40        51.0
strategy (net, last 30%)           6.2    9.48  14.23    0.71    1.76   -27.00        53.2
strategy (gross, full)            20.7    8.41  14.22    0.64    2.92   -36.90        51.0
benchmark (full)                  20.7    6.10  18.90    0.40    1.82   -55.20        52.4
```

確認すべき質問：
1. **net（コスト控除後）**は **gross（控除前）**よりずっと悪い？ → コストに敏感。
2. **ホールドアウト（last 30%）**は全期間と似ている？ → 大きく悪ければ過学習の可能性大。
3. **t 統計量**は 2（できれば 3）を超えている？ → そうでなければ運かもしれない。
4. **ドローダウン**は感情的にも金銭的にも耐えられるもの？
5. CAGR だけでなくシャープで**ベンチマーク**に勝っている？

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E5%85%A8%E6%9C%9F%E9%96%93%E3%80%8130%25%20%E3%81%AE%E3%83%9B%E3%83%BC%E3%83%AB%E3%83%89%E3%82%A2%E3%82%A6%E3%83%88%E3%80%81%E3%82%B3%E3%82%B9%E3%83%88%E6%8E%A7%E9%99%A4%E5%89%8D%E3%80%81%E3%83%99%E3%83%B3%E3%83%81%E3%83%9E%E3%83%BC%E3%82%AF%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%20CAGR%E3%80%81%E3%83%9C%E3%83%A9%E3%83%86%E3%82%A3%E3%83%AA%E3%83%86%E3%82%A3%E3%80%81%E3%82%B7%E3%83%A3%E3%83%BC%E3%83%97%E3%80%81t%20%E7%B5%B1%E8%A8%88%E9%87%8F%E3%80%81%E6%9C%80%E5%A4%A7%E3%83%89%E3%83%AD%E3%83%BC%E3%83%80%E3%82%A6%E3%83%B3%E3%80%81%E5%8B%9D%E7%8E%87%E3%82%92%E5%90%AB%E3%82%80%E3%83%90%E3%83%83%E3%82%AF%E3%83%86%E3%82%B9%E3%83%88%E7%B5%90%E6%9E%9C%E3%81%AE%E8%A1%A8%E3%82%92%E8%B2%BC%E3%82%8A%E4%BB%98%E3%81%91%E3%81%BE%E3%81%99%E3%80%82%E3%83%9D%E3%83%BC%E3%83%88%E3%83%95%E3%82%A9%E3%83%AA%E3%82%AA%E3%83%9E%E3%83%8D%E3%83%BC%E3%82%B8%E3%83%A3%E3%83%BC%E3%81%A8%E3%81%97%E3%81%A6%E8%A7%A3%E9%87%88%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%EF%BC%9A%E3%82%B3%E3%82%B9%E3%83%88%E3%81%AB%E6%95%8F%E6%84%9F%E3%81%8B%E3%80%81%E9%81%8E%E5%AD%A6%E7%BF%92%E3%81%8B%E3%80%81%E7%B5%B1%E8%A8%88%E7%9A%84%E3%81%AB%E6%84%8F%E5%91%B3%E3%81%8C%E3%81%82%E3%82%8B%E3%81%8B%E3%80%81%E8%80%90%E3%81%88%E3%82%89%E3%82%8C%E3%82%8B%E3%81%8B%E3%80%81%E3%83%99%E3%83%B3%E3%83%81%E3%83%9E%E3%83%BC%E3%82%AF%E3%82%88%E3%82%8A%E8%89%AF%E3%81%84%E3%81%8B%E3%80%82%E6%9C%80%E5%BE%8C%E3%81%AB%201%20%E8%A1%8C%E3%81%A7%E7%B5%90%E8%AB%96%E3%82%92%E3%80%82%E8%B2%BC%E3%82%8A%E4%BB%98%E3%81%91%E3%82%8B%E3%81%BE%E3%81%A7%E5%BE%85%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../backtesting/metrics.md) · [简体中文](../../zh-CN/backtesting/metrics.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
