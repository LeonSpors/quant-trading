<sub>🌐 [English](../../tools/data-sources.md) · **简体中文** · [日本語](../../ja/tools/data-sources.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../tools/data-sources.md)为准。

<sub>[工具](README.md)</sub>

# 📡 数据源

好的研究始于你真正理解的数据。免费数据足够学习使用；在相信结果之前，要了解它的局限。

## 股票与 ETF

| 来源 | 成本 | 说明 |
|---|---|---|
| Yahoo Finance，通过 [yfinance](https://github.com/ranaroussi/yfinance) | 免费 | 日度复权价格，历史较长；非官方，偶有缺口；只有**当前**代码（幸存者偏差） |
| [Alpha Vantage](https://quants.md/mcps/alpha-vantage-mcp/) | 免费密钥 / 付费 | 价格、基本面、带希腊字母的期权、指标；有面向 GPT-6.3 Astra 的官方 MCP |
| [Massive（原 Polygon）](https://quants.md/mcps/mcp-massive/) | 免费层 / 付费 | 股票、期权、外汇、加密、新闻；官方 MCP |
| [Financial Datasets](https://quants.md/mcps/financial-datasets-mcp-server/) | 付费 | 为 AI 智能体整理的价格、财报和申报文件 |
| [SEC EDGAR](https://www.sec.gov/edgar/search/) | 免费 | 美国官方申报；使用 [edgartools](https://github.com/dgunning/edgartools) 或 [SEC EDGAR MCP](https://quants.md/mcps/sec-edgar-mcp/) |
| 券商 API（Alpaca、IBKR、Zerodha……） | 需开户 | 往往是最好的免费实时数据，见[券商与 API](brokers-and-apis.md) |
| [quants.md 上的印度市场](https://quants.md/brokers/zerodha/) | 免费 / 需开户 | 通过 Kite MCP 和社区服务器获取 NSE/BSE |

## 因子与学术数据

| 来源 | 说明 |
|---|---|
| [Ken French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) | 免费的因子收益（市场、规模、价值、动量、盈利能力、投资），可追溯到 1926 年。检查「我的阿尔法是不是只是一个因子？」的必备工具 |
| [AQR datasets](https://www.aqr.com/Insights/Datasets) | 免费的因子和策略收益序列（价值、动量、质量、BAB、时间序列动量） |
| [Open Source Asset Pricing](https://www.openassetpricing.com/) | 200 多个已发表股票收益预测因子的免费复现 |

## 宏观

| 来源 | 说明 |
|---|---|
| [FRED](https://fred.stlouisfed.org/) | 80 万多个美国及全球宏观序列；有面向 GPT-6.3 Astra 的 [FRED MCP](https://quants.md/mcps/fred-mcp-server/)。注意数据修订：需要历史时点数据时使用 ALFRED 的历史版本 |
| [World Bank](https://data.worldbank.org/)、[IMF](https://data.imf.org/)、[OECD](https://data.oecd.org/) | 跨国宏观数据 |

## 期货、外汇与期权

| 来源 | 说明 |
|---|---|
| 券商 API（IBKR） | 开户后可获得期货和期权数据 |
| [CBOE](https://www.cboe.com/) | VIX 和指数期权数据，部分免费 |
| [QuantConnect](https://quants.md/brokers/quantconnect/) | 平台内的大型多资产数据集；官方 MCP |

## 加密与链上

| 来源 | 说明 |
|---|---|
| 通过 [CCXT](https://github.com/ccxt/ccxt) 访问交易所 API | 来自 100 多家交易所的免费 K 线、订单簿、资金费率 |
| [CoinGecko](https://quants.md/mcps/coingecko-mcp/) | 免费、无需密钥的市场数据；托管 MCP |
| [DexPaprika](https://quants.md/mcps/dexpaprika-mcp/) | 30 多条链上的 DEX 池子和交易，无需密钥 |
| [Bitquery](https://quants.md/mcps/bitquery-mcp/) | 链上交易分析 |
| [0xArchive](https://quants.md/mcps/0xarchive-mcp/) | Hyperliquid 和 Lighter 的历史订单簿、成交和资金费率 |

值得衡量什么，见[链上数据](../onchain/onchain-data.md)。

## 谁在交易什么（公开申报）

13F 持仓、内部人交易、国会议员交易、空头头寸和巨鲸钱包：hft.md 列出了 **[58 个免费追踪工具](https://hft.md/insider/)**，**[Jane Street 实时终端](https://hft.md/js-live/)**展示 Jane Street 申报的持仓。

## 数据卫生检查清单

- [ ] 已针对拆股/分红复权（或你自己复权）
- [ ] 包含已消亡/退市的资产，或者已承认存在幸存者偏差
- [ ] 时间戳和时区已对齐
- [ ] 历史时点：基本面/宏观数据是**当时**已知的，而不是后来修订的
- [ ] 抽查过：画出来，找找尖峰和平线

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E6%88%91%E6%83%B3%E9%9B%B6%E9%A2%84%E7%AE%97%E6%9E%84%E5%BB%BA%E4%B8%80%E4%B8%AA%E7%94%A8%E4%BA%8E%E5%9B%9E%E6%B5%8B%E7%BE%8E%E8%82%A1%E7%AD%96%E7%95%A5%E7%9A%84%E5%B9%B2%E5%87%80%E6%97%A5%E5%BA%A6%E6%95%B0%E6%8D%AE%E9%9B%86%E3%80%82%E5%B8%A6%E6%88%91%E4%BA%86%E8%A7%A3%E6%9C%80%E5%A5%BD%E7%9A%84%E5%85%8D%E8%B4%B9%E6%9D%A5%E6%BA%90%EF%BC%8C%E5%A6%82%E4%BD%95%E5%A4%84%E7%90%86%E5%B9%B8%E5%AD%98%E8%80%85%E5%81%8F%E5%B7%AE%E3%80%81%E6%8B%86%E8%82%A1%E3%80%81%E5%88%86%E7%BA%A2%E5%92%8C%E9%80%80%E5%B8%82%EF%BC%8C%E5%A6%82%E4%BD%95%E5%AD%98%E5%82%A8%EF%BC%88parquet%20%2B%20DuckDB%EF%BC%89%EF%BC%8C%E5%B9%B6%E7%BB%99%E6%88%91%E4%B8%8B%E8%BD%BD%E3%80%81%E6%A0%A1%E9%AA%8C%E5%92%8C%E7%BC%93%E5%AD%98%E6%95%B0%E6%8D%AE%E7%9A%84%20Python%20%E4%BB%A3%E7%A0%81%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../tools/data-sources.md) · **简体中文** · [日本語](../../ja/tools/data-sources.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
