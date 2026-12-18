import protocols from "./protocols.json" with { type: "json" };
import { digest, validatePlan, metrics } from "./comparison.ts";

export const groups = [
  { title: "Dashboard", routes: ["overview"] },
  { title: "Trading", routes: ["positions", "orders", "journal"] },
  { title: "Strategien", routes: ["following", "manage", "versions"] },
  { title: "Portfolio", routes: ["allocation", "limits"] },
  {
    title: "Research",
    routes: [
      "archive",
      "comparison",
      "studies",
      "profiles",
      "lab",
      "portfolios",
      "execution",
      "strategies",
      "risk",
      "risk-lab",
      "selection",
      "trailing",
      "backtesting",
      "copy-replay",
      "regime",
      "research",
      "profitability",
      "intelligence",
    ],
  },
  { title: "Märkte", routes: ["quotes", "markets", "discovery", "smart-money"] },
  { title: "Einstellungen", routes: ["accounts", "system", "settings"] },
];

export const rules = ["Flexibel", "DD-Bremse", "Bestätigung 2×"] as const;
export type Rule = (typeof rules)[number];
export type StudyId = keyof typeof protocols;
export const studies: StudyId[] = ["p21", "p22"];
const day = 86_400_000;

export async function snapshot(
  id: StudyId,
  source: Parameters<typeof validatePlan>[0],
) {
  await validatePlan(source, id);
  const { plan } = source.protocol;
  const { archive, days, stamp } = source;
  if (
    !Number.isInteger(days) ||
    days < 1 ||
    days > plan.days ||
    archive.days !== Math.min(days, plan.split)
  )
    throw Error("Zeitraum fehlt");
  const rows = rules
    .filter((rule) => rule !== "DD-Bremse" || id === "p22")
    .map((rule) => {
      const name =
        rule === "Flexibel" && id === "p21" ? "Bestätigung flexibel" : rule;
      const matches = archive.rows.filter((row) => row.rule === name);
      const r = matches[0];
      if (
        matches.length !== 1 ||
        r.series.length !== archive.days + 1 ||
        r.series[0] !== 100 ||
        !r.series.every((v) => Number.isFinite(v) && v >= 0) ||
        !Number.isFinite(r.dd) ||
        r.dd < 0 ||
        !Number.isFinite(r.net) ||
        Math.abs(r.series.at(-1) / 100 - 1 - r.net) > 1e-7
      )
        throw Error("Ungültige Kontodaten");
      const quality = id === "p21" ? archive.incidents : r.gaps;
      if (!Number.isSafeInteger(quality) || quality < 0)
        throw Error("Vorfälle fehlen");
      return {
        rule,
        series: r.series,
        ...metrics(r.series),
        dd: r.dd,
        quality,
      };
    });
  return {
    id,
    rows,
    stamp,
    days,
    total: plan.days,
    start: plan.start,
    end: plan.start + day * (archive.days - 1),
    archiveDays: archive.days,
    manifest: plan.manifest,
    protocol: source.hash,
  };
}
export type Snapshot = Awaited<ReturnType<typeof snapshot>>;

export async function revision(
  rule: Rule,
  capital: number,
  reason: string,
  parent: string | null,
) {
  if (
    !rules.includes(rule) ||
    ![180, 200].includes(capital) ||
    !reason.trim() ||
    reason.length > 200
  )
    throw Error("Ungültiger Entwurf");
  const config = {
    schema: 1,
    status: "draft",
    reference: protocols.p22.sha,
    parent,
    strategy: "copy",
    rule,
    capital,
    currency: "EUR",
    reason: reason.trim(),
    execution: "paper",
    costs: { fees: true, slippage: true, funding: true, server: false },
    target: { monthlyAtLeast: 0.0618, drawdownBelow: 0.2 },
  };
  return { ...config, id: await digest(config) };
}
export type Revision = Awaited<ReturnType<typeof revision>>;

// Accept only the exact whitelisted draft schema and a continuous chain.
export async function restoreDrafts(input: unknown): Promise<Revision[]> {
  if (!Array.isArray(input) || !input.length || input.length > 100)
    throw Error("Ungültige Anzahl Revisionen");
  const history: Revision[] = [];
  for (const item of input) {
    const expected = await revision(
      item.rule,
      item.capital,
      item.reason,
      history.at(-1)?.id ?? null,
    );
    if ((await digest(item)) !== (await digest(expected)))
      throw Error("Ungültige Revision");
    history.push(expected);
  }
  return history;
}
