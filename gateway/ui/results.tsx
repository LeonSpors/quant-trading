import React, { useEffect, useState } from "react";
import {
  Activity,
  CalendarRange,
  CheckCheck,
  Clock3,
  ShieldAlert,
} from "lucide-react";

type Row = {
  net: number;
  closeDD: number;
  gaps: number;
  trades: number;
  scaled: number;
};
type Batch = {
  checked: number;
  days: number;
  start: number;
  fills: number;
  walk: number;
  paperDays: number;
  paperHash: string;
  sourceHash: string;
  forward: { start: number; end: number; days: number }[];
  archive: Record<string, Row>;
  extra: Record<string, Row>;
  stale: boolean;
  failed: boolean;
};
export function useResults() {
  const [batch, set] = useState<Batch>();
  const [failed, fail] = useState(false);
  const [revision, retry] = useState(0);
  useEffect(() => {
    let stopped = false,
      request: AbortController | undefined;
    async function refresh() {
      if (stopped || document.hidden || request) return;
      request = new AbortController();
      const timeout = setTimeout(() => request?.abort(), 12000);
      try {
        const response = await fetch("/p24/results", {
          cache: "no-store",
          signal: request.signal,
        });
        if (stopped) return;
        if (response.redirected) {
          location.replace("/login");
          return;
        }
        if (response.status === 404) {
          set(undefined);
          fail(false);
          return;
        }
        if (!response.ok) throw Error();
        const next = await response.json();
        if (stopped) return;
        if (
          !Number.isSafeInteger(next.checked) ||
          next.days !== 392 ||
          next.forward?.length !== 2 ||
          !next.archive ||
          !next.extra
        )
          throw Error();
        set(next);
        fail(false);
      } catch {
        if (!stopped) fail(true);
      } finally {
        clearTimeout(timeout);
        request = undefined;
      }
    }
    refresh();
    const timer = setInterval(refresh, 60000);
    document.addEventListener("visibilitychange", refresh);
    return () => {
      stopped = true;
      clearInterval(timer);
      request?.abort();
      document.removeEventListener("visibilitychange", refresh);
    };
  }, [revision]);
  return {
    batch,
    warning: failed || batch?.failed || batch?.stale,
    refresh: () => retry((x) => x + 1),
  };
}
export type Results = ReturnType<typeof useResults>;
const utc = (t: number) =>
  new Date(t).toISOString().slice(0, 16).replace("T", " ");
const percent = (n: number) =>
  n.toLocaleString("de-DE", {
    style: "percent",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
const day = 86400000;

export function ReportStatus({
  results,
  expanded = false,
}: {
  results: Results;
  expanded?: boolean;
}) {
  const { batch: b, warning } = results;
  const [extra, select] = useState(false);
  if (!b)
    return warning ? (
      <section role="alert" className="warn">
        Serverprüfung nicht erreichbar. Letzten Stand prüfen.
      </section>
    ) : null;
  const rows = extra ? b.extra : b.archive;
  const from = b.start + (extra ? 365 : 0) * day;
  return (
    <>
      <div className="audit-strip">
        <div className={warning ? "warn" : ""}>
          {warning ? <ShieldAlert /> : <CheckCheck />}
          <span>
            {warning ? "Letzter gültiger Stand" : "Quellen & Kontrollkurven"}
            <b>{b.days} Tage geprüft</b>
          </span>
        </div>
        <div>
          <CalendarRange />
          <span>
            Paper-Vergleich<b>{b.paperDays} Archivtage</b>
          </span>
        </div>
        <div>
          <Activity />
          <span>
            Walk-forward<b>{b.walk} / 9 Fenster</b>
          </span>
        </div>
        <div>
          <Clock3 />
          <span>
            Serverprüfung · UTC<b>{utc(b.checked)}</b>
          </span>
        </div>
      </div>
      {warning && (
        <p role="alert" className="warn">
          Prüfung fehlgeschlagen oder veraltet. Angezeigt wird der letzte
          gültige Bericht.
        </p>
      )}
      {expanded && (
        <>
          <section className="qp-book">
            <div className="qp-tools">
              <h2>Geprüfte Ergebnisse · P22</h2>
              <div className="qp-toggle">
                <button aria-pressed={!extra} onClick={() => select(false)}>
                  Archivjahr
                </button>
                <button aria-pressed={extra} onClick={() => select(true)}>
                  Zusatztest
                </button>
              </div>
            </div>
            <p>
              {utc(from).slice(0, 10)} bis{" "}
              {utc(from + day * (extra ? 26 : 364)).slice(0, 10)} UTC · je 100
              USD Startkapital · inkl. Handelskosten und Betrieb
            </p>
            <div className="qp-row qp-label">
              <span>Regel</span>
              <span>Netto</span>
              <span>Tagesend-DD</span>
              <span>Trades</span>
              <span>Vorfälle</span>
            </div>
            {Object.entries(rows).map(([rule, r]) => (
              <div key={rule} className="qp-row">
                <span>{rule}</span>
                <span className={r.net < 0 ? "down" : "up"} data-label="Netto">
                  {percent(r.net)}
                </span>
                <span data-label="Tagesend-DD">{percent(r.closeDD)}</span>
                <span data-label="Trades">{r.trades}</span>
                <span data-label="Vorfälle">{r.gaps}</span>
              </div>
            ))}
            <p>
              Kontrollen mit P21 abgeglichen · {b.fills.toLocaleString("de-DE")}{" "}
              Fill-Zeilen über beide Zeiträume. Vorfälle umfassen auch fehlende
              Signaldaten. Keine Rangfolge.
            </p>
          </section>
          <div className="qp-links">
            {b.forward.map((f, i) => (
              <section key={i} className="qp-book">
                <div className="qp-tools">
                  <h2>P{21 + i} · Forward</h2>
                  <b>{f.days} / 30 Tage</b>
                </div>
                <progress max={30} value={f.days} />
                <p>
                  {utc(f.start)} bis {utc(f.end)} UTC · nur Testfortschritt
                </p>
              </section>
            ))}
          </div>
          <p className="report-note">
            Automatische Prüfung alle 15 Minuten · Datenabgleich im Browser jede
            Minute · Quellen {b.sourceHash.slice(0, 12)}
          </p>
        </>
      )}
    </>
  );
}
