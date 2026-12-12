<sub>🌐 [English](../glossary.md) · [简体中文](../zh-CN/glossary.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../glossary.md)が優先されます。

# 📖 用語集

平易な言葉での定義です。英語の資料で探しやすいよう、見出し語は英語の原語を残しています。📘 のリンクは [hft.md](https://hft.md/formulas/) のインタラクティブな公式を開きます。

**ジャンプ：**[A–C](#ac) · [D–G](#dg) · [H–L](#hl) · [M–O](#mo) · [P–R](#pr) · [S–T](#st) · [U–Z](#uz)

## A–C

- **Adverse selection（逆選択）**：自分より多くを知っている相手と取引すること。マーケットメイクの主なコスト。
- **Alpha（アルファ）**：市場や既知のファクターへのエクスポージャーで説明できないリターン。「スキル」の部分。📘 [CAPM](https://hft.md/formulas/risk/capm/)
- **AMM（自動マーケットメイカー）**：数式（例：x·y = k）から価格を提示するスマートコントラクト。[DeFi と AMM](onchain/defi-and-amms.md)を参照。
- **Annualise（年率換算）**：年間の数値に変換すること：リターン × 252（日）、ボラティリティ × √252。暗号資産は 365 を使う。
- **Arbitrage（裁定取引）**：（理想的には）リスクなしで価格差から利益を得ること。本物の裁定は珍しく、すぐ消える。
- **ATR（アベレージ・トゥルー・レンジ）**：窓を含む典型的な 1 日の値幅。ストップやサイジングに使う。
- **Backtest（バックテスト）**：過去データで戦略をシミュレーションすること。[バックテスト](backtesting/README.md)を参照。
- **Backwardation（バックワーデーション）**：先物が現物より安い / 期先が期近より安い状態。[コモディティのキャリー](strategies/commodities/commodity-term-structure.md)を参照。
- **Basis（ベーシス）**：先物/無期限先物と現物の価格差。
- **Basis point（ベーシスポイント、bp）**：0.01%。10 bp = 0.1%。
- **Bayes' theorem（ベイズの定理）**：証拠によって信念を更新する方法。📘 [ベイズ](https://hft.md/formulas/probability/bayes-theorem/)
- **Beta（ベータ）**：資産が市場とどれだけ連動するか。📘 [Beta](https://hft.md/formulas/risk/beta/)
- **Bid / ask（買気配 / 売気配）**：買い手が払う最高価格 / 売り手が受け入れる最低価格。📘 [スプレッド](https://hft.md/formulas/market-making/bid-ask-spread/)
- **Black–Scholes（ブラック–ショールズ）**：定番のオプション価格モデル。📘 [コール](https://hft.md/formulas/options/black-scholes-call/)
- **Calmar ratio（カルマー・レシオ）**：年率リターン ÷ 最大ドローダウンの大きさ。
- **Carry（キャリー）**：価格が変わらなかった場合に得られるリターン（金利差、ロールイールド、資金調達率）。[為替キャリー](strategies/currencies/fx-carry.md)を参照。
- **Cointegration（共和分）**：別々に動いても長期的には結びついている 2 つの価格。[ペアトレード](strategies/equities/pairs-trading.md)の基礎。
- **Contango（コンタンゴ）**：先物が現物より高い / 期先が期近より高い状態。ロールする買い手には不利。
- **Correlation（相関）**：−1 から +1 で連動度を測る指標。📘 [相関](https://hft.md/formulas/probability/correlation/)
- **Cross-sectional（クロスセクション）**：同じ時点で多くの資産を比較すること（順位付けして選ぶ）。時系列の反対。
- **CTA**：商品投資顧問。通常はトレンドフォロー型の先物ファンド。

## D–G

- **Data snooping（データスヌーピング）**：同じデータで多くのアイデアを試しすぎてパターンを「見つけて」しまうこと。[落とし穴](backtesting/pitfalls.md#5-データスヌーピング--p-ハッキング)を参照。
- **Delta（デルタ）**：原資産が 1 ドル動いたときのオプション価格の変化。📘 [Delta](https://hft.md/formulas/options/delta/)
- **Diversification（分散）**：完全には相関しない賭けを組み合わせてリスクを下げること。📘 [分散](https://hft.md/formulas/risk/diversification/)
- **Drawdown（ドローダウン）**：直前のピークからの下落。📘 [最大ドローダウン](https://hft.md/formulas/risk/max-drawdown/)
- **Edge（エッジ）**：コスト控除後の、再現可能なプラスの期待値。
- **Expectancy（期待利益）**：1 取引あたりの平均利益 = 勝率 × 平均利益 − 負け率 × 平均損失。📘 [損益分岐勝率](https://hft.md/formulas/mental-math/breakeven-win-rate/)
- **Expected shortfall（期待ショートフォール、CVaR）**：最悪 x% のケースでの平均損失。📘 [ES](https://hft.md/formulas/risk/expected-shortfall/)
- **Expected value（期待値）**：長期的な平均結果。📘 [EV](https://hft.md/formulas/probability/expected-value/)
- **EWMA（指数加重移動平均）**：最近のデータほど重く数える。📘 [EWMA ボラティリティ](https://hft.md/formulas/time-series/ewma-volatility/)
- **Factor（ファクター）**：多くの資産のリターンに共通する要因（市場、バリュー、モメンタム、サイズなど）。
- **Fat tails（ファットテール）**：極端な変動が正規分布の予測より頻繁に起こること。
- **Funding rate（資金調達率）**：無期限先物でロングとショートの間で定期的に支払われる金額。[資金調達率ベーシス](strategies/crypto/funding-rate-basis.md)を参照。
- **Gamma（ガンマ）**：デルタが変化する速さ。📘 [Gamma](https://hft.md/formulas/options/gamma/)
- **GARCH**：ボラティリティが直近のショックと過去のボラティリティに依存するモデル。📘 [GARCH](https://hft.md/formulas/time-series/garch/)
- **Gross / net（グロス / ネット）**：コスト控除前 / 控除後。

## H–L

- **Half-life（半減期）**：平均回帰する乖離が半分閉じるまでの時間。📘 [半減期](https://hft.md/formulas/time-series/mean-reversion-half-life/)
- **Hedge ratio（ヘッジ比率）**：リスクを中立化するために A 1 単位あたり B を何単位ショートするか。
- **HFT（高頻度取引）**：ポジションをミリ秒から数分保有する戦略。📘 [レッスン 21](https://hft.md/learn/hft/)
- **Hit rate（勝率）**：勝ちトレードの割合。損益比なしでは無意味。
- **Hold-out（アウトオブサンプル）**：取り置いて戦略の設計に使わないデータ。
- **Impermanent loss（インパーマネントロス）**：価格が動いたときの、AMM の流動性提供者の保有比での損失。
- **Implementation shortfall（インプリメンテーション・ショートフォール）**：意思決定時の価格と実際の約定価格の差。📘 [IS](https://hft.md/formulas/market-making/implementation-shortfall/)
- **Implied volatility（インプライド・ボラティリティ）**：オプションモデルを市場価格に一致させるボラティリティ。📘 [IV](https://hft.md/formulas/options/implied-volatility/)
- **Kelly criterion（ケリー基準）**：成長率を最大化する賭けのサイズ。[ケリー](risk/kelly.md)を参照。📘 [Kelly](https://hft.md/formulas/risk/kelly-criterion/)
- **Leverage（レバレッジ）**：資本より大きなエクスポージャー。
- **Limit order / market order（指値注文 / 成行注文）**：自分の価格かそれより良い価格でのみ約定 / 今すぐ最良の価格で約定。
- **Liquidation（強制清算）**：証拠金が尽きたときにレバレッジポジションが強制的に決済されること。暗号資産の無期限先物では自動で起こる。
- **Liquidity（流動性）**：価格を動かさずに大きな量を取引できるかどうか。
- **Log return（対数リターン）**：ln(Pₜ/Pₜ₋₁)。時間方向に足し合わせられる。📘 [リターン](https://hft.md/formulas/time-series/simple-vs-log-returns/)
- **Look-ahead bias（先読みバイアス）**：当時は手に入らなかった情報を使うこと。[落とし穴](backtesting/pitfalls.md#1-先読みバイアス)を参照。

## M–O

- **Market impact（マーケットインパクト）**：自分の取引が価格をどれだけ動かすか。📘 [平方根インパクト](https://hft.md/formulas/market-making/square-root-impact/)
- **Market making（マーケットメイク）**：買いと売りの両方の気配を出してスプレッドを稼ぐこと。[マーケットメイク](strategies/market-microstructure/market-making.md)を参照。
- **Mean reversion（平均回帰）**：ある量が平均に戻ろうとする傾向。
- **MEV（最大抽出可能価値）**：ブロックチェーンの取引の順序付けから得る利益。[DeFi と AMM](onchain/defi-and-amms.md#mev最大抽出可能価値)を参照。
- **Microprice（マイクロプライス）**：板の不均衡で調整した仲値。📘 [Microprice](https://hft.md/formulas/market-making/microprice/)
- **Momentum（モメンタム）**：最近の勝ち組が勝ち続ける傾向。[モメンタム](strategies/equities/cross-sectional-momentum.md)を参照。
- **Order book（板）**：待機中のすべての買い・売り指値注文の一覧。
- **Overfitting（過学習）**：ノイズに当てはまってしまったモデル。📘 [バイアス–バリアンス](https://hft.md/formulas/regression/bias-variance/)

## P–R

- **Paper trading（ペーパートレード）**：実データ上で仮想資金を使って取引すること。
- **PCA（主成分分析）**：連動の大部分を説明する少数のファクターを見つける。📘 [PCA](https://hft.md/formulas/regression/pca/)
- **Perpetual swap（無期限先物、パーペチュアル）**：満期のない先物契約。資金調達の支払いで現物近くに保たれる。
- **Point-in-time data（ポイント・イン・タイムデータ）**：過去の各日付で実際に知られていたとおりのデータ。
- **Position sizing（ポジションサイジング）**：どれだけ取引するかを決めること。[サイジング](risk/position-sizing.md)を参照。📘 [ポジションサイジング](https://hft.md/formulas/risk/position-sizing/)
- **p-value（p 値）**：本当の効果がない場合に、少なくともこれほど極端な結果が出る確率。📘 [p 値](https://hft.md/formulas/statistics/p-value/)
- **R-multiple（R 倍数）**：取引の損益をリスクにさらした金額で割ったもの（1R = 当初リスク）。
- **Rebalance（リバランス）**：ウェイトを目標に戻すこと。
- **Regime（レジーム）**：安定した振る舞いをする市場環境（例：低金利、高インフレ）。
- **Risk of ruin（破産確率）**：続けられなくなるほど負ける確率。📘 [破産確率](https://hft.md/formulas/risk/risk-of-ruin/)
- **Risk parity（リスクパリティ）**：各資産のリスク寄与が等しくなるように加重すること。[リスクパリティ](strategies/multi-asset/risk-parity.md)を参照。
- **Risk premium（リスクプレミアム）**：他人が避けたいリスクを負うことによる追加の期待リターン。

## S–T

- **Sharpe ratio（シャープレシオ）**：ボラティリティ 1 単位あたりのリターン。📘 [Sharpe](https://hft.md/formulas/risk/sharpe-ratio/)
- **Skewness（歪度）**：リターンの非対称性。負の歪度 = まれな大損失。
- **Slippage（スリッページ）**：想定した約定価格と実際の約定価格の差。
- **Sortino ratio（ソルティノレシオ）**：シャープに似ているが下方ボラティリティのみを罰する。📘 [Sortino](https://hft.md/formulas/risk/sortino-ratio/)
- **Spread（スプレッド）**：売気配 − 買気配。または関連する 2 資産間の価格差。
- **Stationarity（定常性）**：統計的性質が時間とともに変わらないこと。
- **Stat arb（統計的裁定）**：共通ファクターをヘッジした、多数の小さな平均回帰の賭け。
- **Survivorship bias（サバイバーシップ・バイアス）**：生き残った資産だけでテストすること。[落とし穴](backtesting/pitfalls.md#2-生存者バイアス)を参照。
- **t-statistic（t 値）**：推定値 ÷ その標準誤差。戦略では ≈ シャープ × √年数。📘 [t 値](https://hft.md/formulas/statistics/t-statistic/)
- **Theta（シータ）**：時間が 1 日経つごとに失われるオプションの価値。📘 [Theta](https://hft.md/formulas/options/theta/)
- **Time-series momentum（時系列モメンタム）**：資産自身の過去リターンが将来リターンを予測すること。[TSMOM](strategies/multi-asset/time-series-momentum.md)を参照。
- **Turnover（回転率）**：1 期間あたりにポートフォリオのどれだけを取引するか。コストを左右する。

## U–Z

- **Universe（ユニバース）**：戦略が取引できる資産の集合。
- **VaR（バリュー・アット・リスク）**：x% の信頼度で超えない損失。📘 [VaR](https://hft.md/formulas/risk/value-at-risk/)
- **Vega（ベガ）**：インプライド・ボラティリティに対するオプション価格の感応度。📘 [Vega](https://hft.md/formulas/options/vega/)
- **Volatility（ボラティリティ）**：リターンの標準偏差。標準的なリスク尺度。📘 [ボラティリティ・スケーリング](https://hft.md/formulas/time-series/volatility-scaling/)
- **Volatility targeting（ボラティリティ・ターゲティング）**：リスクを一定に保つようにエクスポージャーを調整すること。[ボラティリティ・ターゲティング](strategies/multi-asset/volatility-targeting.md)を参照。
- **VWAP（出来高加重平均価格）**：ベンチマークであり、執行アルゴリズムでもある。📘 [VWAP](https://hft.md/formulas/market-making/vwap/)
- **Walk-forward（ウォークフォワード）**：過去データで最適化し、次の未知の期間でテストすることを繰り返す。
- **Z-score（Z スコア）**：値が平均から標準偏差いくつ分離れているか。📘 [Z スコア](https://hft.md/formulas/distributions/z-score/)

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%83%88%E3%83%AC%E3%83%BC%E3%83%87%E3%82%A3%E3%83%B3%E3%82%B0%E3%81%AE%E7%94%A8%E8%AA%9E%E3%81%A7%E3%82%AF%E3%82%A4%E3%82%BA%E3%82%92%E5%87%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%8210%20%E5%80%8B%E3%81%AE%E7%94%A8%E8%AA%9E%EF%BC%88%E3%82%B7%E3%83%A3%E3%83%BC%E3%83%97%E3%83%AC%E3%82%B7%E3%82%AA%E3%80%81%E3%83%89%E3%83%AD%E3%83%BC%E3%83%80%E3%82%A6%E3%83%B3%E3%80%81%E3%82%A2%E3%83%AB%E3%83%95%E3%82%A1%E3%80%81%E3%83%99%E3%83%BC%E3%82%BF%E3%80%81%E3%82%B3%E3%83%B3%E3%82%BF%E3%83%B3%E3%82%B4%E3%80%81%E8%B3%87%E9%87%91%E8%AA%BF%E9%81%94%E7%8E%87%E3%80%81%E5%85%88%E8%AA%AD%E3%81%BF%E3%83%90%E3%82%A4%E3%82%A2%E3%82%B9%E3%80%81%E3%82%B1%E3%83%AA%E3%83%BC%E5%9F%BA%E6%BA%96%E3%80%81%E3%82%A4%E3%83%B3%E3%83%97%E3%83%A9%E3%82%A4%E3%83%89%E3%83%BB%E3%83%9C%E3%83%A9%E3%83%86%E3%82%A3%E3%83%AA%E3%83%86%E3%82%A3%E3%80%81%E5%9B%9E%E8%BB%A2%E7%8E%87%EF%BC%89%E3%82%92%E9%81%B8%E3%81%B3%E3%80%811%20%E3%81%A4%E3%81%9A%E3%81%A4%E8%87%AA%E5%88%86%E3%81%AE%E8%A8%80%E8%91%89%E3%81%A7%E5%AE%9A%E7%BE%A9%E3%81%95%E3%81%9B%E3%81%A6%E3%81%8B%E3%82%89%E3%80%81%E7%A7%81%E3%81%AE%E5%AE%9A%E7%BE%A9%E3%82%92%E8%A8%82%E6%AD%A3%E3%81%97%E3%80%81%E3%82%88%E3%82%8A%E6%AD%A3%E7%A2%BA%E3%81%AB%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](learning-map/README.md)** · **[🏠 ホーム](../README.ja.md)** · **[📈 戦略](strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../glossary.md) · [简体中文](../zh-CN/glossary.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
