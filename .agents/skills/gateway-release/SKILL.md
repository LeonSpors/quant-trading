---
name: gateway-release
description: Prepare a PR or perform an explicitly authorized gateway release.
---

# Gateway Release

Read .agents/README.md first.

1. Check git status, diff, tests and gh api user. Require LeonSpors. Use authenticated gh directly for all writes to LeonSpors/quant-trading, including git blobs, trees, commits and refs. Use concise English Add, Fix or Update subjects. Verify authors, tree, checks and performed_via_github_app after publication.
2. Treat merge and deployment as separate permissions. For authorized operations use Kuberlane on quant in namespace quant. Check current release, manifest, gateway health and all 19 historical worker UIDs and restart counts. Stop on unexpected drift.
3. Preserve rollback manifest, accounts, positions and studies. Use read-only database access with query_only. Verify recovery on a copy and compare local and remote build hashes.
4. Roll out only the approved gateway. Verify readiness, ledger continuity, 100 wallets and unchanged workers. On regression restore the prior gateway manifest within authorization. Report revision, UTC observation window and rollback status.
