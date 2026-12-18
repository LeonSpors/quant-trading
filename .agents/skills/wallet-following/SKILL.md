---
name: wallet-following
description: Investigate wallet coverage, confirmation latency or source changes.
---

# Wallet Following

Read .agents/README.md first.

1. Trace gateway/following.py verify and sample, then gateway/realtime.py roster, poll and reconcile. Inspect gateway/selection.py Budget before changing polling.
2. Keep exactly 100 wallets. Count distinct observed sources, missing snapshots, duplicate trades and unresolved changes separately. Never interpret missing observations as flat positions.
3. Match public events to confirmations in timestamp order. Report sample size, median, p95 and fraction under two seconds separately from execution delay. Use anonymous source groups.
4. Exercise duplicates, partial reductions and missing updates with python -B -m unittest gateway.test_following gateway.test_realtime.
