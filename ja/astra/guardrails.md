<sub>🌐 [English](../../astra/guardrails.md) · [简体中文](../../zh-CN/astra/guardrails.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../astra/guardrails.md)が優先されます。

<sub>[トレードのための GPT-6.3 Astra](README.md)</sub>

# 🛡️ ガードレール：あなたが許可するまで GPT-6.3 Astra をペーパーにとどめる

証券会社につながった AI エージェントは強力で、高くつくミスを素早く犯すこともあります。注文を出せるツールをつなぐ**前に**、ガードレールを設定しましょう。

## 原則

1. **まずは読み取り専用。**データだけの MCP サーバーから始め、取引ツールは後で追加する。
2. **デフォルトはペーパー。**本番取引には、意図的で明示的な切り替えが必要であるべき。
3. **厳格な制限はプロンプトではなくコードで。**プロンプトは無視されたり誤解されたりしますが、注文をブロックするフックはそうなりません。
4. **証券会社を呼び出す前に毎回確認する。**少なくとも設定を信頼できるまでは。
5. **すべてを記録する。**GPT-6.3 Astra が送ったすべての注文と証券会社のすべての応答を、追記のみで。
6. **コードやチャットに秘密情報を置かない。**環境変数を使う。
7. **別口座にする。**本番に進むなら、残高の少ない専用サブ口座を使い、API キーには出金権限を与えない。

## コードに入れるガードレール（GPT-6.3 Astra に一つずつ作らせましょう）

| コンポーネント | 内容 |
|---|---|
| **paper-only-guard** | 明示的な本番フラグで GPT-6.3 Astra を起動しない限り、注文を出すすべての MCP ツールをブロック |
| **max-order-size** | 設定した想定元本の上限を超える単一注文を止める |
| **market-hours-guard** | 取引所の通常取引時間外には注文しない |
| **api-key-leak-guard** | 証券会社・取引所・ウォレットの秘密情報がコードやコマンドに書かれるのを防ぐ |
| **trade-audit-log** | すべての注文と証券会社の応答をログファイルに追記 |
| **lookahead-bias-check** | バックテストに未来を漏らしうるコード行に印を付ける |
| **broker-ask-first** | 証券会社・取引所の MCP を呼ぶ前に、GPT-6.3 Astra が毎回確認しなければならない |
| **quant-sandbox** | リサーチ向けのデフォルト：安全なコマンドは許可、秘密情報や破壊的なコマンドは禁止 |
| **trading-guardrails** | 上記すべてを 1 つの設定にまとめたもの |
| **pre-trade-checker agent** | 仕様、サイズ、ストップ、1 日の損失、ペーパーか本番かについて最後の GO / NO-GO チェック |

## ツールがあなたのお金に何をできるか知る

MCP サーバーやツールを入れる前に、それが **読み取り専用**、**ペーパー専用**、**本番取引可** のどれかを確認し、ソースを読みましょう。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=MCP%20%E3%82%B5%E3%83%BC%E3%83%90%E3%83%BC%E7%B5%8C%E7%94%B1%E3%81%A7%20GPT-6.3%20Astra%20%E3%82%92%E8%A8%BC%E5%88%B8%E4%BC%9A%E7%A4%BE%E3%81%AB%E3%81%A4%E3%81%AA%E3%81%94%E3%81%86%E3%81%A8%E3%81%97%E3%81%A6%E3%81%84%E3%81%BE%E3%81%99%E3%80%82%E3%82%BB%E3%82%AD%E3%83%A5%E3%83%AA%E3%83%86%E3%82%A3%E3%81%AE%E3%83%81%E3%82%A7%E3%83%83%E3%82%AF%E3%83%AA%E3%82%B9%E3%83%88%E3%82%92%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%EF%BC%9AAPI%20%E3%82%AD%E3%83%BC%E3%81%AE%E6%A8%A9%E9%99%90%E7%AF%84%E5%9B%B2%E3%80%81%E5%87%BA%E9%87%91%E6%A8%A9%E9%99%90%E3%80%81IP%20%E8%A8%B1%E5%8F%AF%E3%83%AA%E3%82%B9%E3%83%88%E3%80%81%E3%82%B5%E3%83%96%E5%8F%A3%E5%BA%A7%E3%80%81%E3%83%9A%E3%83%BC%E3%83%91%E3%83%BC%E3%81%A8%E6%9C%AC%E7%95%AA%E3%81%AE%E3%82%A8%E3%83%B3%E3%83%89%E3%83%9D%E3%82%A4%E3%83%B3%E3%83%88%E3%80%81%E6%B3%A8%E6%96%87%E3%82%92%E3%83%96%E3%83%AD%E3%83%83%E3%82%AF%E3%81%99%E3%82%8B%E3%83%95%E3%83%83%E3%82%AF%E3%80%81%E3%83%AD%E3%82%B0%E3%80%81%E6%9C%AC%E7%95%AA%E3%82%92%E6%9C%89%E5%8A%B9%E3%81%AB%E3%81%99%E3%82%8B%E5%89%8D%E3%81%AB%E3%83%86%E3%82%B9%E3%83%88%E3%81%99%E3%81%B9%E3%81%8D%E3%81%93%E3%81%A8%E3%80%82%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%E3%80%81AI%20%E3%82%A8%E3%83%BC%E3%82%B8%E3%82%A7%E3%83%B3%E3%83%88%E3%81%8C%E7%A7%81%E3%81%AB%E6%90%8D%E3%82%92%E3%81%95%E3%81%9B%E3%82%8B%E6%9C%80%E3%82%82%E5%8F%AF%E8%83%BD%E6%80%A7%E3%81%AE%E9%AB%98%E3%81%84%205%20%E3%81%A4%E3%81%AE%E7%B5%8C%E8%B7%AF%E3%81%A8%E3%80%81%E3%81%9D%E3%82%8C%E3%81%9E%E3%82%8C%E3%81%AE%E3%82%AC%E3%83%BC%E3%83%89%E3%83%AC%E3%83%BC%E3%83%AB%E3%82%92%E6%8C%99%E3%81%92%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

> [!WARNING]
> 完璧なガードレールはありません。失っては困るお金の入った口座を、自律エージェントにつないではいけません。

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / GPT-6.3 Astra トレード関連リソースを紹介しています。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D の数学解説は **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための GPT-6.3 Astra](README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../astra/guardrails.md) · [简体中文](../../zh-CN/astra/guardrails.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学は <a href="https://hft.md">hft.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
