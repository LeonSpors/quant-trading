# Scheduled paper results

Run the collector with the gateway image and the checked-out gateway, code, p23 and p24 directories mounted under /job. Keep private files outside the release. The service expects the existing Compose network and Linux with systemd. Set RELEASE to the absolute release directory and IMAGE to its immutable local tag in /etc/quant-results.conf.

Set REPORT_ROOT in the same file to select a private directory for this release. The default remains /opt/quant-private/p24. For an upgrade, copy the last valid current.json into the candidate reports directory to preserve the source and regression checks. Leave the old directory intact for rollback.

Stage the approved dashboard.json under REPORT_ROOT/inbox with read access for group 10001. Give UID 10001 write access only to the sibling reports directory. Run the service command first with a temporary writable tmpfs at /tmp, without the reports mount and with /job/p24/verify.py as the script. It reads both real exports once and checks the authenticated endpoint and failure handling.

Install both units, reload systemd, run the service once and inspect its exit status before enabling the timer. Mount reports read-only at /run/p23 on the gateway with P23_REPORT_DIR=/run/p23. Check /p24/results after login. The 15-minute interval starts after completion. A failed audit preserves current.json. Process termination or missed runs cause a stale warning after 45 minutes. Keep current.json and previous.json with the inbox and release during migration. Stop the old timer before enabling a replacement.

The collector checks the complete P21 and P22 archives and their shared controls. It verifies the control curves over the paper window against P22. For a paper stream report it checks the runtime module checksum against the release. For enhanced reports it also matches the ordered UTC dates, archive checksums, funding, cohorts, wallet counts and fill counts against both exports. Its duration changes only when a new approved paper report is staged by atomic rename. Changed source histories and shorter windows require manual review. Only progress is published for forward studies. Closing drawdowns do not measure intraday risk.

For rollback disable the timer, wait for the service to finish and restore the previous gateway image and read-only report mount. Keep worker services and their volumes untouched.
