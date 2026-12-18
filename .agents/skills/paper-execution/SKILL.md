---
name: paper-execution
description: Investigate real-time paper entries, exits, quote depth and recovery.
---

# Paper Execution

Read .agents/README.md first.

1. Trace gateway/realtime.py candidate, frame_for and run through p28/books.py offer and gateway/portfolio.py. Separate event, confirmation, quote and ledger timestamps.
2. Use the first executable real quote strictly after confirmation. Check venue, side, freshness and cumulative depth at requested size. Reject stale or insufficient books. Record missing quotes without interpolation or invented fills.
3. Separate observation gaps, price gaps, unresolved changes, reductions and protective exits. Keep risk exits active during entry pauses.
4. Run python -B -m unittest gateway.test_realtime gateway.test_portfolio. Test delayed books and duplicate events. Verify restart on an isolated copy preserves positions and avoids duplicate fills.
