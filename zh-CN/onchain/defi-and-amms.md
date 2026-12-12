<sub>🌐 [English](../../onchain/defi-and-amms.md) · **简体中文** · [日本語](../../ja/onchain/defi-and-amms.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../onchain/defi-and-amms.md)为准。

<sub>[链上量化](README.md)</sub>

# 🔄 面向量化的 DeFi 与 AMM

## 恒定乘积 AMM（x · y = k）

Uniswap v2 式的池子持有两种代币，储备分别为 x 和 y，并保持二者乘积不变。价格为 y / x。买入代币 X 会移出 X、加入 Y，于是价格沿曲线移动：大额交易会大幅推动价格（**价格冲击**）。

**例子：**池子里有 100 ETH 和 300,000 USDC（k = 30,000,000，价格 3,000）。买入 10 ETH：新的 x = 90，新的 y = 30,000,000 / 90 ≈ 333,333 → 你支付约 33,333 USDC，平均**每 ETH 3,333**，比起始价格高约 11%（未计池子手续费）。

## 无常损失（LP 是在卖出波动率）

流动性提供者赚取手续费，但价格变动时会相对于单纯持有代币亏损，因为池子会自动卖出涨的、买入跌的。

价格变动倍数为 r 时：**IL = 2√r / (1 + r) − 1**

| 价格变动 | 无常损失 |
|---|---|
| ±25%（r = 1.25） | −0.6% |
| 2 倍（r = 2） | −5.7% |
| 4 倍（r = 4） | −20% |

做 LP 在经济上类似于**卖出期权**：稳定的手续费收入，大幅波动时亏损。集中流动性的 AMM（Uniswap v3 式）会同时放大手续费和这种有效的空头波动率暴露。

📘 期权形式下的同一数学：[Gamma](https://hft.md/formulas/options/gamma/) · [Gamma 剥头皮](https://hft.md/formulas/options/gamma-scalping/) · 以及[波动率风险溢价](../strategies/options-volatility/volatility-risk-premium.md)

## MEV（最大可提取价值）

由于待处理的交易在被打包进区块之前是可见的，区块构建者和机器人可以通过安排交易顺序获利：
- **套利：**让 DEX 价格与 CEX 价格重新对齐（有益，使市场更有效）
- **三明治攻击：**在大额兑换之前买入、之后立即卖出（让受害者付出代价）
- **清算：**抢先清算抵押不足的贷款以获得奖励

保护自己的方法：设置严格的滑点限制、使用私有交易中继、把大额兑换拆分。

## 借贷市场与资金费率

DeFi 中的借贷利率和永续合约资金费率，是加密版的利率套息，也是[资金费率策略](../strategies/crypto/funding-rate-basis.md)的基础。

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=%E5%86%99%20Python%20%E6%A8%A1%E6%8B%9F%E4%B8%80%E4%B8%AA%E6%81%92%E5%AE%9A%E4%B9%98%E7%A7%AF%20AMM%20%E6%B5%81%E5%8A%A8%E6%80%A7%E5%A4%B4%E5%AF%B8%E5%9C%A8%E9%9A%8F%E6%9C%BA%E4%BB%B7%E6%A0%BC%E8%B7%AF%E5%BE%84%E4%B8%8A%E7%9A%84%E8%A1%A8%E7%8E%B0%EF%BC%9A%E8%B7%9F%E8%B8%AA%E6%B1%A0%E5%AD%90%E5%82%A8%E5%A4%87%E3%80%81%E6%8C%89%E6%A8%A1%E6%8B%9F%E6%88%90%E4%BA%A4%E9%87%8F%E6%AF%8F%E7%AC%94%200.3%25%20%E8%B5%9A%E5%8F%96%E7%9A%84%E6%89%8B%E7%BB%AD%E8%B4%B9%E3%80%81%E7%9B%B8%E5%AF%B9%E6%8C%81%E6%9C%89%E7%9A%84%E6%97%A0%E5%B8%B8%E6%8D%9F%E5%A4%B1%EF%BC%8C%E4%BB%A5%E5%8F%8A%E5%87%80%E7%9B%88%E4%BA%8F%E3%80%82%E7%84%B6%E5%90%8E%E8%A7%A3%E9%87%8A%E4%BB%80%E4%B9%88%E6%97%B6%E5%80%99%E6%8F%90%E4%BE%9B%E6%B5%81%E5%8A%A8%E6%80%A7%E6%98%AF%E8%B5%9A%E9%92%B1%E7%9A%84%EF%BC%8C%E4%BB%A5%E5%8F%8A%E5%AE%83%E4%B8%BA%E4%BB%80%E4%B9%88%E5%83%8F%E5%8D%96%E6%9C%9F%E6%9D%83%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / GPT-6.3 Astra 交易资源。  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · 3D 数学讲解见 **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 GPT-6.3 Astra 做交易](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>🌐 [English](../../onchain/defi-and-amms.md) · **简体中文** · [日本語](../../ja/onchain/defi-and-amms.md)</sub>

<sub>作者 <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · 仅供学习，不构成投资建议</sub>

</div>
