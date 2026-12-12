<sub>🌐 [English](../../../strategies/multi-asset/trend-filter-asset-allocation.md) · **简体中文** · [日本語](../../../ja/strategies/multi-asset/trend-filter-asset-allocation.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../../strategies/multi-asset/trend-filter-asset-allocation.md)为准。

<sub>[策略](../README.md) › [🌍 多资产](README.md)</sub>

# 趋势过滤资产配置（10 个月均线）

> **只在资产价格高于 10 个月均线时持有它。**

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E9%98%85%E8%AF%BB%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fzh-CN%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%20%EF%BC%8C%E5%83%8F%E7%BB%99%E4%B8%80%E4%B8%AA%E8%81%AA%E6%98%8E%E7%9A%84%2015%20%E5%B2%81%E5%AD%A6%E7%94%9F%E8%AE%B2%E8%AF%BE%E4%B8%80%E6%A0%B7%EF%BC%8C%E6%95%99%E6%88%91%E3%80%8C%E8%B6%8B%E5%8A%BF%E8%BF%87%E6%BB%A4%E8%B5%84%E4%BA%A7%E9%85%8D%E7%BD%AE%EF%BC%8810%20%E4%B8%AA%E6%9C%88%E5%9D%87%E7%BA%BF%EF%BC%89%E3%80%8D%E8%BF%99%E4%B8%AA%E4%BA%A4%E6%98%93%E7%AD%96%E7%95%A5%E3%80%82%E7%94%A8%E4%B8%80%E4%B8%AA%E5%85%B7%E4%BD%93%E7%9A%84%E6%95%B0%E5%AD%97%E4%BE%8B%E5%AD%90%EF%BC%8C%E8%A7%A3%E9%87%8A%E5%AE%83%E4%B8%BA%E4%BB%80%E4%B9%88%E5%8F%AF%E8%83%BD%E6%9C%89%E6%95%88%E4%BB%A5%E5%8F%8A%E4%BC%9A%E6%80%8E%E6%A0%B7%E5%A4%B1%E6%95%88%EF%BC%8C%E7%84%B6%E5%90%8E%E4%B8%80%E6%AC%A1%E4%B8%80%E4%B8%AA%E5%9C%B0%E9%97%AE%E6%88%91%203%20%E4%B8%AA%E9%97%AE%E9%A2%98%EF%BC%8C%E7%AD%89%E6%88%91%E5%9B%9E%E7%AD%94%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

| 难度 | 持有周期 | 市场 | 可运行代码 |
|---|---|---|---|
| 🟢 入门 | 每月 | 资产类别 ETF | [`code/strategies/gtaa_trend_filter.py`](../../../code/strategies/gtaa_trend_filter.py) |

## 💡 通俗解释

把资金平均分配到股票、海外股票、债券、房地产和商品。每月检查一次：高于 10 个月均线就持有，低于就把这一份转为现金。这是最简单的规则之一，历史上把最严重的回撤大约砍掉一半。

## 🤔 为什么可能有效？

- 与趋势跟踪相同：大熊市通常持续数月，慢速过滤器可以及时避开。

## 📐 规则

1. 资产：例如 SPY、EFA、IEF、VNQ、DBC，各 20%。
2. 月末：价格 > 10 个月简单均线则持有，否则持有现金。
3. 每月只检查一次，成本和来回打脸都较少。

## 🗂️ 所需数据

- ETF 月度或日度价格

## ⚠️ 失效方式（请读两遍）

- 横盘市场中会来回打脸；你有时会低卖高买。
- 它不是为了在原始收益上战胜买入持有，而是为了更平稳。

## 🧪 自己运行

```bash
git clone https://github.com/maxdeg0/awesome-astra-trading && cd awesome-astra-trading
pip install -r code/requirements.txt
python code/strategies/gtaa_trend_filter.py            # 来自 Yahoo Finance 的真实数据
python code/strategies/gtaa_trend_filter.py --synthetic # 离线随机数据（好策略在这里不应该表现出色）
python code/strategies/gtaa_trend_filter.py --plot      # 保存资金曲线 PNG
```

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=%E8%BF%90%E8%A1%8C%20python%20code%2Fstrategies%2Fgtaa_trend_filter.py%20--synthetic%EF%BC%8C%E7%84%B6%E5%90%8E%E9%98%85%E8%AF%BB%20zh-CN%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%20%E5%B9%B6%E5%90%91%E6%88%91%E8%A7%A3%E9%87%8A%E8%BE%93%E5%87%BA%E8%A1%A8%E6%A0%BC%E3%80%82%E6%8E%A5%E7%9D%80%E6%8F%90%E5%87%BA%E4%B8%80%E4%B8%AA%E8%AF%9A%E5%AE%9E%E7%9A%84%E7%A8%B3%E5%81%A5%E6%80%A7%E6%A3%80%E9%AA%8C%EF%BC%8C%E5%AE%9E%E7%8E%B0%E5%B9%B6%E8%BF%90%E8%A1%8C%E5%AE%83%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82&repo=MAXdeg0%2Fawesome-astra-trading)

<sub>在 GPT-6.3 Astra 中打开本仓库并预填提示词。检查后按回车即可。</sub>

## 🤖 用 GPT-6.3 Astra 学习：一键直达

| 你想要 | 点击 |
|---|---|
| 通俗讲解 + 小测验 | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=%E9%98%85%E8%AF%BB%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fzh-CN%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%20%EF%BC%8C%E5%83%8F%E7%BB%99%E4%B8%80%E4%B8%AA%E8%81%AA%E6%98%8E%E7%9A%84%2015%20%E5%B2%81%E5%AD%A6%E7%94%9F%E8%AE%B2%E8%AF%BE%E4%B8%80%E6%A0%B7%EF%BC%8C%E6%95%99%E6%88%91%E3%80%8C%E8%B6%8B%E5%8A%BF%E8%BF%87%E6%BB%A4%E8%B5%84%E4%BA%A7%E9%85%8D%E7%BD%AE%EF%BC%8810%20%E4%B8%AA%E6%9C%88%E5%9D%87%E7%BA%BF%EF%BC%89%E3%80%8D%E8%BF%99%E4%B8%AA%E4%BA%A4%E6%98%93%E7%AD%96%E7%95%A5%E3%80%82%E7%94%A8%E4%B8%80%E4%B8%AA%E5%85%B7%E4%BD%93%E7%9A%84%E6%95%B0%E5%AD%97%E4%BE%8B%E5%AD%90%EF%BC%8C%E8%A7%A3%E9%87%8A%E5%AE%83%E4%B8%BA%E4%BB%80%E4%B9%88%E5%8F%AF%E8%83%BD%E6%9C%89%E6%95%88%E4%BB%A5%E5%8F%8A%E4%BC%9A%E6%80%8E%E6%A0%B7%E5%A4%B1%E6%95%88%EF%BC%8C%E7%84%B6%E5%90%8E%E4%B8%80%E6%AC%A1%E4%B8%80%E4%B8%AA%E5%9C%B0%E9%97%AE%E6%88%91%203%20%E4%B8%AA%E9%97%AE%E9%A2%98%EF%BC%8C%E7%AD%89%E6%88%91%E5%9B%9E%E7%AD%94%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82) |
| 写出完整的 Python 回测 | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=%E4%BB%A5%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fzh-CN%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%20%E4%B8%BA%E8%A7%84%E6%A0%BC%EF%BC%8C%E7%94%A8%20pandas%20%E5%92%8C%20yfinance%20%E5%86%99%E4%B8%80%E4%B8%AA%E5%AE%8C%E6%95%B4%E3%80%81%E5%8F%AF%E8%BF%90%E8%A1%8C%E7%9A%84%E3%80%8C%E8%B6%8B%E5%8A%BF%E8%BF%87%E6%BB%A4%E8%B5%84%E4%BA%A7%E9%85%8D%E7%BD%AE%EF%BC%8810%20%E4%B8%AA%E6%9C%88%E5%9D%87%E7%BA%BF%EF%BC%89%E3%80%8DPython%20%E5%9B%9E%E6%B5%8B%E3%80%82%E8%A7%84%E5%88%99%EF%BC%9A%E4%BF%A1%E5%8F%B7%E5%8F%AA%E7%94%A8%E8%BF%87%E5%8E%BB%E7%9A%84%E6%95%B0%E6%8D%AE%EF%BC%8C%E4%B8%8B%E4%B8%80%E6%A0%B9K%E7%BA%BF%E6%88%90%E4%BA%A4%EF%BC%8C%E8%AE%A1%E5%85%A5%2010%20%E4%B8%AA%E5%9F%BA%E7%82%B9%E6%88%90%E6%9C%AC%EF%BC%8C%E6%8A%A5%E5%91%8A%E5%85%A8%E6%A0%B7%E6%9C%AC%E5%92%8C%E6%9C%80%E5%90%8E%2030%25%20%E6%A0%B7%E6%9C%AC%E5%A4%96%E7%9A%84%E5%B9%B4%E5%8C%96%E6%94%B6%E7%9B%8A%E3%80%81%E5%A4%8F%E6%99%AE%E3%80%81%E6%9C%80%E5%A4%A7%E5%9B%9E%E6%92%A4%E5%92%8C%E6%8D%A2%E6%89%8B%E7%8E%87%E3%80%82%E9%80%90%E6%AE%B5%E8%A7%A3%E9%87%8A%E4%BB%A3%E7%A0%81%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82) |
| 像挑剔的基金经理一样拆解它 | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=%E6%89%AE%E6%BC%94%E4%B8%80%E4%BD%8D%E6%8C%91%E5%89%94%E7%9A%84%E9%87%8F%E5%8C%96%E5%AE%A1%E6%A0%B8%E5%91%98%E3%80%82%E9%92%88%E5%AF%B9%20https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fzh-CN%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%20%E4%B8%AD%E7%9A%84%E3%80%8C%E8%B6%8B%E5%8A%BF%E8%BF%87%E6%BB%A4%E8%B5%84%E4%BA%A7%E9%85%8D%E7%BD%AE%EF%BC%8810%20%E4%B8%AA%E6%9C%88%E5%9D%87%E7%BA%BF%EF%BC%89%E3%80%8D%E7%AD%96%E7%95%A5%EF%BC%9A%E5%88%97%E5%87%BA%E5%9B%9E%E6%B5%8B%E7%BB%93%E6%9E%9C%E6%AF%94%E7%8E%B0%E5%AE%9E%E6%9B%B4%E5%A5%BD%E7%9C%8B%E7%9A%84%207%20%E4%B8%AA%E6%9C%80%E5%8F%AF%E8%83%BD%E5%8E%9F%E5%9B%A0%EF%BC%88%E6%9C%AA%E6%9D%A5%E5%87%BD%E6%95%B0%E3%80%81%E5%B9%B8%E5%AD%98%E8%80%85%E5%81%8F%E5%B7%AE%E3%80%81%E6%88%90%E6%9C%AC%E3%80%81%E5%AE%B9%E9%87%8F%E3%80%81%E6%95%B0%E6%8D%AE%E6%8C%96%E6%8E%98%E3%80%81%E5%B8%82%E5%9C%BA%E7%8E%AF%E5%A2%83%E5%8F%98%E5%8C%96%E3%80%81%E6%8B%A5%E6%8C%A4%E4%BA%A4%E6%98%93%EF%BC%89%EF%BC%8C%E5%B9%B6%E4%B8%BA%E6%AF%8F%E4%B8%80%E4%B8%AA%E7%BB%99%E5%87%BA%E5%85%B7%E4%BD%93%E7%9A%84%E6%A3%80%E9%AA%8C%E6%96%B9%E6%B3%95%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82) |
| 值得测试的研究变体 | [▶ Ask GPT-6.3 Astra](https://chatgpt.com/?q=%E7%BB%99%E6%88%91%E3%80%8C%E8%B6%8B%E5%8A%BF%E8%BF%87%E6%BB%A4%E8%B5%84%E4%BA%A7%E9%85%8D%E7%BD%AE%EF%BC%8810%20%E4%B8%AA%E6%9C%88%E5%9D%87%E7%BA%BF%EF%BC%89%E3%80%8D%E7%AD%96%E7%95%A5%EF%BC%88https%3A%2F%2Fgithub.com%2Fmaxdeg0%2Fawesome-astra-trading%2Fblob%2Fmain%2Fzh-CN%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%EF%BC%89%E7%9A%84%205%20%E4%B8%AA%E5%80%BC%E5%BE%97%E7%A0%94%E7%A9%B6%E7%9A%84%E5%8F%98%E4%BD%93%EF%BC%8C%E6%8C%89%E5%AE%83%E4%BB%AC%E7%A8%B3%E5%81%A5%E8%80%8C%E9%9D%9E%E8%BF%87%E6%8B%9F%E5%90%88%E7%9A%84%E5%8F%AF%E8%83%BD%E6%80%A7%E6%8E%92%E5%BA%8F%EF%BC%8C%E5%B9%B6%E8%AF%B4%E6%98%8E%E4%BB%80%E4%B9%88%E6%A0%B7%E7%9A%84%E7%BB%93%E6%9E%9C%E4%BC%9A%E8%AE%A9%E6%88%91%E5%90%A6%E5%AE%9A%E6%AF%8F%E4%B8%80%E4%B8%AA%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82) |

## 📘 背后的数学（hft.md 免费交互式 3D）

- [最大回撤](https://hft.md/formulas/risk/max-drawdown/)
- [亏损回本](https://hft.md/formulas/mental-math/loss-recovery/)
- [顶级基金如何熬过崩盘](https://hft.md/crash/)
- [全部 94 个量化公式](https://hft.md/formulas/) · [完整 21 节课程](https://hft.md/learn/)

## 📄 原始研究

Faber, M. T. (2007). *A Quantitative Approach to Tactical Asset Allocation.* Journal of Wealth Management, 9(4).

<sub>在 Google Scholar 或 SSRN 搜索标题可找到免费版本。也可以用 [strategy-from-paper 工作流](../../astra/workflows.md#2-论文--规则) 让 GPT-6.3 Astra 总结。</sub>

## 🔗 相关策略

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [双动量](dual-momentum.md) · [价值 + 动量无处不在](value-and-momentum-everywhere.md) · [风险平价](risk-parity.md) · [波动率管理组合](volatility-targeting.md) · [万圣节效应（「五月卖出」）](halloween-sell-in-may.md)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

> [!CAUTION]
> 仅供学习，不构成投资建议。论文和回测中的历史表现不代表未来收益。请先用模拟盘。

---

<div align="center">

**[🗺️ 学习路线](../../learning-map/README.md)** · **[🏠 首页](../../../README.zh-CN.md)** · **[📈 策略](../README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../../strategies/multi-asset/trend-filter-asset-allocation.md) · **简体中文** · [日本語](../../../ja/strategies/multi-asset/trend-filter-asset-allocation.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
