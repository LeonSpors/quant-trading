<sub>🌐 [English](../../backtesting/checklist.md) · [简体中文](../../zh-CN/backtesting/checklist.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../backtesting/checklist.md)が優先されます。

<sub>[バックテスト](README.md)</sub>

# ✅ バックテスト事前チェックリスト

自分のプロジェクトにコピーし、結果を信じる前に正直にチェックしてください。

### 仮説
- [ ] テストを実行する**前に**、アイデアとその経済的な理由を書いた
- [ ] 取引の相手が誰で、なぜ損を受け入れるのかを言える
- [ ] パラメータはきりのいい値・デフォルト値、または訓練データだけで選んだ

### データ
- [ ] 価格は株式分割と配当で調整済み
- [ ] ユニバースは当時時点のもの（上場廃止・消えた資産を含む）、またはバイアスを明記した
- [ ] ファンダメンタルやイベントは**公表**日から使っている
- [ ] 生データをプロットし、異常なティックや欠損を確認した
- [ ] すべての資産のタイムスタンプがそろっている（タイムゾーン、取引終了時刻）

### シミュレーション
- [ ] シグナルは過去のデータだけを使う（ローリング／拡大窓）
- [ ] 取引はシグナルの**次の**足で執行される
- [ ] すべての取引で手数料＋スプレッド＋スリッページを払う
- [ ] ショートは貸株料、レバレッジやパーペチュアルは資金調達コストを払う
- [ ] ポジションサイズは日々の出来高に対して現実的
- [ ] 指値は価格が突き抜けたときだけ約定する

### 評価
- [ ] コスト控除後**と**控除前の両方を報告している
- [ ] 手をつけていないホールドアウトがあり、1 回だけ見た
- [ ] t 統計量 ≥ 2（多くの派生案を試したなら ≥ 3）で、派生案の数を数えた
- [ ] 期間を分けても、近いパラメータでも結果が成り立つ（とがった山ではなく台地）
- [ ] ベータやファクターのエクスポージャーを確認し、「アルファ」がただの市場エクスポージャーではない
- [ ] 最大ドローダウンと水面下期間は、本当に耐えられるもの
- [ ] コストを 2 倍にしてもエッジが消えない
- [ ] 戦略がランダムデータ（`--synthetic`）で素晴らしく見え**ない**

### ペーパートレードの前に
- [ ] キルスイッチのルールを書いた（最大ドローダウン、1 日の最大損失、何が起きたら自分の誤りと認めるか）
- [ ] ポジションサイズのルールを決めた（[サイズのガイド](../risk/position-sizing.md)）
- [ ] GPT-6.3 Astra が証券会社に触れられるなら、ガードレールを導入した（[ガードレール](../astra/guardrails.md)）

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=ja%2Fbacktesting%2Fchecklist.md%20%E3%82%92%E8%AA%AD%E3%82%93%E3%81%A7%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%AC%A1%E3%81%AB%20code%2Fstrategies%2Fmomentum_cross_sectional.py%20%E3%82%92%E3%83%81%E3%82%A7%E3%83%83%E3%82%AF%E3%83%AA%E3%82%B9%E3%83%88%E3%81%AE%E5%90%84%E9%A0%85%E7%9B%AE%E3%81%A8%E7%85%A7%E3%82%89%E3%81%97%E5%90%88%E3%82%8F%E3%81%9B%E3%80%81%E5%90%88%E6%A0%BC%20%2F%20%E4%B8%8D%E5%90%88%E6%A0%BC%20%2F%20%E8%A9%B2%E5%BD%93%E3%81%AA%E3%81%97%E3%82%92%201%20%E8%A1%8C%E3%81%AE%E7%90%86%E7%94%B1%E4%BB%98%E3%81%8D%E3%81%A7%E7%A4%BA%E3%81%97%E3%80%81%E4%B8%8D%E5%90%88%E6%A0%BC%E3%81%AE%E9%A0%85%E7%9B%AE%E3%81%94%E3%81%A8%E3%81%AB%E5%85%B7%E4%BD%93%E7%9A%84%E3%81%AA%E3%82%B3%E3%83%BC%E3%83%89%E5%A4%89%E6%9B%B4%E3%82%92%E6%8F%90%E6%A1%88%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82&repo=MAXdeg0%2Fawesome-astra-trading)

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../backtesting/checklist.md) · [简体中文](../../zh-CN/backtesting/checklist.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
