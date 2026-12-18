import { Tracking } from "./tracking";
import { Testnet } from "./testnet";
import { Connections } from "./connections";
import React, { useEffect, useState } from "react";
import { Activity, ArrowUpRight, Radio, ShieldCheck } from "lucide-react";

export const paperViews = [
  "overview",
  "following",
  "quotes",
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

function useFollowing(enabled: boolean) {
  const [state, set] = useState(null);
  useEffect(() => {
    if (!enabled) return;
    let active = true;
    const load = async () => {
      try {
        const res = await fetch("/api/follow", {
          cache: "no-store",
          signal: AbortSignal.timeout(4500),
        });
        if (!res.ok || res.redirected) throw Error();
        const x = await res.json();
        if (!x.paper || !Array.isArray(x.books)) throw Error();
        if (active) set(x);
      } catch {
        if (active) set(null);
      }
    };
    load();
    const t = setInterval(load, 5000);
    return () => {
      active = false;
      clearInterval(t);
    };
  }, [enabled]);
  return state;
}
function Accounts({ data, follow, detail }) {
  const [capital, setCapital] = useState(200),
    [rule, select] = useState("Wallet"),
    [venue, pick] = useState("Bybit");
  const modes = Array.from(
    new Set<string>(follow?.books.map((a) => a.mode) ?? []),
  );
  const spot = rule === "Spot" || !follow;
  const list = spot
    ? data.venues.flatMap((v) => v.accounts)
    : follow.books.filter((a) => a.mode === rule);
  const selected = list.filter((a) => a.capital === capital);
  const age = follow ? data.now - follow.updated : Infinity;
  const stale = (a) =>
    age > 25000 ||
    (a.position &&
      data.now - (follow.quotes[a.venue + "/" + a.position.coin]?.[0] ?? 0) >
        25000);
  const walletOK =
    follow &&
    follow.scans > 0 &&
    !follow.partial &&
    data.now - follow.cursor < 160000 &&
    data.now < follow.until &&
    age < 25000;
  if (detail && !follow)
    return (
      <section role="status">
        Wallet-Daten ausstehend · automatischer Neuversuch
      </section>
    );
  return (
    <>
      <div className="p28-tools">
        <div className="p28-select">
          <select
            aria-label="Vergleich auswählen"
            value={spot ? "Spot" : rule}
            onChange={(e) => select(e.target.value)}
          >
            {!detail && <option value="Spot">Spot · aktive Profile</option>}
            {modes.map((m) => (
              <option key={m} value={m}>
                Perp · {m === "Wallet" ? "Wallet Following" : m}
              </option>
            ))}
          </select>
        </div>
        <div className="p28-switch">
          {[120, 200].map((n) => (
            <button
              key={n}
              aria-pressed={capital === n}
              onClick={() => setCapital(n)}
            >
              {n} USDC
            </button>
          ))}
        </div>
      </div>
      {!follow && (
        <p role="status">
          Wallet-Daten ausstehend · Spot-Konten bleiben verfügbar.
        </p>
      )}
      <div className="p28-pair">
        {selected.map((a) => {
          const net = +a.equity - capital;
          const current = spot
            ? data.venues.find((v) => v.venue === a.venue).fresh
            : !stale(a);
          const side = spot
            ? +a.qty
              ? "Long"
              : status(a)
            : a.position
              ? (+a.position.qty > 0 ? "Long " : "Short ") + a.position.coin
              : a.reason;
          return (
            <article className="p28-card qp-chart" key={a.id}>
              <div className="p28-line">
                <b>{a.venue}</b>
                <span>
                  {spot ? "Spot" : "Perpetual"} · {a.mode}
                </span>
              </div>
              <div className="p28-number">
                {num(a.equity)} <small>USDC</small>
              </div>
              <div className="p28-line">
                <span className="qp-net">
                  {net > 0 ? "+" : ""}
                  {num(net)} USDC · {num((net / capital) * 100)} %
                </span>
                <b>{current ? side : "Veraltet"}</b>
              </div>
              <div className="p28-stats">
                <div>
                  Start<b>{a.capital} USDC</b>
                </div>
                <div>
                  Max. DD¹<b>{num(+a.maxDD * 100)} %</b>
                </div>
                <div>
                  Gebühren<b>{num(a.fees, 4)}</b>
                </div>
              </div>
            </article>
          );
        })}
      </div>
      <div className="p27-info">
        <span>
          ¹ Beobachteter Rückgang · getrennte Paper-Konten, kein Gesamtsaldo
        </span>
        <a href={detail ? "#overview" : "#following"}>
          {detail ? "Dashboard" : "Wallet Following"} <ArrowUpRight size={14} />
        </a>
      </div>
      {follow && (
        <section>
          <div className="p27-title">
            <h2>Wallet Following</h2>
            <span className={walletOK ? "up" : "warn"}>
              {walletOK
                ? "Erfassung aktiv"
                : data.now >= follow.until
                  ? "Erfassung beendet"
                  : follow.scans === 0 && !follow.partial
                    ? "Erster Abruf"
                    : "Daten prüfen"}
            </span>
          </div>
          <div className="p28-counts">
            {[
              ["Pool", follow.pool],
              ["Engere Auswahl", follow.eligible],
              ["Einstiege erkannt", follow.signals],
              ["In Prüfung", follow.waiting],
              ["Bestätigt", follow.confirmed],
              ["Abgelaufen", follow.expired],
            ].map(([k, v]) => (
              <div key={k}>
                <small>{k}</small>
                <b>{v}</b>
              </div>
            ))}
          </div>
          <p>
            {follow.scans
              ? "Letzter Abruf bis " + time(follow.cursor)
              : "Noch kein vollständiger Abruf"}{" "}
            · {follow.missing} fehlende Wallet-Minuten · {follow.gaps}{" "}
            Kursunterbrechungen
          </p>
          {detail && (
            <>
              <p>
                Die engere Auswahl nutzt mindestens vier Stunden historische
                Haltedauer. „Pool 24“ testet die gesamte Gruppe. Bestätigung
                nach fünf weiteren abgeschlossenen Minuten. Ausführung
                frühestens beim nächsten beobachteten Orderbuch. Feste Rangliste
                bis {time(follow.cutoff)} aus abgeschlossenen Tagen. Neue
                Wallet-Signale werden bis {time(follow.until)} aufgenommen.
              </p>
              <Rows
                head={[
                  "Signal",
                  "Wallet",
                  "Markt",
                  "Richtung",
                  "Gruppe",
                  "Bestätigt",
                ]}
                rows={follow.recent.map((r) => [
                  time(r.stamp),
                  r.alias.slice(0, 8),
                  r.coin,
                  r.direction > 0 ? "Long" : "Short",
                  r.eligible ? "Eng" : "Pool",
                  r.confirmed ? "Ja" : "Nein",
                ])}
              />
            </>
          )}
        </section>
      )}
      {detail && follow && (
        <>
          <section>
            <div className="p27-title">
              <h2>Strategievergleich · {capital} USDC</h2>
              <div className="p28-switch">
                {["Bybit", "Hyperliquid"].map((v) => (
                  <button
                    key={v}
                    aria-pressed={venue === v}
                    onClick={() => pick(v)}
                  >
                    {v}
                  </button>
                ))}
              </div>
            </div>
            <Rows
              head={[
                "Regel",
                "Netto",
                "Max. DD",
                "Abschlüsse",
                "Reduziert",
                "Verpasst",
                "Status",
              ]}
              rows={follow.books
                .filter((a) => a.venue === venue && a.capital === capital)
                .map((a) => [
                  a.mode,
                  num(+a.equity - a.capital, 4),
                  num(+a.maxDD * 100) + " %",
                  a.closed,
                  a.scaled,
                  a.missed,
                  stale(a) ? "Veraltet" : a.reason,
                ])}
            />
            <p>
              Alle neun Regeln laufen parallel je Handelsplatz und Kapital.
              Wallet-Limit halbiert erneute Einstiege derselben Wallet binnen 30
              Tagen. DD-Bremse reduziert ab 10 % auf die Hälfte und ab 15 % auf
              ein Viertel. Kombiniert wendet beide Faktoren an. Ab 19 % sperrt
              das Konto weitere Einstiege.
            </p>
            <p>
              Perpetuals · Modellkosten je Seite 5,5 bp bei Bybit und 4,5 bp bei
              Hyperliquid. Funding mit veröffentlichtem Satz und beobachtetem
              Mittelkurs. Offene oder veraltete Bewertungen sind vorläufig.
              Keine Serverkosten.
            </p>
          </section>
          <section>
            <h2>Perpetual-Journal</h2>
            <Rows
              head={["Zeit", "Konto", "Markt", "Aktion", "Menge", "Kurs"]}
              rows={follow.trades
                .filter((t) => t.id.startsWith(venue + "-" + capital + "-"))
                .map((t) => [
                  time(t.stamp),
                  t.id,
                  t.coin,
                  t.kind,
                  t.qty,
                  num(t.price, 5),
                ])}
            />
          </section>
        </>
      )}
    </>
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
  const follow = useFollowing(
    [
      "overview",
      "following",
      "positions",
      "orders",
      "journal",
      "limits",
      "allocation",
    ].includes(path),
  );
  if (path === "accounts")
    return (
      <div className="p27">
        <Connections />
        <Testnet />
      </div>
    );
  if ((!data || error) && path !== "quotes")
    return (
      <div className="p27">
        <Tracking key={path} path={path} follow={follow} />
      </div>
    );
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
      {path !== "quotes" && <Tracking key={path} path={path} follow={follow} />}
      <details
        className="p36-legacy"
        key={"legacy" + path}
        open={path === "quotes"}
      >
        <summary>
          {path === "quotes"
            ? "Spot-Feeds"
            : "Bisherige Kontrollläufe · 120 / 200 USDC"}
        </summary>
        <div className="p27">
          <div className="p27-info">
            <span className={current === 2 ? "up" : "warn"}>
              <Radio size={15} /> {current}/2 Spot-Feeds aktuell
            </span>
            <span>Nur Paper · USDC · keine Echtgeldorders</span>
            <span>{time(data.now)}</span>
          </div>

          {(overview || path === "following") && (
            <Accounts
              key={path}
              data={data}
              follow={follow}
              detail={!overview}
            />
          )}
          {path === "quotes" && (
            <div className="p27-cards">
              {data.venues.map((v) => (
                <section key={v.venue}>
                  <div className="p27-title">
                    <h2>{v.venue}</h2>
                    <span className={v.fresh ? "up" : "warn"}>
                      ● {v.fresh ? v.pair : "Feed prüfen"}
                    </span>
                  </div>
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
                </section>
              ))}
            </div>
          )}
          {overview && (
            <section>
              <div className="p27-title">
                <h2>Spot-Konten</h2>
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
                Vier unabhängige Vergleiche. Kontowerte enthalten offene
                Positionen zum Geldkurs. Kein Hebel, keine Serverkosten. Die
                Spot-Kurven unter Märkte zeigen Marktpreise.
              </p>
            </section>
          )}
          {path === "manage" && (
            <section>
              <h2>Spot-Strategie zuweisen</h2>
              <p>
                Für parallele Long/Short-Varianten siehe{" "}
                <a href="#following">Wallet Following</a>.
              </p>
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
          {follow &&
            ["positions", "orders", "limits", "allocation", "journal"].includes(
              path,
            ) && (
              <section>
                <div className="p27-title">
                  <h2>Perpetuals</h2>
                  <a href="#following">Alle Varianten ↗</a>
                </div>
                {path === "positions" ? (
                  <Rows
                    head={[
                      "Konto",
                      "Markt",
                      "Menge",
                      "Einstieg",
                      "Funding",
                      "Status",
                    ]}
                    rows={follow.books
                      .filter((a) => a.position)
                      .map((a) => [
                        a.id,
                        a.position.coin,
                        a.position.qty,
                        a.position.price,
                        num(a.funding, 5),
                        a.reason,
                      ])}
                  />
                ) : path === "orders" ? (
                  <Rows
                    head={["Konto", "Markt", "Richtung"]}
                    rows={follow.books
                      .filter((a) => a.pending || a.position?.exit)
                      .map((a) => [
                        a.id,
                        a.pending?.coin || a.position.coin,
                        a.position?.exit
                          ? "Ausstieg"
                          : a.pending.direction > 0
                            ? "Long"
                            : "Short",
                      ])}
                  />
                ) : path === "journal" ? (
                  <Rows
                    head={["Zeit", "Konto", "Markt", "Aktion", "Kurs"]}
                    rows={follow.trades.map((t) => [
                      time(t.stamp),
                      t.id,
                      t.coin,
                      t.kind,
                      t.price,
                    ])}
                  />
                ) : (
                  <Rows
                    head={[
                      "Konto",
                      "Wert",
                      "Max. DD",
                      "Gebühren",
                      "Funding",
                      "Lücken mit Position",
                    ]}
                    rows={follow.books
                      .filter((a) => a.position || a.closed)
                      .map((a) => [
                        a.id,
                        num(a.equity),
                        num(a.maxDD * 100) + " %",
                        num(a.fees, 4),
                        num(a.funding, 5),
                        a.exposed,
                      ])}
                  />
                )}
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
                Bewertung frühestens am nächsten beobachteten Orderbuch. Keine
                Order wird an die Börse gesendet.
              </p>
            </section>
          )}
          {(overview || path === "journal") && (
            <section>
              <h2>Spot-Journal</h2>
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
                Ein Stopp sperrt weitere Einstiege und löst ein Verkaufssignal
                aus. Lücken und fehlende Tiefe können den Ausstieg verzögern.
              </p>
            </section>
          )}
        </div>
      </details>
    </div>
  );
}
