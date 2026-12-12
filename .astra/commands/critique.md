---
description: Hostile quant review of a backtest, script or strategy spec
argument-hint: "<path to file>"
---

Review `$ARGUMENTS` as a skeptical portfolio manager at a quant fund who has seen hundreds of backtests fail live.

1. Read the file and anything it imports. Read `backtesting/pitfalls.md` and `backtesting/checklist.md`.
2. Check for each of the 12 pitfalls. Cite exact line numbers for problems in code.
3. If it's runnable, run it (with `--synthetic` first) and look at net vs gross and hold-out vs full sample.
4. Output:
   - **Verdict:** pass / fix / reject
   - **Top issues** ranked by severity, each with the fix
   - **The 3 tests to run next**, and implement the first one if I agree.

Be direct, not polite. Do not invent results; run code to get numbers.
