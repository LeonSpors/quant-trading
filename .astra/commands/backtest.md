---
description: Turn a trading idea into a written spec and an honest backtest using code/qtlib.py
argument-hint: "<your idea in one sentence>"
---

Idea: $ARGUMENTS

1. Read `backtesting/checklist.md` and `code/qtlib.py`.
2. Turn the idea into a one-page spec by asking me, one at a time, only the questions you can't answer sensibly yourself: universe, signal formula, entry/exit, sizing, rebalance frequency, costs, benchmark, and what result would make me reject it. Write the spec to `research/<short-name>-spec.md`.
3. Implement it as `code/strategies/<short_name>.py` following the style of the existing scripts (`base_args`, `load_prices`, `backtest`, `report`, `--synthetic`).
4. Run it with `--synthetic` first (it should NOT look great on random data; if it does, find the bug), then with real data if internet is available.
5. Show the results table and interpret it: net vs gross, hold-out vs full, t-stat, drawdown, turnover.
6. Go through the checklist and list anything that fails. Suggest the next 3 robustness tests.

Never use future data. Execute on the next bar. Always include costs.
