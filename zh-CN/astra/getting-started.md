<sub>🌐 [English](../../astra/getting-started.md) · **简体中文** · [日本語](../../ja/astra/getting-started.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../astra/getting-started.md)为准。

<sub>[用 GPT-6.3 Astra 做交易](README.md)</sub>

# 🚀 用 GPT-6.3 Astra 做交易：入门

## ChatGPT 与 Codex 中的 GPT-6.3 Astra

| | **ChatGPT**（chatgpt.com、桌面端、移动端） | **Codex**（OpenAI 的编程智能体） |
|---|---|---|
| 最适合 | 学习、讲解、规划、快速分析 | 在项目中编写和运行代码 |
| 读取你的文件 | 你附加的上传文件 | 你的整个仓库 |
| 运行代码 | 在它的沙盒中做分析 | 在你的机器 / 云环境中运行，需你允许 |
| 连接工具 | 连接器 | MCP 服务器、AGENTS.md 规则、替你运行的脚本 |
| 在本仓库中 | **Ask GPT-6.3 Astra** 按钮 | **Open in Astra** 按钮 + `.astra/commands/` 中的现成提示词 |

## 第 1 步：和 GPT-6.3 Astra 一起学习（2 分钟）

点击本仓库中任意一个 **Ask GPT-6.3 Astra** 按钮。它会打开一个预填好提示词的新对话。阅读它，按你的情况修改，然后发送。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E4%BD%A0%E6%98%AF%E6%88%91%E7%9A%84%E9%87%8F%E5%8C%96%E4%BA%A4%E6%98%93%E5%AF%BC%E5%B8%88%E3%80%82%E5%9C%A8%E6%95%99%E4%BB%BB%E4%BD%95%E4%B8%9C%E8%A5%BF%E4%B9%8B%E5%89%8D%EF%BC%8C%E5%85%88%E4%B8%80%E6%AC%A1%E4%B8%80%E4%B8%AA%E5%9C%B0%E9%97%AE%E6%88%91%203%20%E4%B8%AA%E5%85%B3%E4%BA%8E%E8%83%8C%E6%99%AF%E7%9A%84%E9%97%AE%E9%A2%98%E3%80%82%E7%84%B6%E5%90%8E%E7%94%A8%E6%88%91%E6%9C%80%E5%85%B3%E5%BF%83%E7%9A%84%E5%B8%82%E5%9C%BA%E4%B8%AD%E7%9A%84%E4%BE%8B%E5%AD%90%E8%A7%A3%E9%87%8A%E4%BB%80%E4%B9%88%E6%98%AF%E7%B3%BB%E7%BB%9F%E5%8C%96%E4%BA%A4%E6%98%93%EF%BC%8C%E6%9C%80%E5%90%8E%E7%BB%99%E6%88%91%E4%B8%80%E4%B8%AA%205%20%E9%81%93%E9%A2%98%E7%9A%84%E5%B0%8F%E6%B5%8B%E9%AA%8C%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

## 第 2 步：安装 GPT-6.3 Astra

按照 **[GPT-6.3 Astra 官方文档](https://openai.com/codex)** 操作（安装方式、系统要求和认证会随时间变化，所以请始终以官方页面为准）。你也可以在网页端和 GPT-6.3 Astra 桌面应用中使用 GPT-6.3 Astra。

## 第 3 步：打开本仓库

```bash
git clone https://github.com/maxdeg0/awesome-astra-trading
cd awesome-astra-trading
pip install -r code/requirements.txt
codex
```

然后对它说：“阅读 AGENTS.md，并运行 `.astra/commands/learn.md` 中的导师流程。”GPT-6.3 Astra 会读取 [AGENTS.md](../../AGENTS.md)，它让 GPT-6.3 Astra 担任你的导师并遵守诚实回测的规则。

或者跳过安装，直接用云端：

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=%E9%98%85%E8%AF%BB%20AGENTS.md%E3%80%81README.zh-CN.md%20%E5%92%8C%20zh-CN%2Flearning-map%2FREADME.md%E3%80%82%E6%8B%85%E4%BB%BB%E6%88%91%E7%9A%84%E5%AF%BC%E5%B8%88%E5%B9%B6%E8%BF%90%E8%A1%8C%20%2Flearn%20%E6%B5%81%E7%A8%8B%EF%BC%9A%E4%B8%80%E6%AC%A1%E4%B8%80%E4%B8%AA%E5%9C%B0%E9%97%AE%E6%88%91%E7%9A%84%E6%B0%B4%E5%B9%B3%EF%BC%8C%E7%84%B6%E5%90%8E%E5%92%8C%E6%88%91%E4%B8%80%E8%B5%B7%E5%BC%80%E5%A7%8B%E7%AC%AC%201%20%E9%98%B6%E6%AE%B5%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82&repo=MAXdeg0%2Fawesome-astra-trading)

## 第 4 步：开始你自己的研究项目

1. 为你的策略研究新建一个文件夹。
2. 把 **[AGENTS.md 模板](templates/AGENTS.md)** 复制进去。它设定了 GPT-6.3 Astra 会遵守的研究规则（无未来函数、计入成本、样本外检验、仅模拟交易）。
3. 把 `code/qtlib.py` 复制进去，或者让 GPT-6.3 Astra 构建你自己的引擎。
4. 在连接任何券商**之前**先添加护栏：[安全护栏](guardrails.md)。
5. 添加数据工具：[MCP 服务器](mcp-skills-agents.md)。

## 第 5 步：使用工作流

按照[研究工作流](workflows.md)：想法 → 规格 → 回测 → 滚动前推 → 审核 → 模拟盘。

## 效果差别很大的技巧

- **先要计划。**「写代码之前，先写计划并等我确认。」
- **让它自己测试。**「运行脚本并给我看输出」，而不是「写一个脚本」。
- **让它唱反调。**「这个策略无效的最有力论据是什么？」
- **保留一个规格文件。**规则写在 GPT-6.3 Astra 能反复读取的文件里时，它表现更好。

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../astra/getting-started.md) · **简体中文** · [日本語](../../ja/astra/getting-started.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
