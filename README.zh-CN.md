<div align="center">

🌐 [English](README.md) · **简体中文** · [日本語](README.ja.md)

<a href="https://github.com/maxdeg0/awesome-astra-trading">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.png">
    <img alt="Awesome GPT-6.3 Astra Trading：把 GPT-6.3 Astra 变成 24/7 自主量化交易员。44 个策略、13 个可运行回测、100 个 Astra 提示词。by @MAXdeg0" src="assets/banner-light.png" width="100%">
  </picture>
</a>

<br/>

[![Awesome](https://awesome.re/badge-flat2.svg)](https://github.com/maxdeg0/awesome-astra-trading)
[![Stars](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&logo=github&color=10A37F)](https://github.com/maxdeg0/awesome-astra-trading/stargazers)
[![Strategies](https://img.shields.io/badge/strategies-44-10A37F?style=flat-square)](zh-CN/strategies/README.md)
[![Backtests](https://img.shields.io/badge/runnable_backtests-13-10A37F?style=flat-square&logo=python&logoColor=white)](zh-CN/code/README.md)
[![Prompts](https://img.shields.io/badge/Astra_prompts-100-10A37F?style=flat-square)](zh-CN/astra/prompts.md)

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0)
[![MAXI YouTube](https://img.shields.io/badge/MAXI-YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@Maxdeg0_12)
[![Telegram](https://img.shields.io/badge/Telegram-max__lab__1-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/max_lab_1)

**[🗺️ 学习路线](zh-CN/learning-map/README.md)** &nbsp;·&nbsp;
**[📈 策略](zh-CN/strategies/README.md)** &nbsp;·&nbsp;
**[🧪 代码](zh-CN/code/README.md)** &nbsp;·&nbsp;
**[🤖 GPT-6.3 Astra](zh-CN/astra/README.md)** &nbsp;·&nbsp;
**[🧯 回测](zh-CN/backtesting/README.md)** &nbsp;·&nbsp;
**[🪙 链上](zh-CN/onchain/README.md)** &nbsp;·&nbsp;
**[🎯 面试](zh-CN/interview-prep/README.md)**

<sub>⭐ 如果对你有帮助，请给仓库点个 Star，让更多人看到；并在 X 上关注 <a href="https://x.com/MAXdeg0">@MAXdeg0</a>，几乎每天都有新的免费资源。</sub>

</div>

> [!NOTE]
> 本仓库的每个页面都有完整的简体中文版本。每个页面上的「Ask GPT-6.3 Astra」按钮都会让 GPT-6.3 Astra 用中文回答。

---

## ⚡ 这是什么？

一套免费、开源的**课程 + 工具包**，带你从「什么是夏普比率？」一路走到设计、测试并安全运行系统化交易策略。全部在 **GitHub 上**完成，每一页都能一键调用 **GPT-6.3 Astra**。

- 🗺️ **学习路线**：7 个阶段、30 天计划和检查点，让你始终知道下一步学什么
- 📈 **44 个策略**：来自已发表的研究，用通俗语言重写：思路 → 原理 → 规则 → 失效方式 → 原始论文
- 🧪 **13 个可运行的 Python 回测**：无未来函数、计入真实交易成本、保留样本外检验（还能离线运行）
- 🤖 **用 GPT-6.3 Astra 做交易研究**：提示词、工作流、GPT-6.3 Astra 配置、MCP 服务器和安全护栏
- 🧯 **诚实的回测与风控**：避免自欺欺人、避免爆仓的关键知识
- 🪙 **链上与加密量化**：资金费率、基差、AMM、MEV、预测市场
- 📘 **交互式 3D 数学讲解**：在 **[hft.md](https://hft.md)** 上，链接放在你最需要的地方

> [!NOTE]
> **为这篇文章而做**：[@RohOnChain](https://x.com/RohOnChain) 的 [*How to Turn GPT-6.3 Astra Into a 24/7 Autonomous Trader*](https://x.com/RohOnChain/status/2131731044215013816)。思路是：GPT-6.3 Astra 通宵研究并淘汰无法证明的想法，普通代码交易幸存者，每一笔订单前都有一堵 AI 无法越过的风险墙。本仓库是为这张“交易台”提供教材的免费、可运行的配套项目。它是独立的社区项目，与作者和 OpenAI 无关。

> [!TIP]
> 每个 **Ask GPT-6.3 Astra** 按钮都会打开 [chatgpt.com](https://chatgpt.com) 并预填好提示词。阅读、修改，然后按回车即可。每个 **Open in GPT-6.3 Astra** 按钮会在 GPT-6.3 Astra 中打开本仓库并预填任务。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E5%88%9A%E5%8F%91%E7%8E%B0%20GitHub%20%E4%BB%93%E5%BA%93%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%20%E3%80%82%E8%AF%B7%E9%98%85%E8%AF%BB%E5%AE%83%E7%9A%84%20README%20%E5%92%8C%E5%AD%A6%E4%B9%A0%E8%B7%AF%E7%BA%BF%EF%BC%8C%E7%84%B6%E5%90%8E%E4%B8%80%E6%AC%A1%E9%97%AE%E6%88%91%E4%B8%80%E4%B8%AA%E9%97%AE%E9%A2%98%EF%BC%8C%E5%85%B1%204%20%E4%B8%AA%EF%BC%88%E6%88%91%E7%9A%84%E6%95%B0%E5%AD%A6%E6%B0%B4%E5%B9%B3%E3%80%81%E7%BC%96%E7%A8%8B%E6%B0%B4%E5%B9%B3%E3%80%81%E5%85%B3%E6%B3%A8%E7%9A%84%E5%B8%82%E5%9C%BA%E3%80%81%E6%AF%8F%E5%91%A8%E5%8F%AF%E7%94%A8%E6%97%B6%E9%97%B4%EF%BC%89%E3%80%82%E6%A0%B9%E6%8D%AE%E6%88%91%E7%9A%84%E5%9B%9E%E7%AD%94%EF%BC%8C%E4%B8%BA%E6%88%91%E5%88%B6%E5%AE%9A%E4%B8%80%E4%BB%BD%E6%8C%89%E5%91%A8%E5%88%92%E5%88%86%E7%9A%84%E4%B8%AA%E6%80%A7%E5%8C%96%E5%AD%A6%E4%B9%A0%E8%AE%A1%E5%88%92%EF%BC%8C%E5%B9%B6%E9%93%BE%E6%8E%A5%E5%88%B0%E4%BB%93%E5%BA%93%E4%B8%AD%E7%9A%84%E5%85%B7%E4%BD%93%E9%A1%B5%E9%9D%A2%E5%92%8C%20hft.md%20%E8%AF%BE%E7%A8%8B%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

---

## 🧭 从这里开始：选择你的路径

| 我是…… | 从这里开始 | 然后 |
|---|---|---|
| 🌱 **完全新手** | [学习路线 → 第 0 阶段](zh-CN/learning-map/README.md#第-0-阶段--入门第-1-天) | [30 天计划](zh-CN/learning-map/30-day-plan.md) |
| 🧑‍💻 **会编程但不懂市场** | [基础知识](zh-CN/foundations/README.md) | [运行你的第一个回测](zh-CN/code/README.md) |
| 📊 **交易员但不懂量化** | [策略库](zh-CN/strategies/README.md) | [回测陷阱](zh-CN/backtesting/pitfalls.md) |
| 🤖 **为 GPT-6.3 Astra + 交易而来** | [用 GPT-6.3 Astra 做交易](zh-CN/astra/README.md) | [GPT-6.3 Astra 配置](zh-CN/astra/getting-started.md) |
| 🎯 **准备量化面试** | [面试准备](zh-CN/interview-prep/README.md) | [hft.md 题库](https://hft.md/questions/) |
| 🪙 **加密 / 链上原住民** | [链上量化](zh-CN/onchain/README.md) | [加密策略](zh-CN/strategies/crypto/README.md) |

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=%E8%AF%B7%E9%98%85%E8%AF%BB%20README.zh-CN.md%20%E5%92%8C%20zh-CN%2Flearning-map%2FREADME.md%E3%80%82%E7%84%B6%E5%90%8E%E8%BF%90%E8%A1%8C%20python%20code%2Fstrategies%2Ftime_series_momentum.py%20--synthetic%EF%BC%8C%E4%BD%9C%E4%B8%BA%E6%88%91%E7%9A%84%E9%87%8F%E5%8C%96%E5%AF%BC%E5%B8%88%EF%BC%8C%E9%80%90%E8%A1%8C%E8%AE%B2%E8%A7%A3%E4%BB%A3%E7%A0%81%E7%9A%84%E4%BD%9C%E7%94%A8%E3%80%82%E8%AE%B2%E8%A7%A3%E8%A6%81%E7%AE%80%E7%9F%AD%EF%BC%8C%E6%AF%8F%E4%B8%80%E6%AD%A5%E4%B9%8B%E5%90%8E%E9%97%AE%E6%88%91%E4%B8%80%E4%B8%AA%E9%97%AE%E9%A2%98%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82&repo=MAXdeg0%2Fawesome-astra-trading)

<sub>☝️ 在 GPT-6.3 Astra 中打开整个仓库并附带导师提示词。GPT-6.3 Astra 可以阅读每一页、运行每一个脚本。</sub>

---

## 🗺️ 学习地图

```mermaid
flowchart LR
    A[0 · 入门] --> B[1 · 数学<br/>概率与统计]
    B --> C[2 · 市场<br/>与数据]
    C --> D[3 · 策略<br/>44 个思路]
    D --> E[4 · 不自欺的<br/>回测]
    E --> F[5 · 风险与<br/>仓位管理]
    F --> G[6 · GPT-6.3 Astra<br/>研究台]
    G --> H[7 · 模拟盘 → 实盘<br/>配合安全护栏]
    B -.-> I[🎯 面试准备]
    D -.-> J[🪙 链上量化]
```

完整细节、检查点和链接：**[🗺️ learning-map/README.md](zh-CN/learning-map/README.md)**

---

## 📚 仓库内容一览

### 🗺️ 学习
- [学习路线](zh-CN/learning-map/README.md)：7 个阶段：学什么、在哪学、怎样算学完
- [30 天计划](zh-CN/learning-map/30-day-plan.md)：每天专注一小时
- [基础知识](zh-CN/foundations/README.md)：[概率](zh-CN/foundations/probability.md) · [统计](zh-CN/foundations/statistics.md) · [时间序列](zh-CN/foundations/time-series.md) · [机器学习](zh-CN/foundations/machine-learning.md) · [期权数学](zh-CN/foundations/options-math.md)
- [术语表](zh-CN/glossary.md)：90+ 个术语的通俗解释，每个都链接到 hft.md 上的公式

### 📈 策略（[完整策略库](zh-CN/strategies/README.md)）
| | | |
|---|---|---|
| [📊 股票](zh-CN/strategies/equities/README.md) (20) | [🌍 多资产](zh-CN/strategies/multi-asset/README.md) (7) | [🛢️ 大宗商品](zh-CN/strategies/commodities/README.md) (3) |
| [💱 外汇](zh-CN/strategies/currencies/README.md) (4) | [🎢 期权与波动率](zh-CN/strategies/options-volatility/README.md) (3) | [🪙 加密货币](zh-CN/strategies/crypto/README.md) (3) |
| [⚡ 市场微观结构与高频](zh-CN/strategies/market-microstructure/README.md) (4) | [🧪 可运行代码](zh-CN/code/README.md) (13) | |

### 🧯 别骗自己
- [回测](zh-CN/backtesting/README.md)：[12 个陷阱](zh-CN/backtesting/pitfalls.md) · [真正重要的指标](zh-CN/backtesting/metrics.md) · [上线前检查清单](zh-CN/backtesting/checklist.md)
- [风险](zh-CN/risk/README.md)：[仓位管理](zh-CN/risk/position-sizing.md) · [凯利公式](zh-CN/risk/kelly.md) · [回撤与崩盘](zh-CN/risk/drawdowns-and-crashes.md)

### 🤖 用 GPT-6.3 Astra 做交易
- [概览](zh-CN/astra/README.md) · [GPT-6.3 Astra 入门](zh-CN/astra/getting-started.md) · [100 个可直接复制的提示词](zh-CN/astra/prompts.md)
- [研究工作流](zh-CN/astra/workflows.md)：想法 → 规格 → 回测 → 滚动前推 → 模拟盘 → 实盘
- [MCP 服务器](zh-CN/astra/mcp-skills-agents.md) · [安全护栏](zh-CN/astra/guardrails.md) · [AGENTS.md 模板](zh-CN/astra/templates/AGENTS.md)
- Codex 用的现成提示词文件（`.astra/commands/`）：`learn` `explain` `backtest` `quiz` `critique`

### 🪙 链上与加密
- [链上量化概览](zh-CN/onchain/README.md) · [DeFi 与 AMM](zh-CN/onchain/defi-and-amms.md) · [链上数据](zh-CN/onchain/onchain-data.md) · [预测市场](zh-CN/onchain/prediction-markets.md)

### 🧰 工具与资源
- [开源库](zh-CN/tools/README.md) · [数据源](zh-CN/tools/data-sources.md) · [券商与 API](zh-CN/tools/brokers-and-apis.md) · [付费终端的免费替代](zh-CN/tools/free-alternatives.md)
- [书籍](zh-CN/learn/books.md) · [课程与视频](zh-CN/learn/courses-and-videos.md) · [博客、通讯与播客](zh-CN/learn/blogs-and-podcasts.md)
- [🎯 量化面试准备](zh-CN/interview-prep/README.md)

---

## 🌐 配套网站

| | 是什么 | 推荐页面 |
|---|---|---|
| **[hft.md](https://hft.md)** | 交互式 3D 量化金融：从概率到高频交易，21 节课、94 个公式、面试题库 | [课程](https://hft.md/learn/) · [公式](https://hft.md/formulas/) · [题库](https://hft.md/questions/) · [量化书架（216 本）](https://hft.md/quant-books/) · [Quant Tube](https://hft.md/quant-tube/) · [1,569 个 AI 交易提示词](https://hft.md/prompts/) |

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

## 🙌 参与贡献

发现了好论文、好工具或错误？请看 [CONTRIBUTING.md](zh-CN/CONTRIBUTING.md)。非常欢迎新增策略页面、修正事实、补充可运行示例，也欢迎改进中文翻译。

## ⭐ 支持

如果这对你有帮助，请**给仓库点 Star**（能帮更多人发现它），并**[在 𝕏 上关注 @MAXdeg0](https://x.com/intent/follow?screen_name=MAXdeg0)**。

## ⚖️ 许可与免责声明

代码：MIT。文字内容：CC BY 4.0。欢迎分享和改编，只需注明 **@MAXdeg0** 并附上链接。详见 [LICENSE](LICENSE) 和 [DISCLAIMER.md](zh-CN/DISCLAIMER.md)。**本仓库内容不构成任何投资建议。** 交易有亏损风险，请先用模拟盘。

<sub>非官方社区项目，与 OpenAI 无关联，也未获其背书。GPT-6.3 Astra、ChatGPT、Codex 是 OpenAI 的商标。</sub>

---

<div align="center">

**[🗺️ 学习路线](zh-CN/learning-map/README.md)** · **[🏠 首页](README.zh-CN.md)** · **[📈 策略](zh-CN/strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](zh-CN/astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](README.md) · **简体中文** · [日本語](README.ja.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
