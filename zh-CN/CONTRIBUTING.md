<sub>🌐 [English](../CONTRIBUTING.md) · **简体中文** · [日本語](../ja/CONTRIBUTING.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../CONTRIBUTING.md)为准。

# 🙌 贡献指南

感谢你帮助把这里打造成用 GPT-6.3 Astra 学习交易的最佳免费去处。

## 你可以怎样帮忙

- **修正错误。**公式错了、链接坏了、工具过时了？提交 PR 或 issue。
- **添加策略页面。**必须引用真实、已发表的来源（论文、书籍或知名从业者的文章）。
- **在 `code/strategies/` 中添加可运行的示例**，使用 `qtlib.py`（必须能用 `--synthetic` 运行）。
- **推荐资源**（库、数据集、课程），使用 [issue 模板](../.github/ISSUE_TEMPLATE/suggest-a-resource.md)。
- **改进提示词。**非常欢迎更好的「问 GPT-6.3 Astra」提示词。

## 内容规则

1. **用你自己的话。**不要粘贴论文、书籍、博客或其他清单中的文字。概括并附上链接。
2. **为每个策略注明来源**：作者、年份、标题、期刊。
3. **诚实的表述。**每个策略页面都需要一个「它如何失效」小节。
4. **不要联盟或推荐链接**，不要付费推广，不要「保证收益」。
5. **平实的语言。**为聪明的初学者写作；解释术语或链接到[术语表](glossary.md)。

## 代码规则

- 信号只用过去的数据；在下一根 K 线执行交易；每笔交易都计成本。
- 必须能用 `--synthetic` 离线运行；必须使用共享的 `qtlib.py` 辅助函数。
- 依赖限于 `code/requirements.txt`，除非有充分理由。

## 用 GPT-6.3 Astra 来贡献

在 GPT-6.3 Astra 中打开仓库，试试：*「阅读 CONTRIBUTING.md 和 strategies/equities/pairs-trading.md，然后按相同结构为 [策略] 起草一个新的策略页面，并引用原始论文。」*在提交 PR 之前，务必亲自核对事实和引用。

## 致谢

贡献者会在发布说明中以及由 [@MAXdeg0](https://x.com/MAXdeg0) 在 𝕏 上致谢。

---

<div align="center">

**[🗺️ 学习路线](learning-map/README.md)** · **[🏠 首页](../README.zh-CN.md)** · **[📈 策略](strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../CONTRIBUTING.md) · **简体中文** · [日本語](../ja/CONTRIBUTING.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
