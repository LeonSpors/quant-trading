import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { groups, revision, restoreDrafts } from "./gateway/ui/platform.ts";
import { minuteDD } from "./gateway/ui/comparison.ts";

const routes = groups.flatMap((group) => group.routes);
assert.equal(groups.length, 7);
assert.equal(new Set(routes).size, routes.length);
const app = readFileSync("gateway/ui/main.tsx", "utf8");
const paths = app.split("const paths = [")[1].split("];")[0];
assert.deepEqual(
  routes.sort(),
  [...paths.matchAll(/"([^"]+)"/g)].map((m) => m[1]).sort(),
);

const profiles = [];
for (const capital of [200, 180]) {
  const raw = JSON.parse(
    readFileSync("gateway/ui/eur-" + capital + ".json", "utf8"),
  );
  const [profile] = await restoreDrafts(raw);
  assert.equal(raw.length, 1);
  assert.equal(profile.capital, capital);
  assert.equal(profile.currency, "EUR");
  assert.equal(profile.execution, "paper");
  assert.equal(profile.status, "draft");
  assert.equal(profile.rule, "Flexibel");
  assert.equal(profile.parent, null);
  assert.deepEqual(profile.costs, {
    fees: true,
    slippage: true,
    funding: true,
    server: false,
  });
  await assert.rejects(
    restoreDrafts([{ ...profile, costs: { ...profile.costs, server: true } }]),
  );
  const { id, capital: amount, ...shared } = profile;
  profiles.push(shared);
}
assert.deepEqual(profiles[0], profiles[1]);

const first = await revision("Flexibel", 200, "Hauptszenario", null);
const second = await revision("Flexibel", 180, "Kapitalvergleich", first.id);
const history = [first, second];
assert.equal(first.costs.server, false);
assert.equal(first.status, "draft");
assert.deepEqual(
  await restoreDrafts(JSON.parse(JSON.stringify(history))),
  history,
);
await assert.rejects(restoreDrafts([second]));
await assert.rejects(restoreDrafts([first, { ...second, capital: 200 }]));
await assert.rejects(restoreDrafts([{ ...first, order: true }]));
await assert.rejects(revision("Flexibel", 100, "Kapitalvergleich", null));
await assert.rejects(revision("DD-Bremse", 180, " ", null));
assert.equal(minuteDD(null, null, false), null);
assert.throws(() => minuteDD(null, null, true));
console.log("Routing, draft history and missing drawdown checks passed");
