---
name: forward-selection
description: Review strategy and wallet ranking or compare filters out of sample.
---

# Forward Selection

Read .agents/README.md first.

1. Read gateway/selection.py expand, closed and rank plus gateway/test_selection.py. Recheck the current thresholds. Reproduce the initial screen of ten closures across three past UTC days, split windows and results excluding the best two wins.
2. Rank by realized net results after costs. Group correlated copies by signal and source. Report concentration, drawdown, missing data and rejected candidates. Keep the roster fixed.
3. Compare cost filters and holding rules independently against a frozen baseline. Always allow protective exits. Count every variant and evaluate subsequent unseen observations only.
4. Run python -B -m unittest gateway.test_selection. Report insufficient evidence explicitly. A screen never authorizes trading.
