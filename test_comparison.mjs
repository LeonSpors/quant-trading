// Read two approved exports in memory. Never print ledgers or forward data.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { snapshot } from "./gateway/ui/platform.ts";
import { compareStudies, metrics, minuteDD } from "./gateway/ui/comparison.ts";

const files = process.argv.slice(2);
assert.ok(
  files.length === 0 || files.length === 2,
  "Expected P21 and P22 exports",
);
const [left, right] = files.length
  ? files.map((path) => JSON.parse(readFileSync(path, "utf8")))
  : JSON.parse(readFileSync(0, "utf8"));
for (const [id, source] of [
  ["p21", left],
  ["p22", right],
]) {
  const view = await snapshot(id, source);
  assert.equal(view.archiveDays, source.archive.days);
  assert.equal(view.rows.length, id === "p21" ? 2 : 3);
  assert.equal("forward" in view, false);
  assert.equal("sources" in view, false);
  await assert.rejects(snapshot(id, { ...source, error: "unavailable" }));
  const dd = view.rows[0].dd;
  assert.equal(minuteDD(dd, dd, true), dd);
  assert.throws(() => minuteDD(dd, dd + 1e-4, true));
}
const result = await compareStudies(left, right);
assert.equal(result.count, Math.min(left.days, right.days));
assert.equal(
  result.periods.reduce((sum, p) => sum + p.days, 0),
  result.count,
);
for (const p of result.periods) {
  assert.equal(p.rows.length, 2);
  assert.equal(
    p.risk.dd,
    p.days === right[p.key].days
      ? right[p.key].rows.find((r) => r.rule === "DD-Bremse").dd
      : null,
  );
  assert.equal(p.end - p.start, (p.days - 1) * 86400000);
  for (const r of p.rows) {
    const source = right[p.key].rows.find((v) => v.rule === r.rule);
    assert.equal(r.dd === null, left[p.key].days !== right[p.key].days);
    if (r.dd !== null) assert.ok(Math.abs(r.dd - source.dd) <= 1e-7);
    assert.equal(r.monthly === null, p.days < 30);
    assert.ok(Math.abs(r.net - (source.series[p.days] / 100 - 1)) < 1e-7);
    assert.equal(metrics(source.series.slice(0, 30)).monthly, null);
  }
  console.log(p.key, p.days, "matching days");
}

async function rejects(change, message) {
  const copy = structuredClone(right);
  change(copy);
  await assert.rejects(compareStudies(left, copy), message);
}
await rejects((d) => d.sources.pop(), /Zeiträume/);
await rejects((d) => delete d.sources[0].cohort, /Quelle/);
await rejects((d) => d.protocol.plan.rules.reverse(), /Prüfprotokoll/);
await rejects(
  (d) => d.archive.rows.find((r) => r.rule === "Flexibel").series.pop(),
  /Kontokurve/,
);
if (result.count > 1) {
  await rejects((d) => (d.sources[0].sha = d.sources[1].sha), /Abweichung/);
}
console.log("Comparison checks passed");
