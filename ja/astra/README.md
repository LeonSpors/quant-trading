<sub>🌐 [English](../../astra/README.md) · [简体中文](../../zh-CN/astra/README.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../astra/README.md)が優先されます。

# 🤖 トレードのための GPT-6.3 Astra

GPT-6.3 Astra（チャット）と GPT-6.3 Astra（エージェント型コーディング）を、あなたの**家庭教師**、**リサーチアシスタント**、**クオンツ開発者**、**懐疑的なリスク管理者**として、安全に使う方法。

| ページ | 内容 |
|---|---|
| [🚀 はじめに](getting-started.md) | ChatGPT と Codex での GPT-6.3 Astra の違い、インストール、最初のセッション、プロジェクトの準備 |
| [💬 コピペで使えるプロンプト 100 選](prompts.md) | 学習、リサーチ、コーディング、バックテスト、リスク、日誌。すべてワンクリック |
| [🔁 リサーチワークフロー](workflows.md) | アイデア → 仕様 → バックテスト → ウォークフォワード → 懐疑レビュー → ペーパー → 本番 |
| [🧩 MCP サーバー](mcp-skills-agents.md) | [quants.md](https://quants.md) から厳選した、最良のデータ・証券会社・リサーチツール |
| [🛡️ ガードレール](guardrails.md) | *あなた*が許可するまで GPT-6.3 Astra をペーパートレードにとどめる |
| [📄 AGENTS.md テンプレート](templates/AGENTS.md) | トレード研究用リポジトリにそのまま使えるプロジェクト指示 |

## GPT-6.3 Astra が得意なこと（と苦手なこと）

| ✅ 得意 | ⚠️ 注意 | ❌ やらない |
|---|---|---|
| あなたのレベルに合わせた解説、クイズ | 記憶から述べる数字：コードやデータで確認 | ガードレールなしで本番注文を出させる |
| 論文やアイデアを正確なルールに変える | 市場の「予測」：水晶玉は持っていない | レビューせずにそのバックテストを真実とみなす |
| バックテストのコードを書き、デバッグし、レビューする | 最近の出来事：Web 検索やデータツールを使う | API キーをチャットに貼る |
| あなたの結果に対する手厳しいレビュアー役 | 戦略についての自信過剰な主張。反対側の議論を頼む | コードが「正しそう」だからとペーパートレードを飛ばす |
| ダッシュボード、日誌、レポートの作成 | | |

## このリポジトリは GPT-6.3 Astra 対応済み

- **すべてのページ**に **Ask GPT-6.3 Astra** ボタンがあり、プロンプト入力済みの chatgpt.com が開きます。
- **このリポジトリを GPT-6.3 Astra で開く**と、**Codex** で開き、`.astra/commands/` の既製プロンプトファイルが使えます（貼り付けるか、カスタムプロンプトとして保存）：

| コマンド | 内容 |
|---|---|
| `/learn` | 個人講師：あなたのレベルを把握し、学習マップを一緒に進める |
| `/explain <strategy>` | 戦略ページを数値例とクイズ付きでやさしく解説 |
| `/backtest <idea>` | `code/qtlib.py` を使って、アイデアを仕様と正直なバックテストに変える |
| `/quiz <topic>` | どんなテーマでも面接形式のクイズを 1 問ずつ |
| `/critique <file>` | バックテストや戦略を容赦なくクオンツ視点でレビュー |

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=AGENTS.md%20%E3%81%A8%20ja%2Fastra%2FREADME.md%20%E3%82%92%E8%AA%AD%E3%82%93%E3%81%A7%E3%80%81%E7%A7%81%E3%81%A8%E4%B8%80%E7%B7%92%E3%81%AB%20%2Flearn%20%E3%82%92%E5%AE%9F%E8%A1%8C%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%81%BE%E3%81%9A%E6%95%B0%E5%AD%A6%E3%80%81%E3%83%97%E3%83%AD%E3%82%B0%E3%83%A9%E3%83%9F%E3%83%B3%E3%82%B0%E3%80%81%E5%B8%82%E5%A0%B4%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%E3%81%AE%E7%8F%BE%E5%9C%A8%E3%81%AE%E3%83%AC%E3%83%99%E3%83%AB%E3%82%92%201%20%E3%81%A4%E3%81%9A%E3%81%A4%E8%B3%AA%E5%95%8F%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82&repo=MAXdeg0%2Fawesome-astra-trading)

## さらに先へ

- hft.md が集めた **[AI トレード用プロンプト 1,569 件](https://hft.md/prompts/)**（ライセンスと資金リスクのタグ付き）

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../astra/README.md) · [简体中文](../../zh-CN/astra/README.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
