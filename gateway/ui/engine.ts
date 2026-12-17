import { metrics } from "./comparison.ts";
import { rules, type Snapshot } from "./platform.ts";

type Account = {
  series: number[];
  minuteDD: number | null;
  gross: number;
  fees: number;
  slip: number;
  funding: number;
  operations: number;
  exposedMinutes: number;
  missed: number;
  scaled: number;
  closed: number;
  open: number;
};

function check(valid: boolean) {
  if (!valid) throw Error("P23-Bericht ungültig");
}
const count = (n: number) => Number.isSafeInteger(n) && n >= 0;
const hash = (s: string) => typeof s === "string" && /^[a-f0-9]{64}$/.test(s);

type Costs = { gross: number; fees: number; slip: number; funding: number };
type WindowStats = Costs & {
  initialUSD: number;
  net: number;
  dailyDD: number;
  closed: number;
  scaled: number;
  exposedMinutes: number;
};

function checkPeriod(r: Omit<WindowStats, "initialUSD">, days: number) {
  check(
    [r.gross, r.fees, r.slip, r.funding, r.net, r.dailyDD].every(Number.isFinite) &&
      [r.closed, r.scaled, r.exposedMinutes].every(count) &&
      r.exposedMinutes <= days * 1440 &&
      r.dailyDD >= 0 && r.dailyDD <= 1 &&
      r.fees >= 0 && r.slip >= 0 &&
      Math.abs(r.gross - r.fees - r.slip - r.funding - r.net) < 1e-6,
  );
}

type Diagnostics = {
  shortNet?: number;
  shortCount?: number;
  winners: number;
  positive: number;
  topTwo: number;
  topWallet: number;
  realized: number;
  observedDD: number;
  halved: number;
  quartered: number;
  gapRuns: number;
};

type Scenario = Partial<Costs> & {
  diagnostics?: Diagnostics;
  continuation?: WindowStats;
  after120?: WindowStats;
  extension?: WindowStats;
  eur: number;
  rule: string;
  net: number;
  dailyDD: number;
  closed: number;
  open: number;
  scaled: number;
  exposedMinutes: number;
};
type Paper = { stream?: { mode: "paper"; verifiedMinutes: number; version: string }; sourceHash?: string; version: string; usdPerEUR: number; rows: Scenario[] };

export async function engineSnapshot(envelope: unknown) {
  const { payload, sha256 } = envelope as Record<string, string>;
  check(
    typeof payload === "string" && payload.length <= 131072 && hash(sha256),
  );
  const sum = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(payload),
  );
  check(
    Array.from(new Uint8Array(sum), (b) =>
      b.toString(16).padStart(2, "0"),
    ).join("") === sha256,
  );
  const {
    schema,
    paper,
    version,
    inputHash,
    days,
    start,
    accounts,
    signals,
    confirmed,
    missing,
    fills,
  } = JSON.parse(payload);
  check(schema === "p23.archive.v1" && hash(version) && hash(inputHash));
  check(
    start === Date.UTC(2025, 10, 18) && count(days) && days > 0 && days <= 365,
  );
  check(
    [signals, confirmed, missing, fills].every(count) &&
      confirmed <= signals &&
      fills > 0,
  );
  check(Object.keys(accounts).length === rules.length);
  if (paper !== undefined) {
    check(
      hash(paper.version) &&
        paper.usdPerEUR === 1.1593 &&
        Array.isArray(paper.rows) &&
        paper.rows.length === 6,
    );
    const detailed = paper.rows.some((r: Scenario) => r.gross !== undefined);
    const enhanced = paper.sourceHash !== undefined;
    if (enhanced) check(hash(paper.sourceHash) && detailed);
    const streamed = paper.stream !== undefined;
    if (streamed) {
      check(enhanced && paper.stream.mode === "paper" &&
            paper.stream.verifiedMinutes === days * 1440 && hash(paper.stream.version));
    }
    const seen = new Set<string>();
    for (const r of paper.rows) {
      check(
        [180, 200].includes(r.eur) &&
          ["Flexibel", "Wallet-Limit", "DD-Bremse"].includes(r.rule),
      );
      check(
        [r.closed, r.open, r.scaled, r.exposedMinutes].every(count) &&
          r.open <= 1 &&
          Number.isFinite(r.net) &&
          Number.isFinite(r.dailyDD) &&
          r.dailyDD >= 0,
      );
      check(r.scaled <= r.closed + r.open && r.exposedMinutes <= days * 1440);
      if (detailed) checkPeriod(r, days);
      check((r.extension !== undefined) === (detailed && days > 30));
      check((r.continuation !== undefined) === (enhanced && days > 60));
      check((r.after120 !== undefined) === (streamed && days > 120));
      check((r.diagnostics !== undefined) === enhanced);
      if (streamed) {
        check(Number.isFinite(r.diagnostics.shortNet) &&
              count(r.diagnostics.shortCount) && r.diagnostics.shortCount <= r.closed);
      }
      if (enhanced) {
        const d: Diagnostics = r.diagnostics;
        check(
          [d.winners, d.halved, d.quartered, d.gapRuns].every(count) &&
          [d.positive, d.topTwo, d.topWallet, d.realized, d.observedDD].every(Number.isFinite) &&
          d.winners <= r.closed && d.gapRuns <= r.exposedMinutes &&
          Boolean(d.gapRuns) === Boolean(r.exposedMinutes) &&
          (d.winners > 0) === (d.positive > 0) &&
          d.topTwo >= 0 && d.topTwo <= d.positive + 1e-8 &&
          d.topWallet >= 0 && d.topWallet <= d.positive + 1e-8 &&
          d.observedDD >= r.dailyDD - 1e-8 && d.observedDD <= 1 &&
          d.halved + d.quartered === (r.rule === "DD-Bremse" ? r.scaled : 0) &&
          (!d.halved || d.observedDD >= 0.1) &&
          (!d.quartered || d.observedDD >= 0.15)
        );
      }
      for (const [w, offset] of [[r.extension, 30], [r.continuation, 60], [r.after120, 120]] as const) {
        if (w === undefined) continue;
        checkPeriod(w, days - offset);
        check(
          Number.isFinite(w.initialUSD) && w.initialUSD > 0 &&
            w.closed <= r.closed && w.scaled <= r.scaled &&
            w.exposedMinutes <= r.exposedMinutes &&
            Math.abs(w.initialUSD + w.net - (r.eur * paper.usdPerEUR + r.net)) < 1e-6,
        );
      }
      seen.add(r.eur + r.rule);
    }
    check(seen.size === 6);
  }
  const rows = rules.map((rule) => {
    const a: Account = accounts[rule];
    const {
      series,
      minuteDD,
      exposedMinutes,
      gross,
      fees,
      slip,
      funding,
      operations,
    } = a;
    check(
      Array.isArray(series) &&
        series.length === days + 1 &&
        series[0] === 100 &&
        series.every((n) => Number.isFinite(n) && n >= 0),
    );
    check(
      [exposedMinutes, a.missed, a.scaled, a.closed, a.open].every(count) &&
        a.open <= 1 &&
        a.scaled <= a.closed + a.open &&
        exposedMinutes <= days * 1440,
    );
    check(
      [gross, fees, slip, funding, operations].every(Number.isFinite) &&
        fees >= 0 &&
        slip >= 0 &&
        operations >= 0 &&
        operations <= (days * 12) / 365 + 1e-8,
    );
    check(
      Math.abs(
        Math.max(0, 100 + gross - fees - slip - funding - operations) -
          series.at(-1),
      ) < 1e-6,
    );
    const stats = metrics(series);
    check(
      exposedMinutes > 0
        ? minuteDD === null
        : Number.isFinite(minuteDD) && minuteDD + 1e-10 >= stats.closeDD,
    );
    return {
      rule,
      series,
      ...stats,
      dd: minuteDD,
      quality: exposedMinutes,
      account: a,
    };
  });
  return {
    id: "p23" as const,
    paper: paper as Paper | undefined,
    rows,
    archiveDays: days as number,
    start: start as number,
    end: start + (days - 1) * 86400000,
    version: version as string,
    inputHash: inputHash as string,
    signals: signals as number,
    confirmed: confirmed as number,
    missing: missing as number,
    fills: fills as number,
  };
}
export type EngineSnapshot = Awaited<ReturnType<typeof engineSnapshot>>;
export type ArchiveData = Snapshot | EngineSnapshot;
