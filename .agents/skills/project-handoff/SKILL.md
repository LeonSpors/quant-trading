---
name: project-handoff
description: Start a fresh session or hand off unfinished quant work.
---

# Project Handoff

Read .agents/README.md first.

1. Read AGENTS.md. Check git status -sb and git log -3 --oneline. Compare the incoming revision and scope with the checkout before editing.
2. Locate P48 in gateway/realtime.py and P49 through P51 in gateway/selection.py and realtime.py. Check existing tests before assigning a new phase.
3. Separate merged code, deployed revision and observed behavior. Mark remote state unknown without an authorized check.
4. Return a private handoff with scope, branch, revision, PR, changed paths, tests, release and rollback status, UTC windows, sample sizes, caveats, pending decisions and next authorized action. Remove identifiers and secrets. Carry forward paper limits.
