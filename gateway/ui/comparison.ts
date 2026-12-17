import locks from "./protocols.json" with { type: "json" };

const DAY = 86_400_000;
const hash = /^[a-f0-9]{64}$/;
type Source = {
  day: number;
  sha: string;
  funding: string;
  cohort: string;
  fills: number;
};
type Row = {
  dd: number;
  rule: string;
  series: number[];
  net: number;
  gaps: number;
  scaled: number;
};
type Period = {
  days: number;
  rows: Row[];
  incidents: number;
  variantCount: number;
};
type Study = {
  error: unknown;
  hash: string;
  stamp: number;
  protocol: {
    sha: string;
    code: Record<string, string>;
    plan: {
      start: number;
      split: number;
      days: number;
      rules: string[];
      manifest: string;
    };
  };
  sources: Source[];
  days: number;
  archive: Period;
  extra?: Period;
};

function requireData(ok: boolean, message: string) {
  if (!ok) throw new Error(message);
}

// The two pinned Python plans use sorted keys, ASCII escapes and decimal numbers.
export async function digest(value: unknown) {
  const json = JSON.stringify(value, (_, x) =>
    x && typeof x === "object" && !Array.isArray(x)
      ? Object.fromEntries(
          Object.keys(x)
            .sort()
            .map((k) => [k, x[k]]),
        )
      : x,
  ).replace(
    /[\u007f-\uffff]/g,
    (c) => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"),
  );
  const bytes = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(json),
  );
  return Array.from(new Uint8Array(bytes), (x) =>
    x.toString(16).padStart(2, "0"),
  ).join("");
}

export async function validatePlan(d: Study, id: keyof typeof locks) {
  const { plan, code, sha } = d.protocol;
  const name = id.toUpperCase();
  requireData(
    !d.error && Number.isSafeInteger(d.stamp),
    name + " meldet keinen gültigen Stand.",
  );
  requireData(
    sha === locks[id].sha &&
      d.hash === sha &&
      (await digest([plan, code])) === sha,
    name + " hat ein unbekanntes Prüfprotokoll.",
  );
}

async function validate(d: Study, id: keyof typeof locks) {
  await validatePlan(d, id);
  const { plan } = d.protocol;
  const name = id.toUpperCase();
  requireData(
    Number.isInteger(d.days) &&
      d.days > 0 &&
      d.days <= plan.days &&
      d.sources.length === d.days &&
      d.archive.days === Math.min(plan.split, d.days) &&
      (d.days > plan.split ? d.extra?.days === d.days - plan.split : !d.extra),
    name + " hat unvollständige Zeiträume.",
  );
  return d.sources.map((s, i) => {
    requireData(
      s.day === plan.start + DAY * i &&
        Number.isSafeInteger(s.fills) &&
        s.fills > 0 &&
        [s.sha, s.funding, s.cohort].every(
          (v) => typeof v === "string" && hash.test(v),
        ),
      name + " hat eine ungültige Quelle an Tag " + (i + 1) + ".",
    );
    return [s.day, s.sha, s.funding, s.cohort, s.fills];
  });
}

function account(period: Period, rule: string) {
  const rows = period.rows.filter((r) => r.rule === rule);
  const r = rows[0];
  requireData(
    rows.length === 1 &&
      r.series.length === period.days + 1 &&
      r.series[0] === 100 &&
      r.series.every((v) => Number.isFinite(v) && v >= 0) &&
      Number.isFinite(r.net) &&
      Math.abs(r.series.at(-1) / 100 - 1 - r.net) <= 1e-7,
    "Unvollständige oder widersprüchliche Kontokurve für " + rule + ".",
  );
  return r;
}

export function metrics(series: number[]) {
  let peak = 100,
    closeDD = 0;
  for (const equity of series) {
    peak = Math.max(peak, equity);
    closeDD = Math.max(closeDD, 1 - equity / peak);
  }
  const days = series.length - 1,
    factor = series.at(-1) / 100;
  return {
    net: factor - 1,
    monthly: days >= 30 ? factor ** (365 / (12 * days)) - 1 : null,
    closeDD,
  };
}

export function minuteDD(left: number, right: number, samePeriod: boolean) {
  if (!samePeriod) return null;
  requireData(
    Number.isFinite(left) &&
      Number.isFinite(right) &&
      left >= 0 &&
      right >= 0 &&
      Math.abs(left - right) <= 1e-7,
    "Minuten-Drawdown fehlt oder weicht ab.",
  );
  return left;
}

export async function compareStudies(left: Study, right: Study) {
  const [a, b] = await Promise.all([
    validate(left, "p21"),
    validate(right, "p22"),
  ]);
  const count = Math.min(a.length, b.length);
  for (let i = 0; i < count; i++) {
    requireData(
      JSON.stringify(a[i]) === JSON.stringify(b[i]),
      "Abweichung bei Quelle, Funding, Wallet-Gruppe oder Fills an Tag " +
        (i + 1) +
        ".",
    );
  }
  const periods = [];
  for (const key of ["archive", "extra"] as const) {
    const x = left[key],
      y = right[key];
    if (!x || !y) continue;
    const days = Math.min(x.days, y.days);
    requireData(
      days > 0 &&
        Number.isSafeInteger(x.incidents) &&
        x.incidents >= 0 &&
        Number.isSafeInteger(x.variantCount) &&
        x.variantCount > 0,
      "Qualitätsangaben für P21 fehlen.",
    );
    const offset = key === "archive" ? 0 : left.protocol.plan.split;
    const rows = [
      ["Bestätigung 2×", "Bestätigung 2×"],
      ["Bestätigung flexibel", "Flexibel"],
    ].map(([first, second]) => {
      const l = account(x, first),
        r = account(y, second);
      requireData(
        Number.isSafeInteger(r.gaps) && r.gaps >= 0,
        "Qualitätsangaben für P22 fehlen.",
      );
      const series = l.series.slice(0, days + 1);
      const mismatch = series.findIndex(
        (v, i) => Math.abs(v - r.series[i]) > 1e-6,
      );
      requireData(
        mismatch < 0,
        second + " weicht an Tag " + (offset + mismatch) + " ab.",
      );
      return {
        rule: second,
        ...metrics(series),
        gaps: r.gaps,
        dd: minuteDD(l.dd, r.dd, x.days === y.days),
      };
    });
    const brake = account(y, "DD-Bremse");
    requireData(
      Number.isSafeInteger(brake.scaled) && brake.scaled >= 0,
      "Angaben zur Risikobremse fehlen.",
    );
    const control = rows.find((row) => row.rule === "Flexibel");
    const risk = metrics(brake.series.slice(0, days + 1));
    periods.push({
      risk: {
        ...risk,
        dd: minuteDD(brake.dd, brake.dd, y.days === days),
        delta: risk.net - control.net,
        scaled: y.days === days ? brake.scaled : null,
      },
      key,
      days,
      start: a[offset][0] as number,
      end: a[offset + days - 1][0] as number,
      rows,
      incidents: x.incidents,
      variants: x.variantCount,
      leftDays: x.days,
      rightDays: y.days,
      dataHash: await digest(a.slice(offset, offset + days)),
      curveHash: await digest([
        ...rows.map((r) => account(y, r.rule).series.slice(0, days + 1)),
        brake.series.slice(0, days + 1),
      ]),
    });
  }
  return {
    count,
    periods,
    stamps: [left.stamp, right.stamp],
    rules: right.protocol.plan.rules.length,
  };
}

export type Comparison = Awaited<ReturnType<typeof compareStudies>>;
