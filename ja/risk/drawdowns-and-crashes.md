<sub>🌐 [English](../../risk/drawdowns-and-crashes.md) · [简体中文](../../zh-CN/risk/drawdowns-and-crashes.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../risk/drawdowns-and-crashes.md)が優先されます。

<sub>[リスク](README.md)</sub>

# 📉 ドローダウンと暴落

## 損失の非対称性

| 損失 | 回復に必要な上昇 |
|---|---|
| −10% | +11% |
| −20% | +25% |
| −30% | +43% |
| −50% | +100% |
| −75% | +300% |
| −90% | +900% |

> 必要な上昇 = 1 / (1 − 損失) − 1。📘 [損失からの回復（3D）](https://hft.md/formulas/mental-math/loss-recovery/)

だからこそ、大きな利益をつかむことより、大きな損失を避けることの方が大切なのです。

## システマティック・トレーダーが知っておくべき暴落

| 年 | 出来事 | 教訓 |
|---|---|---|
| 1987 | ブラックマンデー、S&P が 1 日で −20% | ファットテールは現実。「ポートフォリオ・インシュアランス」が売りを増幅 |
| 1998 | LTCM の破綻 | レバレッジ＋混雑した収束トレード＋相関の急上昇 |
| 2007 | クオンツ・クエイク（8 月） | 混雑した統計的裁定のポジションが一斉にレバレッジを解消 |
| 2008 | 世界金融危機 | キャリートレードとボラティリティ売りが崩壊。相関 → 1 |
| 2009 | モメンタム・クラッシュ | 売られすぎた株が急反発し、ショート側が打撃 |
| 2010 | フラッシュ・クラッシュ | 流動性は数分で消えうる |
| 2018 | ボルマゲドン（2 月） | VIX ショート商品が 1 日で価値の大半を失った |
| 2020 | コロナ暴落 | 史上最速の弱気相場。債券でも流動性が逼迫 |
| 2022 | 株と債券の同時下落、暗号資産の崩壊（Terra、FTX） | 60/40 とリスクパリティが打撃。暗号資産のカウンターパーティリスク |

## プロはどう身を守るか

hft.md のガイド **[一流ファンドはどう暴落を乗り切るか](https://hft.md/crash/)** は、これを 5 つのレベルに分けています：生き残るためのサイズ、リスクを均衡させたポートフォリオ、トレンドフォローとボラティリティ・ターゲティング、オプションによるテールヘッジ、そしてそれらすべての組み合わせ。ライブのモデルと 1987 年以降のすべての暴落付きです。

このリポジトリでは：
- **バランス：**[リスクパリティ](../strategies/multi-asset/risk-parity.md)
- **適応：**[時系列モメンタム](../strategies/multi-asset/time-series-momentum.md)、[トレンドフィルター](../strategies/multi-asset/trend-filter-asset-allocation.md)、[ボラティリティ・ターゲティング](../strategies/multi-asset/volatility-targeting.md)
- **サイズ：**[ポジションサイズ](position-sizing.md)、[ケリー](kelly.md)

## 暴落の避難訓練

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E7%A7%81%E3%81%AE%E3%83%9D%E3%83%BC%E3%83%88%E3%83%95%E3%82%A9%E3%83%AA%E3%82%AA%E3%82%92%E3%82%B9%E3%83%88%E3%83%AC%E3%82%B9%E3%83%86%E3%82%B9%E3%83%88%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%83%9D%E3%82%B8%E3%82%B7%E3%83%A7%E3%83%B3%EF%BC%88%E3%83%86%E3%82%A3%E3%83%83%E3%82%AB%E3%83%BC%E3%80%81%E3%82%A6%E3%82%A7%E3%82%A4%E3%83%88%E3%80%81%E3%83%AD%E3%83%B3%E3%82%B0%2F%E3%82%B7%E3%83%A7%E3%83%BC%E3%83%88%EF%BC%89%E3%82%92%E8%B2%BC%E3%82%8A%E4%BB%98%E3%81%91%E3%81%BE%E3%81%99%E3%80%821987%20%E5%B9%B4%2010%20%E6%9C%88%E3%80%812007%20%E5%B9%B4%208%20%E6%9C%88%E3%81%AE%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%83%BB%E3%82%AF%E3%82%A8%E3%82%A4%E3%82%AF%E3%80%812008%20%E5%B9%B4%209%E3%80%9C10%20%E6%9C%88%E3%80%812018%20%E5%B9%B4%202%20%E6%9C%88%E3%81%AE%E3%83%9C%E3%83%AB%E3%83%9E%E3%82%B2%E3%83%89%E3%83%B3%E3%80%812020%20%E5%B9%B4%203%20%E6%9C%88%E3%81%AE%E3%82%B3%E3%83%AD%E3%83%8A%E3%80%812022%20%E5%B9%B4%E3%81%AE%E9%87%91%E5%88%A9%E3%82%B7%E3%83%A7%E3%83%83%E3%82%AF%E3%81%AE%E5%90%84%E3%82%B7%E3%83%8A%E3%83%AA%E3%82%AA%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%E3%80%81%E5%A6%A5%E5%BD%93%E3%81%AA%E4%BB%A3%E7%90%86%E3%81%AE%E5%80%A4%E5%8B%95%E3%81%8D%E3%81%A7%E6%90%8D%E7%9B%8A%E3%82%92%E6%8E%A8%E5%AE%9A%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E8%A1%A8%E3%80%81%E6%9C%80%E6%82%AA%E3%81%AE%E3%82%B7%E3%83%8A%E3%83%AA%E3%82%AA%E3%80%81%E6%9C%80%E6%82%AA%E3%81%AE%E6%90%8D%E5%A4%B1%E3%82%92%E6%B8%9B%E3%82%89%E3%81%99%E5%85%B7%E4%BD%93%E7%9A%84%E3%81%AA%E5%A4%89%E6%9B%B4%E3%82%92%203%20%E3%81%A4%E7%A4%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E8%B2%BC%E3%82%8A%E4%BB%98%E3%81%91%E3%82%8B%E3%81%BE%E3%81%A7%E5%BE%85%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../risk/drawdowns-and-crashes.md) · [简体中文](../../zh-CN/risk/drawdowns-and-crashes.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
