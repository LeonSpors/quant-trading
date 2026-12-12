<sub>🌐 [English](../../foundations/machine-learning.md) · [简体中文](../../zh-CN/foundations/machine-learning.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../foundations/machine-learning.md)が優先されます。

<sub>[基礎](README.md)</sub>

# 🤖 トレーダーのための機械学習（自分を騙さずに）

金融における機械学習は強力で、同時に危険です。市場はノイズが多く、データは限られ、未来は過去と同じではありません。必要なスキルは凝ったモデルではなく**検証**です。

---

## 根本的な問題：シグナル対ノイズ

画像認識ではシグナルが強いですが、リターンでは予測可能な部分はごくわずかです（R² 1% でも価値があることがあります）。柔軟なモデルは喜んでノイズを暗記します。

## バイアスとバリアンスのトレードオフ

- **高バイアス：**単純すぎて本当の構造を見逃す（過小適合）。
- **高バリアンス：**柔軟すぎてノイズに当てはまる（過学習）。
- 金融ではたいていバリアンスの方が致命的なので、単純で正則化されたモデルを好みましょう。

📘 [レッスン 08 · 最小二乗法と kNN](https://hft.md/learn/least-squares-vs-knn/) · [レッスン 09 · バイアスとバリアンス](https://hft.md/learn/bias-variance/)

## 正則化

Ridge（L2）は係数をゼロに向けて縮め、Lasso（L1）は多くの係数をちょうどゼロにします（特徴選択）。どちらも少しのバイアスと引き換えに、バリアンスを大きく減らします。

📘 [レッスン 11 · Ridge と Lasso](https://hft.md/learn/regularization/) · [Ridge](https://hft.md/formulas/regression/ridge/) · [Lasso](https://hft.md/formulas/regression/lasso/)

## PCA

相関した多数の系列の変動の大部分を説明する、少数の方向を見つけます（例：数百銘柄の背後にある「市場」「セクター」「金利」ファクター）。[統計的裁定](../strategies/equities/pca-statistical-arbitrage.md)、イールドカーブのモデル化、リスクモデルで使われます。

📘 [レッスン 12 · PCA（3D）](https://hft.md/learn/pca/)

## 正しい検証方法

| ❌ 間違い | ✅ 正しい |
|---|---|
| 時系列にランダムな K 分割交差検証 | **ウォークフォワード**、または**パージング＋エンバーゴ**付きの交差検証 |
| 未来のデータで作った特徴量（全期間の Z スコア） | 拡大窓・ローリング窓のみ |
| テストセットでチューニングし、それを報告 | 訓練 / 検証 / 手をつけていないテストを分ける |
| 訓練とテストでラベルが重なる | 重なるサンプルをパージ＋エンバーゴ |
| 正解率を報告 | **コスト控除後**の損益、シャープ、回転率を報告 |


[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%A9%9F%E6%A2%B0%E5%AD%A6%E7%BF%92%E3%81%AE%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%83%A2%E3%83%87%E3%83%AB%E3%81%AE%E3%82%A6%E3%82%A9%E3%83%BC%E3%82%AF%E3%83%95%E3%82%A9%E3%83%AF%E3%83%BC%E3%83%89%E6%A4%9C%E8%A8%BC%E3%81%A8%E3%80%81%E3%83%91%E3%83%BC%E3%82%B8%E4%BB%98%E3%81%8D%20K%20%E5%88%86%E5%89%B2%E4%BA%A4%E5%B7%AE%E6%A4%9C%E8%A8%BC%E3%82%92%E6%95%99%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%83%A9%E3%83%B3%E3%83%80%E3%83%A0%E3%81%AA%20K%20%E5%88%86%E5%89%B2%E3%81%8C%E6%99%82%E7%B3%BB%E5%88%97%E3%81%A7%E6%83%85%E5%A0%B1%E3%82%92%E6%BC%8F%E3%82%89%E3%81%99%E7%90%86%E7%94%B1%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%815%20%E3%81%A4%E3%81%AE%E3%83%A9%E3%82%B0%E7%89%B9%E5%BE%B4%E9%87%8F%E3%81%8B%E3%82%89%E7%BF%8C%E9%80%B1%E3%81%AE%E3%83%AA%E3%82%BF%E3%83%BC%E3%83%B3%E3%82%92%E4%BA%88%E6%B8%AC%E3%81%99%E3%82%8B%E3%83%AA%E3%83%83%E3%82%B8%E5%9B%9E%E5%B8%B0%E3%82%92%E3%82%A6%E3%82%A9%E3%83%BC%E3%82%AF%E3%83%95%E3%82%A9%E3%83%AF%E3%83%BC%E3%83%89%E3%81%A7%E8%A9%95%E4%BE%A1%E3%81%97%E3%80%8110bps%20%E3%81%AE%E3%82%B3%E3%82%B9%E3%83%88%E6%8E%A7%E9%99%A4%E5%BE%8C%E3%81%AE%E3%82%B5%E3%83%B3%E3%83%97%E3%83%AB%E5%A4%96%E3%82%B7%E3%83%A3%E3%83%BC%E3%83%97%E3%82%92%E5%A0%B1%E5%91%8A%E3%81%99%E3%82%8B%20Python%EF%BC%88scikit-learn%20%2B%20pandas%EF%BC%89%E3%82%92%E6%9B%B8%E3%81%84%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

## まともな機械学習リサーチの流れ

1. 機械学習を使わない**ベースライン**から始める（例：単純なモメンタムのルール）。
2. 特徴量は 1 種類ずつ追加。どれにも経済的な理由が必要です。
3. まずは正則化した線形モデル。線形が明らかに機能するときだけ、木やブースティングを試す。
4. ウォークフォワード、コスト控除後で、ベースラインと比較。機械学習がサンプル外でベースラインに勝てないなら、ベースラインを使い続ける。

## さらに読む

- López de Prado『Advances in Financial Machine Learning』（Wiley、2018）
- Jansen『Machine Learning for Algorithmic Trading』（Packt、第 2 版 2020）
- そのほかは[書籍](../learn/books.md)と [hft.md のクオンツ本棚](https://hft.md/quant-books/)で

---

**次へ：**[🎢 オプションの数学 →](options-math.md)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../foundations/machine-learning.md) · [简体中文](../../zh-CN/foundations/machine-learning.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
