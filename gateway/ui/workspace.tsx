import React, { useEffect, useState } from "react";
import {
  ArrowUpRight,
  RefreshCw,
  ShieldCheck,
  GitBranch,
  Download,
  Plus,
} from "lucide-react";
import {
  studies,
  snapshot,
  rules,
  revision,
  restoreDrafts,
  type Rule,
  type Revision,
  type StudyId,
} from "./platform";
import {
  engineSnapshot,
  type ArchiveData,
  type EngineSnapshot,
} from "./engine";
import mainProfile from "./eur-200.json";
import comparisonProfile from "./eur-180.json";
import { ReportStatus, type Results } from "./results";
import "./workspace.css";

const format = (n: number) =>
  n.toLocaleString("de-DE", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
const percent = (n: number | null) =>
  n === null ? "—" : format(n * 100) + " %";
const day = (ms: number) => new Date(ms).toISOString().slice(0, 10);
const stamp = (ms: number) =>
  new Date(ms).toISOString().slice(0, 16).replace("T", " ");

const runs = [...studies, "p23"] as const;
const runName = (id: string, data?: ArchiveData) =>
  data?.id === "p23" && data.paper?.sourceHash
    ? data.paper.stream ? "P26" : "P25"
    : id.toUpperCase();
type Run = (typeof runs)[number];

async function load(id: Run, signal: AbortSignal) {
  const res = await fetch("/" + id + "/data", { signal, cache: "no-store" });
  if (res.redirected) location.replace("/login");
  if (id === "p23" && res.status === 404) return null;
  if (!res.ok || res.redirected) throw Error();
  if (id === "p23") return engineSnapshot(await res.json());
  return snapshot(id, await res.json());
}

export function Overview({
  drafts,
  results: status,
}: {
  drafts: Revision[];
  results: Results;
}) {
  const [unavailable, setUnavailable] = useState<Run[]>([]);
  const [results, setResults] = useState<Partial<Record<Run, ArchiveData>>>({});
  const [selected, select] = useState<Run>("p23");
  const [rule, choose] = useState<Rule>("Flexibel");
  const [request, retry] = useState(0);
  const [loading, busy] = useState(true);
  useEffect(() => {
    const controller = new AbortController();
    busy(true);
    const timeout = setTimeout(() => controller.abort(), 30000);
    Promise.allSettled(runs.map((id) => load(id, controller.signal))).then(
      (all) => {
        clearTimeout(timeout);
        if (controller.signal.aborted && controller.signal.reason === "unmount")
          return;
        const next: Partial<Record<Run, ArchiveData>> = {};
        const failures: Run[] = [];
        all.forEach((result, i) => {
          if (result.status === "rejected") failures.push(runs[i]);
          else if (result.value) next[result.value.id] = result.value;
        });
        setUnavailable(failures);
        setResults(next);
        busy(false);
      },
    );
    return () => {
      clearTimeout(timeout);
      controller.abort("unmount");
    };
  }, [request, status.batch?.paperHash]);
  const active = results[selected] ?? results.p23 ?? results.p22 ?? results.p21;
  const draft = drafts.at(-1);
  return (
    <>
      <ReportStatus results={status} />
      <div className="qp-tools">
        <div className="qp-toggle" aria-label="Archivlauf">
          {runs
            .filter((id) => id !== "p23" || results.p23)
            .map((id) => (
              <button
                key={id}
                disabled={loading || !results[id]}
                aria-pressed={active?.id === id}
                onClick={() => {
                  select(id);
                  choose("Flexibel");
                }}
              >
                {runName(id, results[id])} ·{" "}
                {id === "p21"
                  ? "Referenz"
                  : id === "p22"
                    ? "Validierung"
                    : "Paper-Engine"}
              </button>
            ))}
        </div>
        <button
          className="qp-refresh"
          onClick={() => {
            status.refresh();
            retry(request + 1);
          }}
          disabled={loading}
        >
          <RefreshCw size={14} /> {loading ? "Lade Archiv …" : "Aktualisieren"}
        </button>
      </div>
      {!loading &&
        unavailable.map((id) => (
          <p className="warn" role="alert" key={id}>
            {id.toUpperCase()} ist nicht erreichbar oder hat ungültige Daten.
            Bitte Protokoll prüfen.
          </p>
        ))}
      {active && !loading && (
        <Archive key={active.id} data={active} rule={rule} choose={choose} />
      )}
      <div className="qp-links">
        <a href="#comparison">
          <ShieldCheck size={19} />
          <span>
            <b>Exporte vergleichen</b>
            Quellen, Wallets und Kontrollkurven prüfen
          </span>
          <ArrowUpRight size={17} />
        </a>
        <a href="#profiles">
          <GitBranch size={19} />
          <span>
            <b>
              {draft
                ? "Entwurf · Revision " + drafts.length
                : "Strategieprofil anlegen"}
            </b>
            {draft
              ? draft.rule + " · " + draft.capital + " €"
              : "200 € oder 180 € · ohne Serverkosten"}
          </span>
          <ArrowUpRight size={17} />
        </a>
      </div>
    </>
  );
}

function EngineLedger({ data, rule }: { data: EngineSnapshot; rule: Rule }) {
  const a = data.rows.find((r) => r.rule === rule).account;
  return (
    <section className="qp-book">
      <div className="qp-tools">
        <h2>Paper-Konto · {rule}</h2>
        <small>{data.archiveDays} Tage lokal mit P21 und P22 geprüft</small>
      </div>
      <p>
        {data.fills.toLocaleString("de-DE")} Fill-Zeilen · {data.signals}{" "}
        Signale · {data.confirmed} bestätigt · {data.missing} Datenlücken bei
        Signalen
      </p>
      <div className="qp-ledger">
        {[
          ["Brutto inkl. offen", a.gross],
          ["Gebühren", -a.fees],
          ["Slippage", -a.slip],
          ["Funding", -a.funding],
          ["Betrieb", -a.operations],
          ["Netto", a.series.at(-1) - 100],
        ].map(([label, n]) => (
          <span key={label}>
            {label}
            <b>{format(Number(n) || 0)} $</b>
          </span>
        ))}
      </div>
      <p>
        {a.closed} geschlossen · {a.open} offen · {a.scaled} gebremste Einstiege
        · {a.missed} Einstiegsminuten mit Datenlücke
      </p>
      <details>
        <summary>Prüfnachweis</summary>
        <p>
          P21 prüft Flexibel und Bestätigung 2×. P22 prüft alle drei Regeln.
          Keine Forward-Ergebnisse.
        </p>
        <p>Engine · {data.version}</p>
        <p>Tagesdaten · {data.inputHash}</p>
      </details>
    </section>
  );
}

function ScenarioTable({ data }: { data: EngineSnapshot }) {
  const [period, selectPeriod] = useState<0 | 30 | 60 | 120>(0);
  const p = data.paper;
  if (!p) return null;
  const extended = p.rows.every((r) => r.extension !== undefined);
  const continued = p.rows.every((r) => r.continuation !== undefined);
  const latest = p.rows.every((r) => r.after120 !== undefined);
  const offset = period === 120 && latest ? 120 :
    period === 60 && continued ? 60 : period === 30 && extended ? 30 : 0;
  const length = data.archiveDays - offset;
  const rows = p.rows.map((r) => ({
    ...r,
    initialUSD: r.eur * p.usdPerEUR,
    ...(offset === 120 ? r.after120 : offset === 60 ? r.continuation : offset === 30 ? r.extension : undefined),
  }));
  return (
    <section className="qp-book">
      <div className="qp-tools">
        <h2>Paper-Vergleich · 0 € Serverkosten</h2>
        <small>
          {day(data.start + offset * 86400000)} bis {day(data.end)} UTC
        </small>
      </div>
      {p.stream && (
        <p className="report-note">
          Paper-Modus · {p.stream.verifiedMinutes.toLocaleString("de-DE")} Archivminuten geprüft ·
          alle sechs Konten abgeglichen · Live-Feed aus · keine Börsenorders
        </p>
      )}
      {extended && (
        <div className="qp-toggle" style={{ flexWrap: "wrap", maxWidth: "100%" }} aria-label="Paper-Zeitraum">
          <button aria-pressed={!offset} onClick={() => selectPeriod(0)}>
            Gesamt · {data.archiveDays} Tage
          </button>
          <button aria-pressed={offset === 30} onClick={() => selectPeriod(30)}>
            Ab Tag 31 · {data.archiveDays - 30} Tage
          </button>
          {continued && (
            <button aria-pressed={offset === 60} onClick={() => selectPeriod(60)}>
              Ab Tag 61 · {data.archiveDays - 60} Tage
            </button>
          )}
          {latest && (
            <button aria-pressed={offset === 120} onClick={() => selectPeriod(120)}>
              Ab Tag 121 · {data.archiveDays - 120} Tage
            </button>
          )}
        </div>
      )}
      {offset > 0 && (
        <p>
          Konten und Positionen laufen weiter. Rendite und Tagesend-Drawdown
          beginnen mit dem Schlusswert von Tag {offset}. Die Eurobeträge bezeichnen
          das ursprüngliche Profil.
        </p>
      )}
      <p>
        Startwert zum EZB-Kurs vom 17.11.2025 · 1 € = 1,1593 USD. Netto in USD
        nach Gebühren, Slippage und Funding. Keine Devisengeschäfte.
      </p>
      <div className="qp-row qp-label">
        <span>Regel</span>
        <span>Profil</span>
        <span>Netto USD</span>
        <span>Gesamt / 30 Tage geom.</span>
        <span>Tagesend-DD</span>
      </div>
      {rows.map((r) => (
        <div key={r.eur + r.rule} className="qp-row">
          <span>{r.rule}</span>
          <span data-label="Profil">{r.eur} €</span>
          <span data-label="Netto USD">{format(r.net)}</span>
          <span data-label="Gesamt / 30 Tage geom.">
            {percent(r.net / r.initialUSD)} /{" "}
            {percent(length < 30 ? null : (1 + r.net / r.initialUSD) ** (30 / length) - 1)}
          </span>
          <span data-label="Tagesend-DD">{percent(r.dailyDD)}</span>
        </div>
      ))}
      {rows.some((r) => r.exposedMinutes > 0) && (
        <p className="warn">
          Kurslücken bei offenen Positionen. Der Minuten-Drawdown ist
          unvollständig.
        </p>
      )}
      {!offset && p.sourceHash && (
        <details>
          <summary>Gewinnkonzentration, Kurslücken und DD-Bremse</summary>
          <p>
            Anteil der zwei besten Trades bzw. der stärksten Wallet an der Summe
            aller positiven Nettoabschlüsse. Der Abzug der zwei besten Trades
            ist eine Rechenprobe ohne erneute Simulation.
          </p>
          <div className="qp-row qp-label">
            <span>Profil</span><span>Gewinner</span><span>Top 2</span>
            <span>Top-Wallet</span><span>Ohne Top 2</span>
          </div>
          {rows.map((r) => {
            const d = r.diagnostics!;
            return (
              <div key={r.eur + r.rule} className="qp-row">
                <span>{r.eur} € · {r.rule}</span>
                <span data-label="Gewinner">{d.winners} / {r.closed}</span>
                <span data-label="Top 2">{percent(d.positive ? d.topTwo / d.positive : null)}</span>
                <span data-label="Top-Wallet">{percent(d.positive ? d.topWallet / d.positive : null)}</span>
                <span data-label="Ohne Top 2">{format(r.net - d.topTwo)} $</span>
              </div>
            );
          })}
          {p.stream && (
            <>
              <p>Geschlossene Trades nach Richtung · netto in USD. Offene Positionen zählen nur im Gesamtergebnis.</p>
              <div className="qp-row qp-label">
                <span>Profil</span><span>Long</span><span>Long USD</span>
                <span>Short</span><span>Short USD</span>
              </div>
              {rows.map((r) => {
                const d = r.diagnostics!;
                return (
                  <div key={r.eur + r.rule} className="qp-row">
                    <span>{r.eur} € · {r.rule}</span>
                    <span data-label="Long">{r.closed - d.shortCount!}</span>
                    <span data-label="Long USD">{format(d.realized - d.shortNet!)}</span>
                    <span data-label="Short">{d.shortCount}</span>
                    <span data-label="Short USD">{format(d.shortNet!)}</span>
                  </div>
                );
              })}
            </>
          )}
          <p>
            Nur die DD-Bremse reduziert bei 10 % Rückgang den nächsten Einstieg
            auf die Hälfte, ab 15 % auf ein Viertel.
            Bestehende Positionen bleiben unverändert. Kurslücken können tiefere
            Rückgänge verdecken.
          </p>
          {rows.filter((r) => r.rule === "DD-Bremse").map((r) => {
            const d = r.diagnostics!;
            return (
              <p key={r.eur}>
                {r.eur} € · DD-Bremse · {d.halved} halbiert · {d.quartered} geviertelt
                {" "}· beobachteter Rückgang {percent(d.observedDD)} · {d.gapRuns} Lücken
                in offenen Positionen ({r.exposedMinutes} min)
              </p>
            );
          })}
        </details>
      )}
      <details>
        <summary>Ausführung je Konto</summary>
        {rows.map((r) => (
          <p key={r.eur + r.rule}>
            {r.eur} € · {r.rule} · {r.closed} geschlossen · {r.open} offen ·{" "}
            {r.scaled} reduziert · {r.exposedMinutes} Minuten mit Kurslücke
            {!offset && r.diagnostics && (
              <>
                {" "}· {r.diagnostics.gapRuns} Lücken · beobachteter Rückgang{" "}
                {percent(r.diagnostics.observedDD)} · realisiert {format(r.diagnostics.realized)} $
              </>
            )}
            {r.gross !== undefined && (
              <>
                <br />
                USD · Start {format(r.initialUSD)} · Brutto {format(r.gross)} · Gebühren{" "}
                {format(r.fees!)} · Slippage {format(r.slip!)} · Funding{" "}
                {format(r.funding!)} · Ende {format(r.initialUSD + r.net)}
              </>
            )}
          </p>
        ))}
        <p>Paper-Version · {p.version}</p>
      </details>
    </section>
  );
}

function Archive({
  data,
  rule,
  choose,
}: {
  data: ArchiveData;
  rule: Rule;
  choose: (rule: Rule) => void;
}) {
  const row = data.rows.find((x) => x.rule === rule) ?? data.rows[0];
  return (
    <>
      {data.id === "p23" && <ScenarioTable data={data} />}
      <div className="qp-grid">
        <section className="qp-chart">
          <div className="qp-tools">
            <h2>Kontostand · {row.rule}</h2>
            <span className="qp-net">
              {row.net > 0 ? "+" : ""}
              {percent(row.net)}
            </span>
          </div>
          <div className="qp-value">{format(row.series.at(-1))} $</div>
          <p>Kontrollkonto · 100 USD Start · inkl. Betrieb</p>
          <Equity key={row.rule} data={data} series={row.series} />
          <div className="qp-totals">
            <span>
              Archivtage<b>{data.archiveDays} / 365</b>
            </span>
            <span>
              Tagesend-DD<b>{percent(row.closeDD)}</b>
            </span>
            <span>
              {data.id === "p23" ? "Minuten mit Kurslücke" : "Vorfälle"}
              <b>{row.quality.toLocaleString("de-DE")}</b>
            </span>
          </div>
        </section>
        <section className="qp-map">
          <div className="qp-tools">
            <div>
              <h2>Tagesrenditen · {runName(data.id, data)}</h2>
              <p>Eine Säule pro UTC-Tag · Höhe nach Betrag</p>
            </div>
            <select
              aria-label="Archivregel"
              value={row.rule}
              onChange={(e) => choose(e.target.value as Rule)}
            >
              {data.rows.map((x) => (
                <option key={x.rule}>{x.rule}</option>
              ))}
            </select>
          </div>
          <Landscape key={row.rule} data={data} series={row.series} />
        </section>
        <div className="qp-goals">
          <section>
            <h2>Monat geom.</h2>
            <b>{percent(row.monthly)}</b>
            <div className="qp-slices" aria-hidden="true">
              {Array.from({ length: 24 }, (_, i) => (
                <i
                  key={i}
                  className={
                    i < Math.round((24 * (row.monthly ?? 0)) / 0.0618)
                      ? "lit"
                      : ""
                  }
                />
              ))}
            </div>
            <p>Ziel ≥ 6,18 %</p>
          </section>
          <section>
            <h2>{data.id === "p23" ? "Minuten-DD" : "Beobachteter DD"}</h2>
            <div
              className="qp-ring"
              style={{
                background:
                  "conic-gradient(" +
                  (row.dd >= 0.2 ? "#ff9960" : "var(--accent)") +
                  " " +
                  Math.min((row.dd ?? 0) * 500, 100) +
                  "%, #25262d 0)",
              }}
            />
            <b className={row.dd >= 0.2 ? "warn" : ""}>{percent(row.dd)}</b>
            <p>
              {row.dd === null
                ? "Kurslücken bei offener Position"
                : "Grenze < 20 %"}
            </p>
          </section>
        </div>
      </div>
      {data.id === "p23" ? (
        <EngineLedger data={data} rule={row.rule} />
      ) : (
        <div className="qp-foot">
          <span>
            Keine Rangfolge · Vorfälle{" "}
            {data.id === "p21" ? "im gesamten Archiv" : "je Regel"}
          </span>
          <span>Stand {stamp(data.stamp)} UTC</span>
        </div>
      )}
      <section className="qp-book">
        <div className="qp-tools">
          <h2>Regeln im selben Archiv</h2>
          <small>
            {day(data.start)} bis {day(data.end)} UTC
          </small>
        </div>
        <p>
          100 USD Startkapital · inkl. Gebühren, Slippage, Funding, offener
          Positionen und 12 USD Betrieb pro Jahr
        </p>
        <div className="qp-row qp-label">
          <span>Regel</span>
          <span>Netto</span>
          <span>Monat geom.</span>
          <span>Tagesend-DD</span>
          <span>{data.id === "p23" ? "Minuten-DD" : "Beobachteter DD"}</span>
        </div>
        {data.rows.map((x) => (
          <button
            key={x.rule}
            className="qp-row"
            aria-pressed={x === row}
            onClick={() => choose(x.rule)}
          >
            <span>{x.rule}</span>
            <span data-label="Netto">{percent(x.net)}</span>
            <span data-label="Monat geom.">{percent(x.monthly)}</span>
            <span data-label="Tagesend-DD">{percent(x.closeDD)}</span>
            <span
              data-label={data.id === "p23" ? "Minuten-DD" : "Beobachteter DD"}
              className={x.dd >= 0.2 ? "down" : ""}
            >
              {percent(x.dd)}
            </span>
          </button>
        ))}
      </section>
    </>
  );
}

function Landscape({ data, series }: { data: ArchiveData; series: number[] }) {
  const [rotation, rotate] = useState(0);
  const [selected, select] = useState(series.length - 1);
  const days = series.slice(1).map((v, k) => ({
    index: k + 1,
    change: series[k] > 0 ? v / series[k] - 1 : null,
  }));
  const max = Math.max(0.000001, ...days.map((d) => Math.abs(d.change ?? 0)));
  const current = days[selected - 1];
  const tiles = days
    .map(({ index, change }, k) => {
      let a = k % 20,
        b = Math.floor(k / 20);
      for (let j = 0; j < rotation; j++) [a, b] = [19 - b, a];
      const x = 360 + (a - b) * 17.4;
      const y = 93 + (a + b) * 7.15;
      const height = 3 + (Math.abs(change ?? 0) / max) * 90;
      const tone = !change ? "flat" : change > 0 ? "gain" : "loss";
      return {
        x,
        y,
        height,
        index,
        tone,
        strength: Math.min(1, Math.abs(change ?? 0) * 55),
      };
    })
    .sort((a, b) => a.y - b.y);
  return (
    <>
      <svg
        className="qp-city"
        viewBox="0 0 720 385"
        role="img"
        aria-label="Tagesrenditen nach Archivtag"
      >
        <defs>
          <pattern
            id="grid"
            width="34.8"
            height="14.3"
            patternUnits="userSpaceOnUse"
            x="12"
            y="0"
          >
            <path
              d="M0 7.15L17.4 0 34.8 7.15 17.4 14.3Z"
              stroke="#262931"
              strokeWidth=".55"
              fill="none"
            />
          </pattern>
        </defs>
        <rect width="720" height="385" fill="url(#grid)" opacity=".6" />
        {tiles.map(({ x, y, height: h, index, tone, strength }) => (
          <g
            key={index}
            style={{ transform: "translate(" + x + "px," + y + "px)" }}
            className={
              "dayblock " + tone + (index === selected ? " chosen" : "")
            }
            onPointerEnter={() => select(index)}
            onClick={() => select(index)}
          >
            <path d={"M-15 0l15 6v-" + h + "l-15 -6Z"} fill="var(--west)" />
            <path d={"M15 0l-15 6v-" + h + "l15 -6Z"} fill="var(--east)" />
            <path
              transform={"translate(0 " + -h + ")"}
              d="M-15 0L0 -6 15 0 0 6Z"
              fill="var(--top)"
              stroke="var(--edge)"
              strokeWidth=".7"
            />
            {index !== selected && (
              <path
                transform={"translate(0 " + -h + ")"}
                d="M-15 0L0 -6 15 0 0 6Z"
                fill="#222630"
                opacity={(1 - strength) * 0.87}
              />
            )}
            {index === selected && (
              <g pointerEvents="none">
                <path d={"M0 " + -h + "v-26"} stroke="#fff" />
                <circle
                  cy={-h - 26}
                  r="5"
                  fill="#d2ff54"
                  stroke="#151b0a"
                  strokeWidth="2"
                />
              </g>
            )}
          </g>
        ))}
      </svg>
      <div className="qp-mapinfo">
        <span>{day(data.start + (selected - 1) * 86400000)} UTC</span>
        <b>{percent(current.change)}</b>
        <span>{format(series[selected])} USD</span>
      </div>
      <div className="qp-mapbar">
        <div>
          <i />
          Gewinn
          <i />
          Verlust
          <i />
          Neutral
        </div>
        <button
          onClick={() => rotate((rotation + 1) % 4)}
          aria-label="Ansicht um 90 Grad drehen"
        >
          ↻ 90°
        </button>
      </div>
      <input
        type="range"
        min="1"
        max={days.length}
        value={selected}
        aria-label="Archivtag der Tagesrendite"
        onChange={(e) => select(Number(e.target.value))}
      />
    </>
  );
}

function Equity({ data, series }: { data: ArchiveData; series: number[] }) {
  const [index, set] = useState<number | null>(null);
  const last = series.length - 1;
  const i = index ?? last;
  const min = Math.floor(Math.min(...series) / 5) * 5;
  const max = Math.max(min + 5, Math.ceil(Math.max(...series) / 5) * 5);
  const x = (n: number) => (n / last) * 600;
  const y = (v: number) => 8 + ((max - v) / (max - min)) * 162;
  const line = series.map((v, j) => x(j) + "," + y(v)).join(" ");
  return (
    <div className="qp-curve">
      <div>
        {i === 0 ? "Start" : day(data.start + (i - 1) * 86400000) + " UTC"} ·{" "}
        {format(series[i])} $
      </div>
      <svg viewBox="0 0 600 180" preserveAspectRatio="none" aria-hidden="true">
        <defs>
          <linearGradient id="capital" x1="0" x2="0" y1="0" y2="1">
            <stop stopColor="#989eff" stopOpacity=".32" />
            <stop offset="1" stopColor="#989eff" stopOpacity=".01" />
          </linearGradient>
        </defs>
        {[8, 62, 116, 170].map((v) => (
          <path
            key={v}
            d={"M0 " + v + "h600"}
            stroke="#292931"
            strokeDasharray="3 4"
          />
        ))}
        <polygon points={"0,180 " + line + " 600,180"} fill="url(#capital)" />
        <polyline
          points={line}
          fill="none"
          stroke="#a4aaff"
          strokeWidth="2"
          vectorEffect="non-scaling-stroke"
        />
        <line
          x1={x(i)}
          x2={x(i)}
          y1={0}
          y2={180}
          stroke="#b3b7ff"
          opacity=".6"
        />
      </svg>
      <input
        aria-label="Kontostand pro Archivtag"
        aria-valuetext={format(series[i]) + " USD an Tag " + i}
        type="range"
        min="0"
        max={last}
        value={i}
        onChange={(e) => set(Number(e.target.value))}
        onPointerMove={(e) => {
          if (e.pointerType !== "mouse") return;
          const box = e.currentTarget.getBoundingClientRect();
          set(
            Math.max(
              0,
              Math.min(
                last,
                Math.round(((e.clientX - box.left) / box.width) * last),
              ),
            ),
          );
        }}
        onPointerLeave={() => set(null)}
      />
      <div className="qp-tools">
        <span>{day(data.start)}</span>
        <span>{day(data.end)}</span>
      </div>
    </div>
  );
}

export function Profiles({
  drafts,
  save,
}: {
  drafts: Revision[];
  save: (value: Revision[]) => void;
}) {
  const parent = drafts.at(-1);
  const [rule, choose] = useState<Rule>(parent?.rule ?? "Flexibel");
  const [capital, amount] = useState(parent?.capital ?? 200);
  const [reason, explain] = useState("");
  const [pending, busy] = useState(false);
  const [error, fail] = useState("");
  const unchanged = parent?.capital === capital && parent.rule === rule;
  async function loadHistory(read: () => Promise<unknown>) {
    if (pending || parent) return;
    busy(true);
    try {
      const history = await restoreDrafts(await read());
      save(history);
      choose(history.at(-1).rule);
      amount(history.at(-1).capital);
      explain("");
      fail("");
    } catch {
      fail(
        "Datei zu groß oder ungültige Profilhistorie. Keine Revision übernommen.",
      );
    } finally {
      busy(false);
    }
  }
  return (
    <div className="qp-grid qp-profile">
      <section>
        <small>Entwurf · Copy Trading</small>
        <h2>{parent ? "Neue Revision" : "Erstes Profil"}</h2>
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            if (pending || drafts.length >= 100 || unchanged || !reason.trim())
              return;
            busy(true);
            try {
              save([
                ...drafts,
                await revision(rule, capital, reason, parent?.id ?? null),
              ]);
              explain("");
              fail("");
            } catch {
              fail("Revision konnte nicht erstellt werden.");
            } finally {
              busy(false);
            }
          }}
        >
          <label>
            Referenzregel aus P22
            <select
              value={rule}
              onChange={(e) => choose(e.target.value as Rule)}
            >
              {rules.map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
          </label>
          <label>
            Geplantes Startkapital
            <select
              value={capital}
              onChange={(e) => amount(Number(e.target.value))}
            >
              <option value="200">200 € · Hauptszenario</option>
              <option value="180">180 € · Vergleich</option>
            </select>
          </label>
          <p>
            Gebühren, Slippage und Funding enthalten. Serverkosten
            ausgeschlossen. Der Paper-Vergleich in der Übersicht zeigt die
            festgelegten Szenarien.
          </p>
          <label>
            Begründung
            <textarea
              required
              maxLength={200}
              value={reason}
              onChange={(e) => explain(e.target.value)}
              placeholder="Was soll diese Revision prüfen?"
            />
          </label>
          <button
            className="qp-primary"
            disabled={
              pending || drafts.length >= 100 || unchanged || !reason.trim()
            }
          >
            <Plus size={16} />
            Revision anlegen
          </button>
          {drafts.length >= 100 && (
            <p>100 Revisionen erreicht. Bitte Historie exportieren.</p>
          )}
          {unchanged && (
            <p>Für die nächste Revision Regel oder Kapital ändern.</p>
          )}
        </form>
      </section>
      <section>
        <h2>Kapitalvergleich · P22 Flexibel</h2>
        <p>
          Paper-Entwürfe mit 0 € Serverkosten. Gebühren, Slippage und Funding
          bleiben aktiv. Beide starten mit einer eigenen Historie.
        </p>
        {[mainProfile, comparisonProfile].map((profile) => {
          const value = profile[0].capital;
          return (
            <div key={value} className="qp-tools qp-revision">
              <b>
                {value} € · {value === 200 ? "Hauptprofil" : "Vergleich"}
              </b>
              <div className="qp-tools">
                {!parent && (
                  <button
                    className="qp-primary"
                    disabled={pending || Boolean(reason.trim())}
                    aria-label={value + " € als Entwurf laden"}
                    onClick={() => loadHistory(async () => profile)}
                  >
                    Laden
                  </button>
                )}
                <a
                  className="qp-refresh"
                  download={"eur-" + value + ".json"}
                  aria-label={value + " € exportieren"}
                  href={
                    "data:application/json;charset=utf-8," +
                    encodeURIComponent(JSON.stringify(profile, null, 2))
                  }
                >
                  <Download size={15} /> JSON
                </a>
              </div>
            </div>
          );
        })}
        <p>
          Die Übersicht enthält den historischen Paper-Vergleich. Änderungen an
          Entwürfen starten keine Ausführung.
        </p>
        <div className="qp-revision">
          <small>Nur in diesem Tab</small>
        </div>
        <h2>Revisionen · {drafts.length}</h2>
        <p>
          Beim Neuladen gehen Entwürfe verloren. Der Export enthält nur die
          Profilhistorie. Es startet kein Test.
        </p>
        {error && <p role="alert">{error}</p>}
        {!parent && (
          <label className="qp-import">
            Historie importieren
            <input
              type="file"
              accept=".json"
              disabled={pending}
              onChange={async (event) => {
                const file = event.target.files?.[0];
                event.target.value = "";
                if (!file) return;
                await loadHistory(async () => {
                  if (file.size > 512000) throw Error();
                  return JSON.parse(await file.text());
                });
              }}
            />
          </label>
        )}
        {!!parent && (
          <a
            className="qp-refresh"
            download="strategieprofile.json"
            href={
              "data:application/json;charset=utf-8," +
              encodeURIComponent(JSON.stringify(drafts, null, 2))
            }
          >
            <Download size={15} />
            Historie exportieren
          </a>
        )}
        {drafts
          .map((d, i) => (
            <div key={d.id} className="qp-revision">
              <small>
                R{i + 1} · {d.id.slice(0, 12)}
              </small>
              <h2>
                {d.rule} · {d.capital} €
              </h2>
              {i > 0 && (
                <p>
                  Vorher {drafts[i - 1].rule} · {drafts[i - 1].capital} €
                </p>
              )}
              <p>{d.reason}</p>
            </div>
          ))
          .reverse()}
      </section>
    </div>
  );
}
