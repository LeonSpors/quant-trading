<sub>🌐 [English](../../onchain/onchain-data.md) · [简体中文](../../zh-CN/onchain/onchain-data.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../onchain/onchain-data.md)が優先されます。

<sub>[オンチェーン・クオンツ](README.md)</sub>

# 🔎 オンチェーンデータ

ブロックチェーンは公開データベースです。すべての送金、スワップ、清算が記録されています。独自のデータソースですが、ネットで見かける「オンチェーン・アルファ」の多くは未検証の物語です。他のシグナルと同じように扱いましょう：仮説 → 正直なバックテスト。

## 測れるもの

| 分類 | 例 | よくある使い道 |
|---|---|---|
| フロー | 取引所への流入・流出、ステーブルコインの発行、ブリッジのフロー | 需給の圧力、リスクオン・リスクオフ |
| 保有者 | クジラのウォレット残高、保有の集中度、スマートマネーのウォレット | ポジショニング、混雑 |
| デリバティブ | 資金調達率、建玉、清算、ベーシス | レバレッジと混雑、キャリートレード |
| DeFi | TVL、DEX の出来高、レンディングの利用率、利回り | セクター・ローテーション、キャリー |
| 供給 | トークンのアンロック、ベスティング、発行 | 予測できる売り圧力 |
| ネットワーク | アクティブアドレス、手数料、トランザクション数 | 長期の価値評価の物語（証拠は弱い） |

## 証拠のチェック

- **ある程度の証拠 / 明確なメカニズム：**資金調達率とベーシス（キャリー）、清算の連鎖（短期）、トークンのアンロック（供給イベント）、ステーブルコインのフロー（流動性）。
- **弱い、または一貫しない：**「アクティブアドレスが価格を予測する」、多くのオンチェーン「バリュエーション比率」、1 頭のクジラの追跡。
- 必ず確認：データは**当時**手に入ったか（改訂なし）？ ラベル（例：「取引所のウォレット」）は**後から**付けられたものではないか？

## 無料のデータソース

- DEX・プールのデータ：[DexPaprika MCP](https://quants.md/mcps/dexpaprika-mcp/)（キー不要）
- 市場データ：[CoinGecko MCP](https://quants.md/mcps/coingecko-mcp/)（キー不要）
- クロスチェーンの分析：[Bitquery MCP](https://quants.md/mcps/bitquery-mcp/)
- パーペチュアルの履歴：[0xArchive MCP](https://quants.md/mcps/0xarchive-mcp/)
- 生のコントラクトの状態：[onchain-mcp](https://quants.md/mcps/onchain-mcp/)
- 暗号資産を含むクジラとスマートマネーの追跡：[hft.md/insider](https://hft.md/insider/)

詳しくは[データソース](../tools/data-sources.md#暗号資産とオンチェーン)へ。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%82%AA%E3%83%B3%E3%83%81%E3%82%A7%E3%83%BC%E3%83%B3%E3%81%AE%E3%82%B7%E3%82%B0%E3%83%8A%E3%83%AB%E3%82%92%201%20%E3%81%A4%E6%AD%A3%E7%9B%B4%E3%81%AB%E6%A4%9C%E8%A8%BC%E3%81%99%E3%82%8B%E3%81%AE%E3%82%92%E6%89%8B%E4%BC%9D%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%EF%BC%9A%E3%80%8C%E5%8F%96%E5%BC%95%E6%89%80%E3%81%B8%E3%81%AE%E5%A4%A7%E9%87%8F%E3%81%AE%E3%82%B9%E3%83%86%E3%83%BC%E3%83%96%E3%83%AB%E3%82%B3%E3%82%A4%E3%83%B3%E6%B5%81%E5%85%A5%E3%81%AF%E3%80%81%E4%BB%8A%E5%BE%8C%207%20%E6%97%A5%E9%96%93%E3%81%AE%20BTC%20%E3%81%AE%E3%83%AA%E3%82%BF%E3%83%BC%E3%83%B3%E3%81%8C%E9%AB%98%E3%81%84%E3%81%93%E3%81%A8%E3%82%92%E4%BA%88%E6%B8%AC%E3%81%99%E3%82%8B%E3%80%8D%E3%80%82%E7%A0%94%E7%A9%B6%E8%A8%88%E7%94%BB%EF%BC%88%E3%83%87%E3%83%BC%E3%82%BF%E3%82%BD%E3%83%BC%E3%82%B9%E3%80%81%E3%82%A6%E3%82%A9%E3%83%AC%E3%83%83%E3%83%88%E3%81%AE%E3%83%A9%E3%83%99%E3%83%AB%E3%81%AB%E3%82%88%E3%82%8B%E5%85%88%E8%AA%AD%E3%81%BF%E3%81%AE%E9%81%BF%E3%81%91%E6%96%B9%E3%80%81%E6%AD%A3%E7%A2%BA%E3%81%AA%E3%82%B7%E3%82%B0%E3%83%8A%E3%83%AB%E3%80%81%E6%A4%9C%E5%AE%9A%E3%80%81%E3%83%99%E3%83%BC%E3%82%B9%E3%83%A9%E3%82%A4%E3%83%B3%E3%80%81%E3%81%A9%E3%82%93%E3%81%AA%E7%B5%90%E6%9E%9C%E3%81%AA%E3%82%89%E5%8D%B4%E4%B8%8B%E3%81%99%E3%82%8B%E3%81%8B%EF%BC%89%E3%82%92%E6%9B%B8%E3%81%8D%E3%80%81Python%20%E3%81%AE%E9%AA%A8%E7%B5%84%E3%81%BF%E3%82%92%E7%A4%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../onchain/onchain-data.md) · [简体中文](../../zh-CN/onchain/onchain-data.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
