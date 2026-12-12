<sub>🌐 [English](../../onchain/defi-and-amms.md) · [简体中文](../../zh-CN/onchain/defi-and-amms.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../onchain/defi-and-amms.md)が優先されます。

<sub>[オンチェーン・クオンツ](README.md)</sub>

# 🔄 クオンツのための DeFi と AMM

## 定積型 AMM（x · y = k）

Uniswap v2 型のプールは 2 つのトークンを x と y だけ保有し、その積を一定に保ちます。価格は y / x です。トークン X を買うと X が減り Y が増えるので、価格はカーブに沿って動きます。大きな取引ほど価格を大きく動かします（**プライスインパクト**）。

**例：**100 ETH と 300,000 USDC のプール（k = 30,000,000、価格 3,000）。10 ETH を買うと：新しい x = 90、新しい y = 30,000,000 / 90 ≈ 333,333 → 支払いは約 33,333 USDC で、平均 **1 ETH あたり 3,333**。最初の価格より約 11% 高くなります（プール手数料を除く）。

## インパーマネント・ロス（LP はボラティリティの売り手）

流動性提供者は手数料を得ますが、価格が動くとトークンを単に保有していた場合に比べて損をします。プールが自動的に上がった方を売り、下がった方を買うからです。

価格の変化倍率を r とすると：**IL = 2√r / (1 + r) − 1**

| 価格変化 | インパーマネント・ロス |
|---|---|
| ±25%（r = 1.25） | −0.6% |
| 2 倍（r = 2） | −5.7% |
| 4 倍（r = 4） | −20% |

LP になることは、経済的には**オプションの売り**に似ています：安定した手数料収入と、大きな値動きでの損失。集中流動性型の AMM（Uniswap v3 型）は、手数料とこの実質的なボラティリティ売りのエクスポージャーの両方を大きくします。

📘 同じ数学のオプション版：[ガンマ](https://hft.md/formulas/options/gamma/) · [ガンマ・スキャルピング](https://hft.md/formulas/options/gamma-scalping/) · そして[ボラティリティ・リスクプレミアム](../strategies/options-volatility/volatility-risk-premium.md)

## MEV（最大抽出可能価値）

保留中のトランザクションはブロックに含まれる前に見えるため、ブロックビルダーやボットは並べ方によって利益を得られます：
- **裁定：**DEX の価格を CEX の価格にそろえる（有益で、市場を効率的にする）
- **サンドイッチ攻撃：**大きなスワップの直前に買い、直後に売る（被害者に損をさせる）
- **清算：**担保不足のローンをいち早く清算してボーナスを得る

身を守るには、厳しいスリッページ上限、プライベートなトランザクション中継、大きなスワップの分割を使いましょう。

## レンディング市場と資金調達率

DeFi の貸借金利やパーペチュアルの資金調達率は、金利キャリーの暗号資産版であり、[資金調達率戦略](../strategies/crypto/funding-rate-basis.md)の土台です。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%83%A9%E3%83%B3%E3%83%80%E3%83%A0%E3%81%AA%E4%BE%A1%E6%A0%BC%E3%83%91%E3%82%B9%E4%B8%8A%E3%81%A7%E3%80%81%E5%AE%9A%E7%A9%8D%E5%9E%8B%20AMM%20%E3%81%AE%E6%B5%81%E5%8B%95%E6%80%A7%E3%83%9D%E3%82%B8%E3%82%B7%E3%83%A7%E3%83%B3%E3%82%92%E3%82%B7%E3%83%9F%E3%83%A5%E3%83%AC%E3%83%BC%E3%82%B7%E3%83%A7%E3%83%B3%E3%81%99%E3%82%8B%20Python%20%E3%82%92%E6%9B%B8%E3%81%84%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%EF%BC%9A%E3%83%97%E3%83%BC%E3%83%AB%E3%81%AE%E6%AE%8B%E9%AB%98%E3%80%81%E3%82%B7%E3%83%9F%E3%83%A5%E3%83%AC%E3%83%BC%E3%82%B7%E3%83%A7%E3%83%B3%E3%81%97%E3%81%9F%E5%87%BA%E6%9D%A5%E9%AB%98%E3%81%AB%E5%AF%BE%E3%81%99%E3%82%8B%201%20%E5%9B%9E%200.3%25%20%E3%81%AE%E6%89%8B%E6%95%B0%E6%96%99%E5%8F%8E%E5%85%A5%E3%80%81%E4%BF%9D%E6%9C%89%E3%81%A8%E6%AF%94%E3%81%B9%E3%81%9F%E3%82%A4%E3%83%B3%E3%83%91%E3%83%BC%E3%83%9E%E3%83%8D%E3%83%B3%E3%83%88%E3%83%BB%E3%83%AD%E3%82%B9%E3%80%81%E7%B4%94%E6%90%8D%E7%9B%8A%E3%82%92%E8%BF%BD%E8%B7%A1%E3%81%97%E3%81%BE%E3%81%99%E3%80%82%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%E3%80%81%E6%B5%81%E5%8B%95%E6%80%A7%E6%8F%90%E4%BE%9B%E3%81%8C%E5%84%B2%E3%81%8B%E3%82%8B%E3%81%AE%E3%81%AF%E3%81%A9%E3%82%93%E3%81%AA%E3%81%A8%E3%81%8D%E3%81%8B%E3%80%81%E3%81%AA%E3%81%9C%E3%82%AA%E3%83%97%E3%82%B7%E3%83%A7%E3%83%B3%E3%81%AE%E5%A3%B2%E3%82%8A%E3%81%AB%E4%BC%BC%E3%81%A6%E3%81%84%E3%82%8B%E3%81%AE%E3%81%8B%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../onchain/defi-and-amms.md) · [简体中文](../../zh-CN/onchain/defi-and-amms.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
