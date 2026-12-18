import React, { useEffect, useState, useRef } from "react";
import { Testnet } from "./testnet";
import { Connections } from "./connections";
import { Activity, ShieldCheck } from "lucide-react";

const fmt = (x: any, d = 2) =>
  x == null || x === ""
    ? "–"
    : Number(x).toLocaleString("de-DE", {
        minimumFractionDigits: d,
        maximumFractionDigits: d,
      });
const pct = (x) => (x == null ? "–" : fmt(x * 100) + " %");
const when = (t) =>
  t
    ? new Date(t).toLocaleString("de-DE", {
        dateStyle: "short",
        timeStyle: "medium",
      })
    : "–";
const labels = {
  size: "Max. Position %",
  risk: "Risiko je Trade %",
  day: "Tagesverlust %",
  week: "Wochenverlust %",
  dd: "Drawdown %",
  count: "Positionen",
};
const max = { size: 50, risk: 5, day: 10, week: 15, dd: 19, count: 3 };
const names = {
  usdt: "Bybit · USDT",
  global: "Bybit Global",
  hl: "Hyperliquid",
  hlsub: "HL Unterkonto",
};
const tabs = [
  "Portfolio",
  "Strategien",
  "Wallets",
  "Risiko",
  "Journal",
  "System",
];
const target = {
  manage: 3,
  allocation: 3,
  limits: 3,
  following: 2,
  orders: 4,
  journal: 4,
  versions: 1,
};
const opened = (a) => !!a.position || !!Number(a.qty);
const net = (a) => +a.equity - a.capital;
const title = (m) => (m === "Wallet" ? "Wallet Following" : m);

function Table({ head, rows }) {
  return (
    <div className="p36-table" tabIndex={0}>
      <table>
        <thead>
          <tr>
            {head.map((x) => (
              <th key={x}>{x}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((v, j) => (
                <td key={j}>{v}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {!rows.length && <p>Noch keine Beobachtungen in diesem Lauf.</p>}
    </div>
  );
}
function Line({ points }) {
  const y = points.map((pt) => pt[1]);
  if (y.length < 2)
    return <div className="p36-wait">Warte auf zweite Kursminute</div>;
  const lo = Math.min(...y),
    hi = Math.max(...y);
  const line = points
    .map((pt, i) =>
      [
        ((pt[0] - points[0][0]) * 500) /
          Math.max(1, points.at(-1)[0] - points[0][0]),
        hi === lo ? 27 : 50 - ((pt[1] - lo) * 45) / (hi - lo),
      ].join(","),
    )
    .join(" ");
  return (
    <svg
      className="p36-line"
      viewBox="0 0 500 55"
      preserveAspectRatio="none"
      role="img"
      aria-label="Kontowert seit Start, bis zu 24 Stunden"
    >
      <polygon
        points={"0,55 " + line + " 500,55"}
        fill="currentColor"
        opacity=".06"
      />
      <polyline
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        vectorEffect="non-scaling-stroke"
        points={line}
      />
    </svg>
  );
}
function Controls({ p, d, ask }) {
  const active = p.legs.some(opened);
  return (
    <section>
      <div className="p27-title">
        <h2>
          <ShieldCheck size={18} /> Budget und Grenzen
        </h2>
        <button
          className="p36-stop"
          onClick={() => ask({ id: p.id, revision: p.revision, halt: !p.halt })}
        >
          {p.halt ? "Sperre prüfen und lösen" : "Not-Aus für diesen Lauf"}
        </button>
      </div>
      <form
        key={p.id + p.revision}
        className="p29-form"
        onSubmit={(e) => {
          e.preventDefault();
          const f = new FormData(e.currentTarget);
          ask({
            id: p.id,
            revision: p.revision,
            alloc: f.getAll("weight").map(Number),
            modes: f.getAll("mode"),
            controls: Object.fromEntries(
              Object.keys(labels).map((k) => [k, Number(f.get(k))]),
            ),
          });
        }}
      >
        <fieldset disabled={active}>
          {p.legs.map((a, i) => (
            <div key={i}>
              <label>
                Strategie {i + 1}
                <select name="mode" defaultValue={a.label}>
                  {d.modes.map((m) => (
                    <option value={m} key={m}>
                      {title(m)}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Anteil %
                <input
                  type="number"
                  required
                  name="weight"
                  min="0"
                  max="100"
                  step="5"
                  defaultValue={p.alloc[i]}
                />
              </label>
            </div>
          ))}
        </fieldset>
        <fieldset disabled={active}>
          {Object.entries(labels).map(([k, label]) => (
            <label key={k}>
              {label}
              <input
                required
                type="number"
                name={k}
                min={1}
                max={max[k]}
                defaultValue={p.controls[k]}
              />
            </label>
          ))}
        </fieldset>
        <p>
          {active
            ? "Änderungen erst nach Schließen aller Positionen möglich."
            : "Drei verschiedene Strategien, zusammen 100 %. Ein Wechsel der Verteilung oder Strategie startet die Portfolio-Kurve neu."}{" "}
          Der Einsatz ist durch das Teilbudget und einen Risikopuffer von 6 %
          begrenzt. Kein Kredit. Verluste können den 5-%-Stopp bei Kurslücken
          überschreiten.
        </p>
        <div className="p27-picker">
          <button disabled={active} className="p29-save">
            Änderung prüfen
          </button>
        </div>
      </form>
      <small>
        Not-Aus blockiert Einstiege und fordert Ausstiege zum nächsten
        ausführbaren Kurs an. Die unabhängigen Altstudien laufen weiter.
      </small>
    </section>
  );
}
function Selection({ data: s, p }) {
  const book = s?.portfolios?.[p.id];
  if (!book) return null;
  const ms = (t) => (t == null ? "–" : fmt(t / 1000, 2) + " s");
  const label = {
    receive: "Stream",
    verify: "Kontoprüfung",
    total: "Gesamt bis Bestätigung",
    execution: "Bestätigung bis Einstieg",
  };
  return (
    <>
      <h2>Geschwindigkeit · seit {when(s.start)}</h2>
      <Table
        head={["Messung", "Anzahl", "Median", "95. Perzentil", "Unter 2 s"]}
        rows={Object.entries(s.after).map(([k, v]: [string, any]) => [
          label[k],
          v.n,
          ms(v.median),
          ms(v.p95),
          pct(v.under / v.n),
        ])}
      />
      <p>
        Vor der Umstellung lag der Median bis zur Bestätigung bei{" "}
        {ms(s.before.total?.median)}. Die Zeitfenster enthalten unterschiedliche
        Signale. Ausführungen zählen je Variante und Konto.
      </p>
      <h2>Wallet-Auswahl · {p.capital} USDC</h2>
      <p>
        {book.selected.length
          ? book.selected.join(" · ")
          : "Noch keine Wallet qualifiziert"}{" "}
        · Separater Paper-Lauf · {book.closed} Abschlüsse · {fmt(book.net, 4)}{" "}
        USDC netto inklusive offener Positionen
      </p>
      <Table
        head={[
          "Wallet",
          "Gruppe",
          "Abschlüsse",
          "Davon < 1 min",
          "Gebühren",
          "Netto realisiert",
          "Mit offener Position¹",
          "Max. DD¹",
          "Vorherige Abschlüsse",
          "Ohne Top 2²",
          "Letztes Drittel²",
          "Auswahl",
        ]}
        rows={book.rows.map((a) => [
          a.alias,
          a.group,
          a.closed,
          a.short,
          fmt(a.fee, 4),
          fmt(a.net, 4),
          fmt(a.openNet, 4),
          pct(a.maxDD),
          a.basis,
          fmt(a.adjusted, 4),
          fmt(a.hold, 4),
          a.eligible ? "Qualifiziert" : a.reason.join(" · "),
        ])}
      />
      <p>
        Je Wallet bis zu 200 letzte Abschlüsse. ¹ Seit Start des
        Einzelvergleichs. ² Nur vergangene UTC-Tage. Mindestens zehn Abschlüsse
        an drei Tagen, beide Teilzeiträume und Ergebnis ohne die zwei besten
        Gewinne positiv. Netto muss die Gebühren übersteigen. Maximal fünf
        Quellen, eine pro Gruppe.
      </p>
      {book.comparison?.length > 0 && (
        <>
          <h2>Kosten und Haltedauer · seit {when(s.comparisonStart)}</h2>
          <Table
            head={["Variante", "Abschlüsse", "Offen", "Brutto", "Gebühren", "Spread", "Funding", "Netto", "Inkl. offen", "Max. DD", "Gefiltert", "Verzögert"]}
            rows={book.comparison.map((a) => [
              {control: "Referenz", cost: "Nur Kosten", hold: "Nur Haltedauer"}[a.arm],
              a.closed, a.active ? "Ja" : "Nein",
              ...["gross", "fees", "spread", "funding", "net", "equityNet"].map((k) => fmt(a[k], 4)),
              fmt(a.dd * 100, 2) + " %", a.filtered, a.deferred,
            ])}
          />
          <p>Separate Direktkopien ab gleichem Start. Der Kostenfilter erlaubt beim ersten Folgekurs höchstens 12 Basispunkte für Spread und beide Gebühren. Die Haltedauer verschiebt nur Teilreduktionen bis 60 Sekunden nach Einstieg. Schutzsignale bleiben sofort wirksam. Brutto bis Netto umfasst abgeschlossene Kopien.</p>
        </>
      )}
      <h2>Wann deckt die Bewegung die Kosten?</h2>
      <Table
        head={[
          "Perspektive",
          "Anzahl",
          "Brutto",
          "Gebühren",
          "Spread",
          "Funding",
          "Netto",
          "Schwelle bp",
          "Wartekosten",
          "Belege",
        ]}
        rows={book.costs.map((a) => [
          a.label,
          a.n,
          ...["gross", "fees", "spread", "funding", "net"].map((k) =>
            fmt(a[k], 4),
          ),
          fmt(a.threshold),
          fmt(a.waiting, 4),
          a.coverage + " / " + a.n,
        ])}
      />
      <p>
        Ein- und Ausstieg zeigen dieselben abgeschlossenen Einzelvergleiche aus
        zwei Perspektiven. Nicht addieren. Die Schwelle ist der Median der
        tatsächlichen Kosten relativ zum Einstiegswert. Wartekosten gegenüber
        dem ersten beobachteten Kurs mit ausreichender Tiefe sind bereits im
        Ergebnis enthalten. Frühere Kaufreferenzen ohne belegten Briefkurs
        bleiben offen.
      </p>
    </>
  );
}
function Pulse({ data: x, p }) {
  if (!x?.rows)
    return (
      <section>
        <h2>Wallet-Stream</h2>
        <p>
          Verbindung wird aufgebaut. Der separate Positionsvergleich läuft
          weiter.
        </p>
      </section>
    );
  const rows = x.rows.filter((a) => a.portfolio === p.id);
  const fresh = Date.now() - x.stamp < 15000;
  const fmtMs = (v) => (v == null ? "–" : fmt(v / 1000, 2) + " s");
  const ranked = rows
    .flatMap((a) =>
      Object.entries(a.profiles).map(([id, t]: [string, any]) => ({
        ...t,
        id,
        label: a.label,
      })),
    )
    .sort((a, b) => b.net - a.net);
  const active = Object.entries(x.activity || {})
    .map(([id, t]: [string, any]) => ({ ...t, id }))
    .sort((a, b) => b.fills - a.fills);
  return (
    <section>
      <div className="p27-info">
        <h2>
          Wallet-Stream · {p.venue} · {p.capital} USDC
        </h2>
        <span className={fresh && x.books === 14 ? "up" : "warn"}>
          {fresh ? x.books + " / 14 Orderbücher aktuell" : "Daten veraltet"}
        </span>
      </div>
      <div className="p27-cards p48">
        <article>
          <small>Wallets mit Ausgangsbestand</small>
          <strong>
            {x.ready} / {x.total}
          </strong>
          <small>{x.checks} Kontoprüfungen</small>
        </article>
        <article>
          <small>Erfasste Ausführungen</small>
          <strong>{x.matched}</strong>
          <small>
            {x.verified} bestätigte Änderungen · {x.unverified} ungeklärt
          </small>
        </article>
        <article>
          <small>Trade bis Bestätigung · Median</small>
          <strong>{fmtMs(x.median)}</strong>
          <small>
            Letzte {x.delaysCount ?? x.verified} Änderungen · Ziel unter 5 s
          </small>
        </article>
      </div>
      <p>
        Seit {when(x.start)} · {x.errors} Abruffehler · {x.gaps} Unterbrechungen
        · {x.duplicates} Duplikate · {x.late} verspätet · {x.skipped}{" "}
        übersprungen
      </p>
      <Table
        head={[
          "Variante",
          "Markt",
          "Position",
          "Netto",
          "Max. DD",
          "Abschlüsse",
          "Ohne Top 2",
          "Kosten¹",
          "Ausführung²",
          "Abweichung bp",
          "Wartekosten bp",
          "Status",
          "Offene Kriterien",
        ]}
        rows={rows.map((a) => [
          a.label,
          a.market || "–",
          a.position ? (Number(a.position.qty) > 0 ? "Long" : "Short") : "–",
          fmt(net(a), 4),
          pct(a.maxDD),
          a.closed,
          fmt(a.adjusted, 4),
          fmt(+a.fees + +a.funding, 4),
          fmtMs(a.execution),
          fmt(a.drift),
          fmt(a.waitCost),
          a.reason,
          a.missing.join(" · ") || "Manuell prüfen",
        ])}
      />
      <p>
        ¹ Gebühren und Funding. Der Spread steckt im Ausführungskurs. ² Letzter
        Einstieg ab Bestätigung. Positive Basispunkte bedeuten Mehrkosten
        gegenüber dem Originaltrade bzw. der ersten beobachteten Geld- oder
        Briefseite nach Eingang. Fehlende Referenzen bleiben offen.
      </p>
      <p>
        Direct folgt bestätigten Einstiegen und Aufstockungen. Consensus
        verlangt eine zweite, separat gruppierte Wallet innerhalb von 60 s.
        Smart prüft Zeit, Kurs, Tiefe, Kosten, Hebel und bisherige Abschlüsse.
        Alle Varianten sind Paper-Läufe ohne Serverkosten. Echtgeld gesperrt.
      </p>
      <Selection data={x.selection} p={p} />
      <h2>Wallet-Ergebnisse nach Kosten</h2>
      {ranked.length ? (
        <Table
          head={[
            "Wallet",
            "Variante",
            "Abschlüsse",
            "Netto",
            "DD realisiert",
            "Ø Haltedauer",
            "Top-Gewinn",
          ]}
          rows={ranked.map((t) => [
            t.id,
            t.label,
            t.closed,
            fmt(t.net, 4),
            pct(t.dd),
            fmt(t.held / t.closed / 60000, 1) + " min",
            pct(t.positive ? t.best / t.positive : null),
          ])}
        />
      ) : (
        <p>Noch keine abgeschlossenen Kopien für dieses Portfolio.</p>
      )}
      <details>
        <summary>Aktive Wallets und Ablehnungen</summary>
        <Table
          head={["Alias", "Gruppe", "Fills", "Letzter Trade"]}
          rows={active.map((t) => [
            t.id,
            x.groups[t.id] || t.id,
            t.fills,
            when(t.stamp),
          ])}
        />
        <Table
          head={["Variante", "Grund", "Anzahl"]}
          rows={rows.flatMap((a) =>
            Object.entries(a.rejects || {}).map(([reason, n]) => [
              a.label,
              reason,
              n,
            ]),
          )}
        />
      </details>
      <h2>Bestätigte Änderungen</h2>
      <Table
        head={[
          "Zeit",
          "Wallet",
          "Markt",
          "Aktion",
          "Richtung",
          "Fills",
          "Erkennung",
          "Abgleich",
          "Quellhebel",
        ]}
        rows={x.events.map((e) => [
          when(e.stamp),
          e.alias,
          e.coin,
          e.kind,
          e.direction > 0 ? "Long" : e.direction < 0 ? "Short" : "–",
          e.fills,
          fmtMs(e.seen - e.stamp),
          fmtMs(e.checked - e.seen),
          fmt(e.lev),
        ])}
      />
    </section>
  );
}
function Studies({ d, p, report }) {
  return (
    <>
      <section>
        <h2>
          Forward-Vergleich · {p.capital} {p.currency}
        </h2>
        <Table
          head={[
            "Variante",
            "Markt",
            "Minimum¹",
            "Taker bp",
            "Netto",
            "Ohne Top 2",
            "Max. DD",
            "Abschlüsse",
            "Signal → Einstieg",
            "Ablehnungen",
            "Status",
            "Offene Kriterien",
          ]}
          rows={(p.lab || []).map((a) => [
            a.label,
            a.market || "–",
            fmt(a.minimum),
            fmt(a.rate, 2) + " · " + (a.feeSource || "–"),
            fmt(net(a)),
            fmt(a.adjusted),
            pct(a.maxDD),
            a.closed,
            a.delay ? fmt(a.delay / 1000, 1) + " s" : "–",
            Object.entries(a.rejects || {})
              .map(([k, v]) => k + " × " + v)
              .join(", ") || "–",
            a.reason,
            a.missing.join(" · ") || "Manuell prüfen",
          ])}
        />
        <p>
          Seit {when(p.lab?.[0]?.started)} · Maximal 16 % Einsatz je Lauf. ¹
          Mindestwert zum aktuellen Briefkurs mit Mengenraster. Marktwahl weicht
          bei zu kleinem BTC-Budget auf ETH aus. Netto enthält offene
          Positionen, Gebühren und Funding. Keine Serverkosten. Der
          Gebührenvergleich der ersten sechs Varianten nutzt BTC als Referenz.
          Die neuen Varianten ab {when(p.lab?.[6]?.started)} prüfen BTC, ETH und
          SOL mit den zuletzt verfügbaren Kontosätzen oder Modellwerten.
          Marktkosten vergleicht Spread und beide Taker-Gebühren bei
          ausreichender Tiefe.
        </p>
        <p>
          Konto · Taker in Basispunkten · Perp {fmt(p.feesObserved?.perp)} ·
          Spot {fmt(p.feesObserved?.spot)}. Kontrollläufe behalten ihr
          ursprüngliches Kostenmodell.
        </p>
      </section>
      <section>
        <h2>
          Einzelvergleich · {p.capital} {p.currency} je Strategie
        </h2>
        <Table
          head={[
            "Strategie",
            "Brutto¹",
            "Netto",
            "Max. DD",
            "Abschlüsse",
            "Treffer",
            "Top-Gewinn²",
            "Verpasst",
            "Spread",
            "Signal → Einstieg",
            "Status",
          ]}
          rows={p.bench.map((a) => [
            title(a.label),
            fmt(net(a) + Number(a.fees) + Number(a.funding)),
            fmt(net(a)),
            pct(a.maxDD),
            a.closed,
            pct(a.closed ? a.wins / a.closed : null),
            pct(a.profits ? a.best / a.profits : null),
            a.missed,
            fmt(a.spread, 4),
            a.delay ? fmt(a.delay / 1000, 1) + " s" : "–",
            a.reason,
          ])}
        />
        <p>
          Unabhängige Kontrollläufe mit 20 % Einsatz und 12 % DD-Sperre. ¹ Vor
          Gebühren und Funding, mit beobachtetem Spread. ² Größter Gewinnanteil
          an positiven Abschlüssen. Kein Hochrechnen unter 30 Tagen.
        </p>
      </section>
      <section>
        <h2>Forschungsziel · 6,18 % monatlich bei DD unter 20 %</h2>
        <p>
          {report
            ? report.walk +
              " historische Walk-forward-Fenster · " +
              report.paperDays +
              " Tage separater Replay · " +
              (report.stale || report.failed
                ? "Bericht prüfen"
                : "Bericht " + when(report.checked))
            : "Archiv wird geprüft"}{" "}
          · Keine Handelsfreigabe
        </p>
        <Table
          head={[
            "P22 · Archiv",
            "Geom. pro Monat",
            "Max. DD",
            "Trades",
            "Lücken",
          ]}
          rows={(d.studies?.find((r) => r.name === "p22")?.rules || []).map(
            (r) => [r.rule, pct(r.monthly), pct(r.dd), r.trades, r.gaps],
          )}
        />
        <p>
          Historische Kostenmodelle und Kapitalbeträge bleiben getrennt. Für die
          neuen Budgets fehlen bislang eigene Walk-forward-Nachweise. Die neuen
          Simulationen enthalten keine Serverkosten.
        </p>
        <a href="#studies">Studien öffnen ↗</a>
      </section>
    </>
  );
}
function Wallets({ d, follow }) {
  return (
    <section>
      {d.flow && (
        <>
          <h2>Wallet Following · Positionsänderungen</h2>
          <p>
            {d.flow.wallets.length} / {d.flow.total} erfasst · {d.flow.verified}{" "}
            bestätigt · {d.flow.unverified} ungeklärt · {d.flow.errors}{" "}
            Abruffehler · {d.flow.gaps} Lücken
          </p>
          <p>
            24 bestehende Wallets plus bis zu zwölf aktive Konten aus der
            öffentlichen Rangliste. Die erste Beobachtung setzt den
            Ausgangspunkt. Neue Positionen und Aufstockungen laufen getrennt.
            Bei Reduktion oder veralteter Quelle wird der Paper-Ausstieg
            vorgemerkt.
          </p>
          <Table
            head={[
              "Quelle",
              "Markt",
              "Änderung",
              "Fills",
              "Letzter Fill",
              "Erkannt nach",
              "Hebel",
            ]}
            rows={d.flow.events
              .slice(0, 20)
              .map((e) => [
                e.alias,
                e.coin,
                e.kind,
                e.fills,
                when(e.stamp),
                fmt((e.observed - e.stamp) / 1000, 1) + " s",
                fmt(e.leverage),
              ])}
          />
          <details>
            <summary>Beobachtete Wallets</summary>
            <Table
              head={["Alias", "Positionen", "Hebel", "Stand"]}
              rows={d.flow.wallets.map((w) => [
                w.alias,
                w.positions,
                fmt(w.leverage),
                when(w.stamp),
              ])}
            />
          </details>
        </>
      )}
      <h2>Wallet Following · {follow?.pool ?? "–"} Wallets</h2>
      <p>
        {follow?.eligible ?? "–"} im Kernpool · {follow?.scans ?? "–"} Scans ·{" "}
        {follow?.signals ?? "–"} Signale · {follow?.confirmed ?? "–"} bestätigt
        · {follow?.missing ?? "–"} fehlende Minuten
      </p>
      <Table
        head={[
          "Alias",
          "Tage",
          "Perp-PnL USD",
          "Ohne besten Tag",
          "30 T",
          "60 T",
          "90 T",
          "DD 30 T",
          "Punkte / 80",
          "Pool",
          "Neu / Mehr / Weniger / Zu / Wechsel (7 T)",
          "Gewinntage",
          "Top-Tag",
          "Hebel bei Abruf",
          "Long 7T",
          "Short 7T",
          "Korrelation",
        ]}
        rows={(d.scan?.rows || d.wallets?.rows || []).map((w) => [
          w.alias + (w.eligible ? " •" : ""),
          w.days,
          fmt(w.days ? w.pnl : null),
          fmt(w.score),
          ...[30, 60, 90].map((n) => pct(w.windows?.[n]?.net)),
          pct(w.windows?.[30]?.dd),
          fmt(w.quality),
          w.selected ? "Ausgewählt" : w.exclusion || "Prüfung",
          w.actions
            ? ["open", "add", "reduce", "close", "flip"]
                .map((k) => w.actions[k] || 0)
                .join(" / ")
            : "–",
          w.winDays,
          pct(w.concentration),
          fmt(w.leverage),
          fmt(w.Long),
          fmt(w.Short),
          w.correlation
            ? fmt(w.correlation[0]) + " · " + w.correlation[1]
            : "–",
        ])}
      />
      <p>
        {d.scan
          ? "Zwischenstand " +
            d.scan.processed +
            " / " +
            d.scan.total +
            " · Auswahl erst nach vollständigem Scan"
          : "Letzte Auswertung"}{" "}
        · Bis {when(d.scan?.cut || d.wallets?.cut)} · Rendite aus
        aufeinanderfolgenden Tagesbeobachtungen relativ zum Vorwert des Kontos.
        Lücken bleiben offen. Maximal fünf Wallets, je eine pro stark
        korrelierter Gruppe. Der USD-Wert ohne besten Tag dient nur zum
        Vergleich. Long und Short zeigen Schließungen der beobachteten Märkte
        abzüglich Schließgebühren. Kein automatischer Wechsel des Kernpools (•).
      </p>
      <Table
        head={["Signalzeit", "Wallet", "Markt", "Richtung", "Bestätigung"]}
        rows={(follow?.recent || []).map((x) => [
          when(x.stamp),
          x.alias,
          x.coin,
          x.direction > 0 ? "Long" : "Short",
          x.confirmed ? "Ja" : "Nein",
        ])}
      />
    </section>
  );
}
export function Tracking({ path, follow }) {
  const [d, set] = useState<any>(),
    [failed, fail] = useState(false),
    [cap, size] = useState(180),
    [region, pick] = useState("global"),
    [tab, show] = useState(target[path] ?? 0),
    [real, toggle] = useState(0);
  const [report, archive] = useState<any>(),
    [cmd, ask] = useState<any>(),
    [msg, note] = useState(""),
    [busy, wait] = useState(false);
  const modal = useRef<HTMLDialogElement>(null),
    seq = useRef(0);
  useEffect(() => {
    let alive = true;
    async function load() {
      const n = ++seq.current;
      try {
        const r = await fetch("/api/tracking", {
          cache: "no-store",
          redirect: "error",
          signal: AbortSignal.timeout(6000),
        });
        const value = await r.json();
        if (!value.paper) throw Error();
        if (alive && n === seq.current) {
          set(value);
          fail(false);
        }
      } catch {
        if (alive && n === seq.current) fail(true);
      }
    }
    load();
    const timer = setInterval(load, tab === 2 || tab === 1 ? 3000 : 10000);
    fetch("/p24/results")
      .then((r) => (r.ok ? r.json() : null))
      .then(archive)
      .catch(() => {});
    return () => {
      alive = false;
      clearInterval(timer);
    };
  }, [tab]);
  useEffect(() => {
    if (cmd) {
      note("");
      modal.current?.showModal();
    }
  }, [cmd]);
  if (!d)
    return (
      <section role="status">
        {failed
          ? "Tracking nicht verfügbar · Anmeldung prüfen"
          : "Paper-Portfolios laden …"}
      </section>
    );
  const items = d.items.filter((p) => p.capital === cap),
    p = items.find((a) => a.region === region) || items[0];
  const stale = failed || !d.stamp || Date.now() - d.stamp > 30000;
  const selected = p.legs.filter(opened);
  const fees = p.legs.reduce((s, a) => s + Number(a.fees), 0),
    funding = p.legs.reduce((s, a) => s + Number(a.funding), 0);
  return (
    <>
      <div className="p28-tools">
        <div className="p28-switch">
          {["Paper", "Echtkonten", "Testnet"].map((x, i) => (
            <button key={x} aria-pressed={real === i} onClick={() => toggle(i)}>
              {x}
            </button>
          ))}
        </div>
        {!real && (
          <div className="p28-switch">
            {[180, 500].map((n) => (
              <button key={n} aria-pressed={cap === n} onClick={() => size(n)}>
                {n} USDC
              </button>
            ))}
          </div>
        )}
        <small>Keine Echtgeldorders</small>
      </div>
      {real === 2 ? (
        <Testnet />
      ) : real ? (
        <Connections overview />
      ) : (
        <>
          <div className="p27-cards">
            {items.map((a) => (
              <article
                key={a.id}
                onClick={() => pick(a.region)}
                className={"p28-card p36-card " + (p === a ? "chosen" : "")}
              >
                <div className="p28-line">
                  <b>{names[a.region]}</b>
                  <span>
                    {d.halt || a.halt
                      ? "Gesperrt"
                      : stale || a.stale
                        ? "Daten prüfen"
                        : "● Paper"}
                  </span>
                </div>
                <div className="p28-number">
                  {fmt(a.equity)} <small>{a.currency}</small>
                </div>
                <div className="p28-line">
                  {net(a) > 0 ? "+" : ""}
                  {fmt(net(a), 4)} {a.currency} · {pct(net(a) / cap)}
                  <button aria-pressed={a === p} onClick={() => pick(a.region)}>
                    {a === p ? "Ausgewählt" : "Details"}
                  </button>
                </div>
                <Line points={a.series} />
                <div className="p28-stats">
                  <div>
                    Heute<b>{fmt(a.dayNet, 3)}</b>
                  </div>
                  <div>
                    Woche<b>{fmt(a.weekNet, 3)}</b>
                  </div>
                  <div>
                    Max. DD<b>{pct(a.maxDD)}</b>
                  </div>
                </div>
              </article>
            ))}
          </div>
          <div className="p27-info">
            <span className={stale || d.issues?.length ? "warn" : "up"}>
              <Activity size={15} />
              {stale
                ? "Tracking veraltet"
                : d.issues?.join(" · ") || "Feeds aktuell"}{" "}
              · {when(d.stamp)}
            </span>
            <button
              className="p36-stop"
              onClick={() =>
                ask({ id: "all", revision: d.revision, halt: !d.halt })
              }
            >
              {d.halt ? "Globalen Stopp lösen" : "Not-Aus · alle neuen Läufe"}
            </button>
          </div>
          <div className="p28-switch">
            {tabs.map((x, i) => (
              <button key={x} onClick={() => show(i)} aria-pressed={i === tab}>
                {x}
              </button>
            ))}
          </div>
          {tab === 0 && (
            <section>
              <div className="p27-title">
                <h2>{names[p.region]} · Verteilung</h2>
                <small>
                  Seit {when(p.started)} · {selected.length}/{p.controls.count}{" "}
                  Positionen
                </small>
              </div>
              <Table
                head={[
                  "Strategie",
                  "Budget",
                  "Kontowert",
                  "Netto",
                  "Max. DD",
                  "Status",
                ]}
                rows={p.legs.map((a, i) => [
                  title(a.label),
                  p.alloc[i] + " % · " + a.capital,
                  fmt(a.equity),
                  fmt(net(a), 4),
                  pct(a.maxDD),
                  !a.capital ? "Inaktiv" : a.locked ? "Gesperrt" : a.reason,
                ])}
              />
              <div className="p27-info">
                <span>
                  Gebühren {fmt(fees, 4)} · Funding {fmt(funding, 4)}{" "}
                  {p.currency}
                </span>
                <span>
                  Gebunden {fmt(p.used)} · Frei{" "}
                  {fmt(Math.max(0, p.equity - p.used))} {p.currency}
                </span>
                <span>
                  DD {pct(p.dd)} / {p.controls.dd} % · Monat {pct(p.monthly)}
                </span>
              </div>
              <p>
                Vergleich pro Handelsplatz mit gleichem Startkapital. Geld- und
                Briefkurse, verfügbare Tiefe und Mindestgrößen bestimmen die
                Ausführung. Funding nutzt beobachtete Mittelpunkte. Keine
                Serverkosten.
              </p>
              <Table
                head={[
                  "Position",
                  "Richtung",
                  "Menge",
                  "Einstieg",
                  "Letzte Bewertung",
                ]}
                rows={selected.map((a) => [
                  a.position?.coin || "BTC Spot",
                  +a.position?.qty < 0 ? "Short" : "Long",
                  a.position?.qty || a.qty,
                  fmt(a.position?.price || a.entry, 4),
                  when(a.stamp),
                ])}
              />
            </section>
          )}
          {(tab === 1 || tab === 2) &&
            p.currency === "USDC" &&
            ["global", "hl"].includes(p.region) && (
              <Pulse data={d.pulse} p={p} />
            )}
          {tab === 1 && <Studies d={d} p={p} report={report} />}
          {tab === 2 && <Wallets d={d} follow={follow} />}
          {tab === 3 && <Controls p={p} d={d} ask={ask} />}
          {tab === 4 && (
            <section>
              <h2>Paper-Ausführungen · {names[p.region]}</h2>
              <Table
                head={[
                  "Zeit",
                  "Strategie",
                  "Markt",
                  "Aktion",
                  "Kurs",
                  "Gebühr",
                  "Netto",
                ]}
                rows={p.events.map((e) => [
                  when(e.stamp),
                  title(e.mode),
                  e.coin,
                  e.action,
                  fmt(e.price, 5),
                  fmt(e.fee, 4),
                  fmt(e.net, 4),
                ])}
              />
            </section>
          )}
          {tab === 5 && (
            <section>
              <h2>System · {d.freeGB ?? "–"} GB frei</h2>
              <p>
                Kursqualität · {d.quality || "Prüfung"} · {d.deferred ?? 0}{" "}
                zurückgestellte API-Abrufe seit Neustart
              </p>
              <h2>P40 · Öffentliche Testnet-Orderbücher</h2>
              <Table
                head={["Handelsplatz", "Lesetest", "Antwortzeit"]}
                rows={Object.entries(d.probes || {}).map(
                  ([name, v]: [string, any]) => [
                    name,
                    v.ok ? "Erfolgreich" : "Prüfen",
                    v.ms + " ms",
                  ],
                )}
              />
              <p>
                Private Bybit-Testnet-Prüfung über den Tab Testnet.
                Echtgeldhandel gesperrt.
              </p>
              <p>
                {d.gaps} Kurslücken · Hyperliquid-Testnet{" "}
                {d.testnet ? "Lesetest erfolgreich" : "ungeprüft oder gestört"}{" "}
                · Discord {d.discord ? "konfiguriert" : "nicht eingerichtet"} ·{" "}
                {when(d.checked)}
              </p>
              <Table
                head={["Studie", "Status", "Varianten", "Zieltreffer¹"]}
                rows={(d.studies || []).map((s) => [
                  s.name,
                  s.issue ? "Prüfen · " + s.status : s.status,
                  s.n ?? "–",
                  s.hits ?? "–",
                ])}
              />
              <p>
                ¹ Nur vorläufiger Vergleich der berichteten Rendite und
                Rückgänge. Zeiträume, Kosten und Auflösung können abweichen.
                Versiegelte Ergebnisse bleiben gesperrt.
              </p>
              <Table
                head={["Zeit", "Meldungen"]}
                rows={d.alerts.map((x) => [when(x.time), x.text])}
              />
            </section>
          )}
        </>
      )}
      <dialog
        ref={modal}
        className="p30-dialog"
        onClose={() => {
          ask(null);
          modal.current?.querySelector("form")?.reset();
        }}
      >
        <form
          className="p29-form"
          method="post"
          onSubmit={async (e) => {
            e.preventDefault();
            wait(true);
            try {
              const r = await fetch("/api/tracking", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                  ...cmd,
                  password: new FormData(e.currentTarget).get("password"),
                }),
              });
              if (!r.ok) {
                note(
                  r.status === 403
                    ? "Passwort prüfen."
                    : r.status === 429
                      ? "Bitte später erneut versuchen."
                      : "Verteilung, Revision und offene Positionen prüfen.",
                );
                return;
              }
              const value = await r.json();
              seq.current++;
              set(value);
              modal.current.close();
            } catch {
              note("Aktuellen Stand neu laden.");
            } finally {
              wait(false);
            }
          }}
        >
          <h2>
            {cmd?.id} ·{" "}
            {cmd?.controls
              ? "Grenzen speichern"
              : cmd?.halt
                ? "Not-Aus"
                : "Stopp lösen"}
          </h2>
          {cmd?.controls && (
            <p>
              Neue Gewichtung oder Strategien ersetzen die aktuelle
              Portfolio-Kurve. Kontrollen bleiben erhalten.
            </p>
          )}
          <label>
            Quant-Passwort
            <input
              type="password"
              name="password"
              required
              autoComplete="off"
            />
          </label>
          <p>{msg}</p>
          <div className="p27-picker">
            <button
              type="button"
              disabled={busy}
              onClick={() => modal.current.close()}
            >
              Abbrechen
            </button>
            <button className="p29-save" disabled={busy}>
              Bestätigen
            </button>
          </div>
        </form>
      </dialog>
    </>
  );
}
