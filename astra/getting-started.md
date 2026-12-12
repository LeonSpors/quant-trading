<sub>[GPT-6.3 Astra for trading](README.md)</sub>

# 🚀 Getting started with GPT-6.3 Astra for trading

## GPT-6.3 Astra in ChatGPT vs in Codex

| | **ChatGPT** (chatgpt.com, desktop, mobile) | **Codex** (OpenAI's coding agent) |
|---|---|---|
| Best for | Learning, explaining, planning, quick analysis | Building and running code in a project |
| Reads your files | Uploads you attach | Your whole repo |
| Runs code | In its sandbox for analysis | On your machine / cloud environment, with your permission |
| Connects to tools | Connectors | MCP servers, AGENTS.md rules, scripts it runs for you |
| In this repo | **Ask GPT-6.3 Astra** buttons | **Open in Astra** buttons + the ready-made prompts in `.astra/commands/` |

## Step 1: Learn with GPT-6.3 Astra (2 minutes)

Click any **Ask GPT-6.3 Astra** button in this repo. It opens a new chat with the prompt filled in. Read it, edit it to your situation, send.

[![Ask GPT-6.3 Astra](https://img.shields.io/badge/Ask_Astra-→-10A37F?style=for-the-badge)](https://chatgpt.com/?q=You%20are%20my%20quant%20trading%20tutor.%20Before%20teaching%20anything%2C%20ask%20me%203%20questions%20one%20at%20a%20time%20about%20my%20background.%20Then%20explain%20what%20systematic%20trading%20is%20using%20an%20example%20from%20the%20market%20I%20care%20most%20about%2C%20and%20end%20with%20a%205-question%20quiz.)

## Step 2: Install Codex and pick GPT-6.3 Astra

Get Codex, OpenAI's coding agent, from **[openai.com/codex](https://openai.com/codex)**, sign in with a ChatGPT plan that includes GPT-6.3 Astra and pick **GPT-6.3 Astra** in the model picker. Plans, rollout and installation change over time, so always follow the official page.

## Step 3: Open this repo

```bash
git clone https://github.com/maxdeg0/awesome-astra-trading
cd awesome-astra-trading
pip install -r code/requirements.txt
codex
```

Then say: “Read AGENTS.md and run the tutor flow in `.astra/commands/learn.md`.” GPT-6.3 Astra reads [AGENTS.md](../AGENTS.md), which tells it to act as your tutor and follow the honest-backtesting rules.

Or skip the setup and use the cloud:

[![Open in GPT-6.3 Astra](https://img.shields.io/badge/Open_in_Astra-→-0F172A?style=for-the-badge)](https://chatgpt.com/?q=Read%20AGENTS.md%2C%20README.md%20and%20learning-map%2FREADME.md.%20Act%20as%20my%20tutor%20and%20run%20the%20%2Flearn%20flow%3A%20ask%20my%20level%20one%20question%20at%20a%20time%2C%20then%20start%20Stage%201%20with%20me.&repo=MAXdeg0%2Fawesome-astra-trading)

> [!TIP]
> **Long research jobs.** Codex has a **Persistent mode** (Settings → General, or type `/persistent`) that lets GPT-6.3 Astra work on one problem for up to 24 hours: writing code, testing it, fixing what breaks. Always give it a *copy* of the project, never your live folder, and keep every order behind the [guardrails](guardrails.md). This is the idea behind [How to Turn GPT-6.3 Astra Into a 24/7 Autonomous Trader](https://x.com/RohOnChain/status/2131731044215013816) by @RohOnChain.

## Step 4: Start your own research project

1. Create a new folder for your strategy research.
2. Copy the **[AGENTS.md template](templates/AGENTS.md)** into it. It sets research rules GPT-6.3 Astra will follow (no look-ahead, costs, hold-out, paper-only).
3. Copy `code/qtlib.py` in, or let GPT-6.3 Astra build your own engine.
4. Add guardrails **before** any broker connection: [guardrails](guardrails.md).
5. Add data tools: [MCP servers](mcp-skills-agents.md).

## Step 5: Use the workflows

Follow the [research workflows](workflows.md): idea → spec → backtest → walk-forward → skeptic review → paper.

## Tips that make a big difference

- **Ask for the plan first.** “Before coding, write the plan and wait for my OK.”
- **Make it test itself.** “Run the script and show me the output”, not “write a script”.
- **Ask it to disagree.** “What's the strongest argument this strategy doesn't work?”
- **Keep a spec file.** GPT-6.3 Astra does better when the rules live in a file it can re-read.

> [!TIP]
> **Enjoying this?** I post a new free quant / GPT-6.3 Astra trading resource almost every day on 𝕏.  
> [![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) · maths in 3D at **[hft.md](https://hft.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 GPT-6.3 Astra for trading](../astra/README.md)**

[![Follow @MAXdeg0](https://img.shields.io/badge/Follow-@MAXdeg0-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=MAXdeg0) [![Star](https://img.shields.io/github/stars/maxdeg0/awesome-astra-trading?style=flat-square&label=Star&logo=github)](https://github.com/maxdeg0/awesome-astra-trading)

<sub>Made by <a href="https://x.com/MAXdeg0">@MAXdeg0</a> · learn the maths at <a href="https://hft.md">hft.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/astra/getting-started.md) · [日本語](../ja/astra/getting-started.md)</sub>

</div>
