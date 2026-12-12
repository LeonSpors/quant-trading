# AGENTS.md: trading research project template

<!--
Copy this file into the root of your own strategy-research project and edit the brackets.
Template from awesome-astra-trading by @MAXdeg0: https://github.com/maxdeg0/awesome-astra-trading
-->

## Project
- Goal: [e.g. research a monthly trend-following strategy on 10 liquid ETFs]
- Markets: [US ETFs / NSE stocks / BTC & ETH perps]
- Stage: [research | paper | live-small]
- Owner's experience: [beginner / intermediate / advanced]

## Research rules (non-negotiable)
1. Signals use only information available at the time. Trades execute on the **next bar**.
2. Every trade pays costs: [10] bps equities, [20] bps crypto, plus borrow/funding where relevant.
3. Fundamentals/events are used from their **publication** date.
4. Universes are point-in-time, or survivorship bias is stated explicitly.
5. Keep an untouched hold-out: data after [YYYY-MM-DD] is not used for any decision until the final test.
6. Report net and gross results, full sample and hold-out, t-stat, max drawdown, turnover.
7. Record every variant tried in `research/log.md`.
8. Prefer simple, round parameters; show a parameter-sensitivity table before claiming an edge.

## Safety rules
- Never place live orders unless the environment variable `[TRADING_LIVE]=1` is set **and** I confirm in chat.
- Never write secrets into files or commands. Read keys from environment variables only.
- Max single order notional: [$500]. Max daily loss before stop: [2%].
- Ask before calling any broker or exchange tool.

## Conventions
- Data cache: `data/` (parquet). Code: `src/`. Research notes: `research/`. Results: `results/`.
- Python [3.11+], pandas, numpy; tests with pytest. Run tests before claiming something works.

## How to help me
- Plan first, then wait for my OK on anything bigger than a small change.
- Run code and show real output; never invent numbers.
- When a result looks too good, assume a bug and look for it.
- Argue the other side before I commit to a strategy.
