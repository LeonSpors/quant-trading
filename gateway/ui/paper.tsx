import React, { useEffect, useState } from "react";
import { Activity, ArrowUpRight, Radio, ShieldCheck } from "lucide-react";

export const paperViews = [
  "overview",
  "manage",
  "versions",
  "accounts",
  "positions",
  "orders",
  "journal",
  "limits",
  "allocation",
];
const num = (n: unknown, d = 2) =>
  Number(n).toLocaleString("de-DE", {
    minimumFractionDigits: d,
    maximumFractionDigits: d,
  });
const time = (x: number) =>
  x
    ? new Date(x).toLocaleString("de-DE", {
        dateStyle: "short",
        timeStyle: "medium",
      })
    : "Start";
const status = (a) =>
  a.locked
    ? "Gesperrt"
    : a.paused
      ? "Einstiege pausiert"
      : a.pending
        ? a.pending === "buy"
          ? "Kaufsignal"
          : "Verkaufssignal"
        : a.reason;
function Chart({ history }) {
  const y = history.map((h) => Number(h[1]));
  if (y.length < 2)
    return <div className="p27-wait">Warte auf zweite Kursminute</div>;
  const min = Math.min(...y),
    max = Math.max(...y);
  const points = y
    .map((p, i) =>
      [
        (i * 400) / (y.length - 1),
        max === min ? 42 : 77 - (70 * (p - min)) / (max - min),
      ].join(","),
    )
    .join(" ");
  return (
    <svg
      viewBox="0 0 400 84"
      preserveAspectRatio="none"
      role="img"
      aria-label="Mittelkurs der letzten Minuten"
    >
      <polygon
        points={"0,84 " + points + " 400,84"}
        fill="currentColor"
        opacity=".06"
      />
      <polyline
        points={points}
        stroke="currentColor"
        strokeWidth="2"
        fill="none"
        vectorEffect="non-scaling-stroke"
      />
    </svg>
  );
}
function Rows({ head, rows }) {
  return (
    <div className="p27-grid">
      {rows.length === 0 ? (
        <p>Keine Einträge für diese Ansicht.</p>
      ) : (
        rows.map((row, i) => (
          <div className="p27-row" key={i}>
            {row.map((v, j) => (
              <div key={j}>
                <small>{head[j]}</small>
                {v}
              </div>
            ))}
          </div>
        ))
      )}
    </div>
  );
}

async function request(body?: unknown) {
  const r = await fetch("/api/paper", {
    cache: "no-store",
    signal: AbortSignal.timeout(6000),
    ...(body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : {}),
  });
  if (r.redirected) {
    location.assign("/login");
    throw Error();
  }
  if (!r.ok) throw Error();
  const d = await r.json();
  if (!d.paper) throw Error();
  return d;
}
function Edit({ account: a, save }) {
  const [mode, setMode] = useState(a.mode),
    [budget, setBudget] = useState(a.budget),
    [limit, setLimit] = useState(a.limit),
    [paused, setPaused] = useState(a.paused),
    [busy, setBusy] = useState(false);
  const changed = mode !== a.mode || budget !== a.budget || limit !== a.limit;
  const fixed = Number(a.qty) > 0 || a.locked;
  return (
    <form
      className="p27-form"
      onSubmit={async (e) => {
        e.preventDefault();
        setBusy(true);
        try {
          await save({
            id: a.id,
            revision: a.revision,
            mode,
            budget,
            limit,
            paused,
          });
        } finally {
          setBusy(false);
        }
      }}
    >
      <label>
        Strategie
        <select
          disabled={fixed}
          value={mode}
          onChange={(e) => setMode(e.target.value)}
        >
          <option>Trend</option>
          <option>Ausbruch</option>
        </select>
      </label>
      <label>
        Budget je Einstieg
        <select
          disabled={fixed}
          value={budget}
          onChange={(e) => setBudget(+e.target.value)}
        >
          {[10, 25, 50].map((n) => (
            <option key={n} value={n}>
              {n} %
            </option>
          ))}
        </select>
      </label>
      <label>
        Drawdown-Stopp
        <select
          disabled={fixed}
          value={limit}
          onChange={(e) => setLimit(+e.target.value)}
        >
          {[5, 10, 15].map((n) => (
            <option key={n} value={n}>
              {n} %
            </option>
          ))}
        </select>
      </label>
      <label className="p27-check">
        <input
          type="checkbox"
          checked={paused}
          onChange={(e) => setPaused(e.target.checked)}
        />{" "}
        Neue Einstiege pausieren
      </label>
      <button
        disabled={
          busy ||
          (!changed && paused === a.paused) ||
          (fixed && changed) ||
          a.locked
        }
      >
        Revision {a.revision + 1} speichern
      </button>
      <p>
        {fixed
          ? "Bei offener Position oder Risikostopp bleiben die Parameter gesperrt. "
          : ""}
        {mode === "Trend"
          ? "Trend vergleicht den 5- und 15-Minuten-Mittelwert mit 0,1 % Abstand."
          : "Einstieg über dem Hoch der letzten 15 Minuten, Ausstieg unter dem Tief der letzten fünf Minuten."}{" "}
        Grundlage sind beobachtete Minutenendwerte. Änderungen gelten sofort für
        das gewählte Paper-Konto.
      </p>
    </form>
  );
}

export function Paper({ path }) {
  const [data, set] = useState(null),
    [error, fail] = useState(false),
    [msg, note] = useState(""),
    [id, choose] = useState("Bybit-200");
  useEffect(() => {
    let live = true;
    async function poll() {
      try {
        const x = await request();
        if (live) {
          set((prev) => (!prev || prev.now <= x.now ? x : prev));
          fail(false);
        }
      } catch {
        if (live) fail(true);
      }
    }
    poll();
    const t = setInterval(poll, 5000);
    return () => {
      live = false;
      clearInterval(t);
    };
  }, []);
  if (!data || error)
    return (
      <section role="status">
        {error
          ? "Paper-Engine nicht erreichbar · automatischer Neuversuch"
          : "Konten werden geladen …"}
      </section>
    );
  const accounts = data.venues.flatMap((v) => v.accounts);
  const a = accounts.find((a) => a.id === id);
  const save = async (body) => {
    try {
      set(await request(body));
      note("Revision für " + body.id + " gespeichert.");
    } catch {
      note(
        "Speichern fehlgeschlagen. Aktuellen Stand und offene Position prüfen.",
      );
    }
  };
  const overview = path === "overview";
  const current = data.venues.filter((v) => v.fresh).length;
  const live = (a) => data.venues.find((v) => v.venue === a.venue).fresh;
  return (
    <div className="p27">
      <div className="p27-info">
        <span className={current === 2 ? "up" : "warn"}>
          <Radio size={15} /> {current}/2 Feeds aktuell
        </span>
        <span>Nur Paper · USDC · keine Echtgeldorders</span>
        <span>{time(data.now)}</span>
      </div>
      {(overview || path === "accounts") && (
        <div className="p27-cards">
          {data.venues.map((v) => (
            <section key={v.venue}>
              <div className="p27-title">
                <h2>{v.venue}</h2>
                <span className={v.fresh ? "up" : "warn"}>
                  ● {v.fresh ? v.pair : "Feed prüfen"}
                </span>
              </div>
              {overview ? (
                <>
                  <strong>
                    {v.quote ? num((+v.quote[1] + +v.quote[3]) / 2) : "—"}{" "}
                    <small>USDC</small>
                  </strong>
                  <Chart history={v.history} />
                  <div className="p27-info">
                    <span>Geld {v.quote ? num(v.quote[1]) : "—"}</span>
                    <span>Brief {v.quote ? num(v.quote[3]) : "—"}</span>
                    <span>{v.history.length}/17 Min.</span>
                  </div>
                </>
              ) : (
                <>
                  <small>Privates Konto · nur Lesen</small>
                  <strong>
                    {!v.link
                      ? "Nicht verknüpft"
                      : v.link.error
                        ? "Zugriff prüfen"
                        : num(v.link.usdc) + " USDC"}
                  </strong>
                  <p>
                    {v.link?.stamp
                      ? time(v.link.stamp)
                      : v.venue === "Bybit"
                        ? "Ein schreibgeschützter API-Zugang ist optional."
                        : "Für den Spot-Bestand genügt die öffentliche Wallet-Adresse."}
                  </p>
                  <p>
                    {v.pair} · Mindestwert {v.minimum} USDC · Schritt {v.step} ·
                    Gebührenmodell {v.bps} bp je Seite
                  </p>
                </>
              )}
            </section>
          ))}
        </div>
      )}
      {overview && (
        <section>
          <div className="p27-title">
            <h2>Paper-Konten</h2>
            <a href="#manage">
              Strategie wählen <ArrowUpRight size={15} />
            </a>
          </div>
          <Rows
            head={[
              "Handelsplatz",
              "Start",
              "Kontowert",
              "Netto",
              "Strategie",
              "Status",
            ]}
            rows={accounts.map((a) => [
              a.venue,
              a.capital,
              num(a.equity),
              <span className={+a.equity >= a.capital ? "up" : "warn"}>
                {num(+a.equity - a.capital)}
              </span>,
              a.mode + " · v" + a.revision,
              live(a) ? status(a) : "Veraltet",
            ])}
          />
          <p>
            Vier unabhängige Vergleiche. Kontowerte enthalten offene Positionen
            zum Geldkurs. Kein Hebel, keine Serverkosten. Kurven zeigen
            Marktpreise.
          </p>
        </section>
      )}
      {path === "manage" && (
        <section>
          <h2>Strategie zuweisen</h2>
          <div className="p27-picker">
            {accounts.map((x) => (
              <button
                key={x.id}
                aria-pressed={x.id === id}
                onClick={() => {
                  choose(x.id);
                  note("");
                }}
              >
                {x.venue} · {x.capital} USDC
              </button>
            ))}
          </div>
          <Edit key={a.id + a.revision} account={a} save={save} />
          <p role="status">{msg}</p>
        </section>
      )}
      {path === "versions" && (
        <section>
          <h2>Letzte Änderungen</h2>
          <Rows
            head={[
              "Zeit",
              "Konto",
              "Revision",
              "Modul",
              "Budget",
              "Stopp",
              "Einstieg",
            ]}
            rows={data.revisions.map((x) => [
              time(x.stamp),
              x.id,
              "v" + x.revision,
              x.mode,
              x.budget + " %",
              x.limit + " %",
              x.paused ? "Pausiert" : "Aktiv",
            ])}
          />
        </section>
      )}
      {path === "positions" && (
        <section>
          <h2>Offene Spot-Positionen</h2>
          <Rows
            head={["Konto", "Menge", "Einstieg", "Wert", "Status"]}
            rows={accounts
              .filter((a) => +a.qty)
              .map((a) => [
                a.id,
                a.qty,
                num(a.entry),
                num(+a.equity - a.cash),
                live(a) ? status(a) : "Veraltet",
              ])}
          />
        </section>
      )}
      {path === "orders" && (
        <section>
          <h2>Offene Paper-Signale</h2>
          <Rows
            head={["Konto", "Zeit", "Richtung", "Status"]}
            rows={accounts
              .filter((a) => a.pending)
              .map((a) => [
                a.id,
                time(a.signal),
                a.pending === "buy" ? "Kauf" : "Verkauf",
                live(a) ? status(a) : "Feed prüfen",
              ])}
          />
          <p>
            Bewertung frühestens am nächsten beobachteten Orderbuch. Keine Order
            wird an die Börse gesendet.
          </p>
        </section>
      )}
      {(overview || path === "journal") && (
        <section>
          <h2>Paper-Journal</h2>
          <Rows
            head={["Zeit", "Konto", "Richtung", "Kurs", "Menge", "Gebühr"]}
            rows={data.trades
              .slice(0, overview ? 5 : 100)
              .map((e) => [
                time(e.stamp),
                e.id + " · v" + e.revision,
                e.side === "buy" ? "Kauf" : "Verkauf",
                num(e.price),
                e.size,
                num(e.fee, 4),
              ])}
          />
          <p>
            Modellwerte auf Basis beobachteter Geld- und Briefkurse mit
            verfügbarer Markttiefe. Tatsächliche Ausführbarkeit ist nicht
            belegt.
          </p>
        </section>
      )}
      {path === "allocation" && (
        <section>
          <h2>
            <Activity size={17} /> Kapital je Konto
          </h2>
          <Rows
            head={[
              "Konto",
              "Frei",
              "Gebunden",
              "Gebühren",
              "Budget",
              "Kontowert",
            ]}
            rows={accounts.map((a) => [
              a.id,
              num(a.cash),
              num(+a.equity - a.cash),
              num(a.fees, 4),
              a.budget + " %",
              num(a.equity),
            ])}
          />
        </section>
      )}
      {path === "limits" && (
        <section>
          <h2>
            <ShieldCheck size={17} /> Risiko je Konto
          </h2>
          <Rows
            head={[
              "Konto",
              "Höchstwert",
              "Rückgang",
              "Max. beobachtet",
              "Stopp",
              "Datenlücken",
            ]}
            rows={accounts.map((a) => [
              a.id,
              num(a.peak),
              num(100 * a.dd) + " %",
              num(100 * a.maxDD) + " %",
              a.locked ? "Gesperrt" : a.limit + " %",
              data.venues.find((v) => v.venue === a.venue).gaps,
            ])}
          />
          <p>
            Ein Stopp sperrt weitere Einstiege und löst ein Verkaufssignal aus.
            Lücken und fehlende Tiefe können den Ausstieg verzögern.
          </p>
        </section>
      )}
    </div>
  );
}
