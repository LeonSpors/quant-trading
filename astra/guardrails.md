<sub>[GPT-6.3 Astra for trading](README.md)</sub>

# 🛡️ Guardrails: keep GPT-6.3 Astra on paper until you say otherwise

AI agents connected to brokers are powerful and can make expensive mistakes fast. Set up guardrails **before** you connect any tool that can place orders.

## The principles

1. **Read-only first.** Start with data-only MCP servers. Add trading tools later.
2. **Paper by default.** Live trading should require a deliberate, explicit switch.
3. **Hard limits in code, not in prompts.** A prompt can be ignored or misunderstood; a hook that blocks an order can't.
4. **Ask before every broker call.** At least until you trust the setup.
5. **Log everything.** Every order GPT-6.3 Astra sends and every broker reply, append-only.
6. **No secrets in code or chat.** Use environment variables.
7. **Separate account.** If you go live, use a dedicated sub-account with a small balance and no withdrawal permissions for API keys.

## Guardrails to put in code (ask GPT-6.3 Astra to build each one)

| Component | What it does |
|---|---|
| **paper-only-guard** | Blocks every order-placing MCP tool unless you start GPT-6.3 Astra with an explicit live flag |
| **max-order-size** | Stops any single order above a notional cap you set |
| **market-hours-guard** | No orders outside the regular session for your exchange |
| **api-key-leak-guard** | Blocks broker/exchange/wallet secrets from being written into code or commands |
| **trade-audit-log** | Appends every order and broker reply to a log file |
| **lookahead-bias-check** | Flags code lines that could leak the future into a backtest |
| **broker-ask-first** | GPT-6.3 Astra must ask before every broker/exchange MCP call |
| **quant-sandbox** | Research defaults: safe commands allowed, secrets and destructive commands off-limits |
| **trading-guardrails** | All of the above wired into one config |
| **pre-trade-checker agent** | Final GO / NO-GO check on spec, size, stop, daily loss and paper vs live |

## Know what a tool can do with your money

Before installing any MCP server or tool, check whether it is read-only, paper-only or able to trade live, and read its source.

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=I%27m%20about%20to%20connect%20GPT-6.3%20Astra%20to%20a%20broker%20through%20an%20MCP%20server.%20Give%20me%20a%20security%20checklist%3A%20API%20key%20scopes%2C%20withdrawal%20permissions%2C%20IP%20allow-listing%2C%20sub-accounts%2C%20paper%20vs%20live%20endpoints%2C%20hooks%20that%20block%20orders%2C%20logging%2C%20and%20what%20to%20test%20before%20enabling%20live%20trading.%20Then%20list%20the%205%20most%20likely%20ways%20an%20AI%20agent%20could%20lose%20me%20money%20and%20the%20guardrail%20for%20each.)

> [!WARNING]
> No guardrail is perfect. Never connect an account holding money you can't afford to lose to an autonomous agent.

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/astra/guardrails.md) · [日本語](../ja/astra/guardrails.md)</sub>

</div>
