<sub>🌐 [English](../../backtesting/README.md) · [简体中文](../../zh-CN/backtesting/README.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../backtesting/README.md)が優先されます。

# 🧯 自分を騙さないバックテスト

バックテストは「もし過去にやっていたらどうなったか」のシミュレーションです。クオンツトレードで最も役に立ち、最も危険な道具です。速く安く使えるから役に立ち、見た目は素晴らしくても何の意味もない結果を簡単に作れてしまうから危険なのです。

| ページ | 学べること |
|---|---|
| [⚠️ 12 の落とし穴](pitfalls.md) | バックテストが嘘をつくよくある手口と、それぞれの対策 |
| [📏 本当に重要な指標](metrics.md) | シャープ、ドローダウン、回転率、t 統計量、そして無視してよいもの |
| [✅ 事前チェックリスト](checklist.md) | 結果を信じる前の 25 項目のチェック |

## 3 つの黄金律

1. **当時手に入った情報だけを使う。***t* 日のシグナルは *t+1* 日に取引。ファンダメンタルは公表日から使う。指数の構成銘柄は*当時*のもの。
2. **現実的なコストを払う。**手数料、スプレッド、スリッページ、貸株料、資金調達コスト。コストの見積もりを 2 倍にしてエッジが消えるなら、エッジはありません。
3. **手をつけていないデータで 1 回だけテストする。**ホールドアウトを残し、戦略が最終版になったときにだけ見る。

[`code/`](../code/README.md) の 13 本のスクリプトは、デフォルトでこれらのルールに従っています：次の足で約定、すべての取引にコスト、全期間**と**手をつけていない最後の 30% のホールドアウトの統計を表示。

## 懐疑役としての GPT-6.3 Astra

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%83%95%E3%82%A1%E3%83%B3%E3%83%89%E3%81%AE%E3%83%AA%E3%82%B9%E3%82%AF%E8%B2%AC%E4%BB%BB%E8%80%85%E3%81%A8%E3%81%97%E3%81%A6%E3%80%81%E6%96%B0%E4%BA%BA%E3%81%AE%E3%83%90%E3%83%83%E3%82%AF%E3%83%86%E3%82%B9%E3%83%88%E3%82%92%E3%83%AC%E3%83%93%E3%83%A5%E3%83%BC%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%82%B3%E3%83%BC%E3%83%89%E3%81%A8%E7%B5%90%E6%9E%9C%E3%82%92%E8%B2%BC%E3%82%8A%E4%BB%98%E3%81%91%E3%81%BE%E3%81%99%E3%80%82%E5%85%88%E8%AA%AD%E3%81%BF%E3%83%90%E3%82%A4%E3%82%A2%E3%82%B9%E3%80%81%E7%94%9F%E5%AD%98%E8%80%85%E3%83%90%E3%82%A4%E3%82%A2%E3%82%B9%E3%80%81%E9%9D%9E%E7%8F%BE%E5%AE%9F%E7%9A%84%E3%81%AA%E7%B4%84%E5%AE%9A%E3%80%81%E3%82%B3%E3%82%B9%E3%83%88%E3%81%AE%E6%AC%A0%E8%90%BD%E3%82%84%E9%81%8E%E5%B0%8F%E8%A9%95%E4%BE%A1%E3%80%81%E3%83%87%E3%83%BC%E3%82%BF%E3%82%B9%E3%83%8C%E3%83%BC%E3%83%94%E3%83%B3%E3%82%B0%EF%BC%88%E3%81%84%E3%81%8F%E3%81%A4%E3%81%AE%E6%B4%BE%E7%94%9F%E6%A1%88%E3%82%92%E8%A9%A6%E3%81%97%E3%81%9F%E3%81%8B%EF%BC%9F%EF%BC%89%E3%80%81%E7%9F%AD%E3%81%99%E3%81%8E%E3%82%8B%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AB%E3%80%81%E3%83%AC%E3%82%B8%E3%83%BC%E3%83%A0%E4%BE%9D%E5%AD%98%E3%80%81%E3%82%AD%E3%83%A3%E3%83%91%E3%82%B7%E3%83%86%E3%82%A3%E3%82%92%E7%A2%BA%E8%AA%8D%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E7%B5%90%E8%AB%96%EF%BC%88%E5%90%88%E6%A0%BC%20%2F%20%E8%A6%81%E4%BF%AE%E6%AD%A3%20%2F%20%E5%8D%B4%E4%B8%8B%EF%BC%89%E3%81%A8%E3%80%81%E6%AC%A1%E3%81%AB%E8%A1%8C%E3%81%86%E3%81%B9%E3%81%8D%E6%9C%80%E3%82%82%E9%87%8D%E8%A6%81%E3%81%AA%203%20%E3%81%A4%E3%81%AE%E3%83%86%E3%82%B9%E3%83%88%E3%82%92%E7%A4%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E8%B2%BC%E3%82%8A%E4%BB%98%E3%81%91%E3%82%8B%E3%81%BE%E3%81%A7%E5%BE%85%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)


組み合わせ方は [GPT-6.3 Astra のワークフロー](../astra/workflows.md)をご覧ください。

## 背景にある統計を学ぶ

- [トレーダーのための統計](../foundations/statistics.md)：t 統計量、信頼区間、多重検定
- hft.md：[レッスン 07 · 信頼区間](https://hft.md/learn/confidence-intervals/) · [レッスン 09 · バイアスとバリアンス](https://hft.md/learn/bias-variance/) · [シャープレシオ](https://hft.md/formulas/risk/sharpe-ratio/) · [最大ドローダウン](https://hft.md/formulas/risk/max-drawdown/)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../backtesting/README.md) · [简体中文](../../zh-CN/backtesting/README.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
