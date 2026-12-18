---
name: dashboard-security
description: Review private dashboard behavior, account connections and access controls.
---

# Dashboard Security

Read .agents/README.md first.

1. Read gateway/README.md and trace gateway/app.py and connections.py into gateway/ui/connections.tsx and tracking.tsx.
2. Verify authentication, ownership, session expiry and authorization for changes with fake accounts. Keep credentials outside logs, responses, browser storage and fixtures. Keep the decryption key outside the gateway.
3. Keep private balances separate from virtual capital. Preserve hidden EU controls and separate optional testnet flows. Check missing and stale data displays.
4. Run python -B -m unittest gateway.test_connections gateway.test_gateway. With dependencies installed run npm run build in gateway/ui. Report access failures without private payloads.
