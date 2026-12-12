<sub>🌐 [English](../../astra/getting-started.md) · [简体中文](../../zh-CN/astra/getting-started.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../astra/getting-started.md)が優先されます。

<sub>[トレードのための GPT-6.3 Astra](README.md)</sub>

# 🚀 トレードのための GPT-6.3 Astra 入門

## ChatGPT と Codex での GPT-6.3 Astra

| | **ChatGPT**（chatgpt.com、デスクトップ、モバイル） | **Codex**（OpenAI のコーディングエージェント） |
|---|---|---|
| 向いていること | 学習、解説、計画、手早い分析 | プロジェクトの中でコードを書いて実行 |
| ファイルの読み込み | 添付したアップロード | リポジトリ全体 |
| コードの実行 | 分析用のサンドボックスで | あなたのマシンやクラウド環境で、許可を得て |
| ツールとの接続 | コネクター | MCP サーバー、AGENTS.md のルール、代わりに実行してくれるスクリプト |
| このリポジトリでは | **Ask GPT-6.3 Astra** ボタン | **Open in Astra** ボタン＋ `.astra/commands/` の既製プロンプト |

## ステップ 1：GPT-6.3 Astra と学ぶ（2 分）

このリポジトリのどれかの **Ask GPT-6.3 Astra** ボタンを押します。プロンプト入力済みの新しいチャットが開きます。読んで、自分の状況に合わせて書き換え、送信します。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E3%81%82%E3%81%AA%E3%81%9F%E3%81%AF%E7%A7%81%E3%81%AE%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%81%AE%E5%AE%B6%E5%BA%AD%E6%95%99%E5%B8%AB%E3%81%A7%E3%81%99%E3%80%82%E4%BD%95%E3%81%8B%E3%82%92%E6%95%99%E3%81%88%E3%82%8B%E5%89%8D%E3%81%AB%E3%80%81%E7%A7%81%E3%81%AE%E7%B5%8C%E6%AD%B4%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%203%20%E3%81%A4%E3%81%AE%E8%B3%AA%E5%95%8F%E3%82%92%201%20%E3%81%A4%E3%81%9A%E3%81%A4%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%E3%80%81%E7%A7%81%E3%81%8C%E4%B8%80%E7%95%AA%E9%96%A2%E5%BF%83%E3%81%AE%E3%81%82%E3%82%8B%E5%B8%82%E5%A0%B4%E3%81%AE%E4%BE%8B%E3%81%A7%E3%82%B7%E3%82%B9%E3%83%86%E3%83%9E%E3%83%86%E3%82%A3%E3%83%83%E3%82%AF%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%81%A8%E3%81%AF%E4%BD%95%E3%81%8B%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E6%9C%80%E5%BE%8C%E3%81%AB%205%20%E5%95%8F%E3%81%AE%E3%82%AF%E3%82%A4%E3%82%BA%E3%82%92%E5%87%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

## ステップ 2：GPT-6.3 Astra をインストール

**[GPT-6.3 Astra の公式ドキュメント](https://openai.com/codex)**に従ってください（インストール方法、要件、認証は変わることがあるので、必ず公式ページを使ってください）。GPT-6.3 Astra は Web 版や GPT-6.3 Astra デスクトップアプリでも使えます。

## ステップ 3：このリポジトリを開く

```bash
git clone https://github.com/maxdeg0/awesome-astra-trading
cd awesome-astra-trading
pip install -r code/requirements.txt
codex
```

次に「AGENTS.md を読んで、`.astra/commands/learn.md` の家庭教師フローを実行して」と伝えます。GPT-6.3 Astra は [AGENTS.md](../../AGENTS.md) を読みます。そこには、あなたの家庭教師として振る舞い、正直なバックテストのルールに従うよう書かれています。

セットアップを飛ばしてクラウドを使うこともできます：

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=AGENTS.md%E3%80%81README.ja.md%E3%80%81ja%2Flearning-map%2FREADME.md%20%E3%82%92%E8%AA%AD%E3%82%93%E3%81%A7%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E7%A7%81%E3%81%AE%E5%AE%B6%E5%BA%AD%E6%95%99%E5%B8%AB%E3%81%A8%E3%81%97%E3%81%A6%20%2Flearn%20%E3%81%AE%E6%B5%81%E3%82%8C%E3%82%92%E5%AE%9F%E8%A1%8C%E3%81%97%E3%80%81%E3%83%AC%E3%83%99%E3%83%AB%E3%82%92%201%20%E3%81%A4%E3%81%9A%E3%81%A4%E8%B3%AA%E5%95%8F%E3%81%97%E3%81%A6%E3%81%8B%E3%82%89%E3%80%81%E4%B8%80%E7%B7%92%E3%81%AB%E3%82%B9%E3%83%86%E3%83%BC%E3%82%B8%201%20%E3%82%92%E5%A7%8B%E3%82%81%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82&repo=MAXdeg0%2Fawesome-astra-trading)

## ステップ 4：自分のリサーチプロジェクトを始める

1. 戦略リサーチ用の新しいフォルダを作る。
2. **[AGENTS.md テンプレート](templates/AGENTS.md)**をそこにコピーする。GPT-6.3 Astra が従うリサーチのルール（先読みなし、コスト、ホールドアウト、ペーパーのみ）が設定されています。
3. `code/qtlib.py` をコピーするか、GPT-6.3 Astra に自分用のエンジンを作ってもらう。
4. 証券会社に接続する**前に**ガードレールを追加：[ガードレール](guardrails.md)。
5. データツールを追加：[MCP サーバー](mcp-skills-agents.md)。

## ステップ 5：ワークフローを使う

[リサーチワークフロー](workflows.md)に従いましょう：アイデア → 仕様 → バックテスト → ウォークフォワード → 懐疑レビュー → ペーパー。

## 大きな差が出るコツ

- **まず計画を求める。**「コードを書く前に計画を書いて、私の OK を待って」
- **自分で検証させる。**「スクリプトを書いて」ではなく「スクリプトを実行して出力を見せて」
- **反対意見を求める。**「この戦略が機能しない最も強い理由は？」
- **仕様ファイルを残す。**ルールが GPT-6.3 Astra の読み返せるファイルにあると、出来が良くなります。

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../astra/getting-started.md) · [简体中文](../../zh-CN/astra/getting-started.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
