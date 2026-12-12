<sub>🌐 [English](../CONTRIBUTING.md) · [简体中文](../zh-CN/CONTRIBUTING.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../CONTRIBUTING.md)が優先されます。

# 🙌 コントリビュートガイド

ここを GPT-6.3 Astra でトレーディングを学ぶための最高の無料の場所にする手助けをしてくれてありがとうございます。

## 手伝える方法

- **間違いを直す。**公式の誤り、リンク切れ、古いツール？PR か issue を作ってください。
- **戦略ページを追加する。**実在する公表済みの出典（論文、書籍、著名な実務家の記事）の引用が必須です。
- **`code/strategies/` に実行できる例を追加する。**`qtlib.py` を使い、`--synthetic` で動くこと。
- **リソースを提案する**（ライブラリ、データセット、コース）。[issue テンプレート](../.github/ISSUE_TEMPLATE/suggest-a-resource.md)を使ってください。
- **プロンプトを改善する。**より良い「GPT-6.3 Astra に聞く」プロンプトは大歓迎です。

## コンテンツのルール

1. **自分の言葉で。**論文、書籍、ブログ、他のリストの文章を貼り付けないでください。要約してリンクしましょう。
2. **すべての戦略に出典を**：著者、年、タイトル、ジャーナル。
3. **誠実な書き方。**すべての戦略ページに「どう失敗するか」のセクションが必要です。
4. **アフィリエイトや紹介リンクは禁止**、有料プロモーションも「保証されたリターン」も禁止。
5. **平易な言葉で。**賢い初心者に向けて書き、専門用語は定義するか[用語集](glossary.md)にリンクしてください。

## コードのルール

- シグナルは過去データのみを使い、取引は次の足で執行し、すべての取引にコストを課す。
- `--synthetic` でオフライン実行でき、共有の `qtlib.py` ヘルパーを使うこと。
- 強い理由がない限り、依存関係は `code/requirements.txt` の範囲に留める。

## GPT-6.3 Astra を使ってコントリビュートする

GPT-6.3 Astra でリポジトリを開き、次を試してください：*「CONTRIBUTING.md と strategies/equities/pairs-trading.md を読み、同じ構成で [戦略] の新しい戦略ページの草稿を書き、元の論文を引用して。」* PR を出す前に、事実と引用は必ず自分で確認してください。

## クレジット

コントリビューターはリリースノートと、[@MAXdeg0](https://x.com/MAXdeg0) による 𝕏 で感謝されます。

---

<div align="center">

**[🗺️ 学習マップ](learning-map/README.md)** · **[🏠 ホーム](../README.ja.md)** · **[📈 戦略](strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../CONTRIBUTING.md) · [简体中文](../zh-CN/CONTRIBUTING.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
