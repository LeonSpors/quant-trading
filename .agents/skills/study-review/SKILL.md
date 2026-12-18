---
name: study-review
description: Design or audit studies, backtests and local regression tests.
---

# Study Review

Read .agents/README.md first.

1. Read backtesting/checklist.md and code/qtlib.py. Define hypothesis, universe, bias risks, baseline, hold-out and variant count before inspection. Keep sealed data closed.
2. Start offline with a matching code/strategies script using --synthetic. Use lag=1 and charge each turnover unit 10 bps or 20 bps for crypto. Verify timing and costs with a small deterministic example.
3. Use report() for gross and net over full and hold-out samples. Discuss overfitting and approximate t-stat as Sharpe times square root of years.
4. Match code/*_study.py to its test module. Run focused tests on fixtures and record commands, failures and limitations. Preserve historical study outputs.
