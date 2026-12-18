---
name: project-map
description: Trace dependencies or estimate change impact using the repository graph.
---

# Project Map

Read .agents/README.md first.

1. Read .agents/graph/README.md and run its example with the target path.
2. Follow incoming and outgoing edges. Resolve duplicate labels by file and line. Check sibling tests and confirm each candidate with git grep -n and current source.
3. Check inventoryOnly for configuration and documentation. Search dynamic routes, snapshots and UI field names separately.
4. Return verified paths, callers, consumers and relevant tests. Flag stale or ambiguous edges.
