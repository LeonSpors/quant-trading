---
name: paper-analysis
description: Measure fees, waiting costs, drawdown and paper performance by source.
---

# Paper Analysis

Read .agents/README.md first.

1. Trace gateway/selection.py closed and summary against gateway/portfolio.py. Use released observations only. Align before and after windows in UTC and label partial windows as operational.
2. Split event to confirmation and confirmation to execution. Report counts, missing values, median and p95. Measure adverse waiting movement as fill minus reference for buys and the reverse for sells, times quantity. Exclude incompatible pre-P51 buy references.
3. Reconcile gross to net with fees, funding and execution costs. Show spread and waiting attribution separately when already embedded in fills. Separate open exposure, gap exits, unique signals, copies and top source share.
4. Compute maximum drawdown from running equity peaks including open marks. Use completed UTC days for returns. After at least 30 complete days compute monthly equivalent as (ending equity / starting equity) ** (30 / days) - 1 for positive equity without flows. Report each venue and capital separately.
