import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { engineSnapshot } from "./gateway/ui/engine.ts";

const envelope = JSON.parse(readFileSync(process.argv[2], "utf8"));
const report = await engineSnapshot(envelope);
assert.equal(report.rows.length, 3);
assert.equal(report.id, "p23");
for (const row of report.rows) {
  assert.equal(row.dd === null, row.account.exposedMinutes > 0);
  assert.equal(row.monthly === null, report.archiveDays < 30);
}
await assert.rejects(
  engineSnapshot({ ...envelope, payload: envelope.payload + " " }),
);
for (const change of [
  (a) => a.series.pop(),
  (a) => (a.fees += 1),
  (a) => (a.minuteDD = a.minuteDD === null ? 0 : null),
]) {
  const data = JSON.parse(envelope.payload);
  change(data.accounts.Flexibel);
  const payload = JSON.stringify(data);
  const sha256 = createHash("sha256").update(payload).digest("hex");
  await assert.rejects(engineSnapshot({ payload, sha256 }));
}
if (report.paper?.rows[0].gross !== undefined) {
  const hasExtension = report.archiveDays > 30;
  const mutations = [
    (r) => (r.fees += 1),
    (r) => (r.net += 1),
  ];
  if (hasExtension) {
    mutations.push(
      (r) => delete r.extension,
      (r) => (r.extension.initialUSD += 1),
      (r) => (r.extension.slip += 1),
    );
  }
  if (report.paper.sourceHash) {
    mutations.push(
      (r) => (r.diagnostics.topTwo = r.diagnostics.positive + 1),
      (r) => (r.diagnostics.halved += 1),
      (r) => (r.diagnostics.gapRuns = r.exposedMinutes + 1),
    );
    if (report.archiveDays > 60) {
      mutations.push(
        (r) => delete r.continuation,
        (r) => (r.continuation.initialUSD += 1),
      );
    }
  }
  if (report.paper.stream) {
    mutations.push((r) => (r.diagnostics.shortCount = r.closed + 1));
    if (report.archiveDays > 120) {
      mutations.push(
        (r) => delete r.after120,
        (r) => (r.after120.funding += 1),
      );
    }
    const data = JSON.parse(envelope.payload);
    data.paper.stream.mode = "live";
    const payload = JSON.stringify(data);
    const sha256 = createHash("sha256").update(payload).digest("hex");
    await assert.rejects(engineSnapshot({ payload, sha256 }));
  }
  for (const change of mutations) {
    const data = JSON.parse(envelope.payload);
    change(data.paper.rows[0]);
    const payload = JSON.stringify(data);
    const sha256 = createHash("sha256").update(payload).digest("hex");
    await assert.rejects(engineSnapshot({ payload, sha256 }));
  }
}
console.log("Dashboard contract passed", report.archiveDays);
