import { Plan } from "./plan";
import React, { useEffect, useRef, useState } from "react";
import { ShieldCheck } from "lucide-react";

const platforms = { eu: "Bybit EU", global: "Bybit Global", hl: "Hyperliquid" };
const errors = {
  plan: "Bitte ganze Werte und mindestens 10 USDC je Einsatz wählen.",
  position: "Bei offener Position ist nur eine Einstiegspause möglich.",
  revision: "Plan wurde inzwischen geändert. Bitte neu laden.",
  source: "Handelsplatz nicht erreichbar oder Antwort ungültig.",
  bybit: "Region, API-Zugang und IP-Freigabe bei Bybit prüfen.",
  permissions:
    "Erlaubt sind Lesezugriff oder ausschließlich Spot- und Kontrakthandel. Weitere Rechte bei Bybit entfernen.",
  ip: "Bitte ausschließlich die angezeigte Server-IP bei Bybit freigeben.",
  name: "Für den Kontonamen bitte Buchstaben, Zahlen, Leerzeichen, Punkt oder Bindestrich verwenden.",
  address: "Öffentliche 0x-Adresse mit 40 Hexadezimalstellen eingeben.",
  credentials: "Bitte beide Felder des systemgenerierten API-Zugangs prüfen.",
  password: "Quant-Passwort stimmt nicht.",
  limit: "Zu viele Versuche. Bitte fünf Minuten warten.",
  busy: "Eine andere Verbindung wird geprüft.",
  exists: "Dieser Zugang ist bereits verbunden.",
  storage: "Kontospeicher nicht verfügbar.",
};
const money = (x) =>
  Number(x).toLocaleString("de-DE", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 6,
  }) + " USDC";

async function api(body?: object) {
  const r = await fetch("/api/connections", {
    cache: "no-store",
    redirect: "error",
    ...(body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : {}),
  });
  const result = await r.json();
  if (!r.ok) throw new Error(errors[result.error] || "Eingaben prüfen.");
  return result;
}

export function Connections({ overview = false }) {
  const [data, set] = useState<any>(null);
  const [venue, pick] = useState("");
  const [busy, wait] = useState(false);
  const [failed, fail] = useState(false);
  const [notice, note] = useState("");
  const generation = useRef(0);
  useEffect(() => {
    let active = true;
    async function refresh() {
      const n = ++generation.current;
      try {
        const result = await api();
        if (active && generation.current === n) {
          set(result);
          fail(false);
        }
      } catch {
        if (active && generation.current === n) fail(true);
      }
    }
    refresh();
    const id = setInterval(refresh, 15000);
    return () => {
      active = false;
      clearInterval(id);
    };
  }, []);
  const cards = data?.cards || {};
  const removing = !!cards[venue];
  const dialog = useRef<HTMLDialogElement>(null);
  const pending = useRef<any>(null);
  const [problem, report] = useState("");
  function confirm(body) {
    report("");
    note("");
    pending.current = body;
    dialog.current.showModal();
  }
  async function send(body) {
    wait(true);
    note("");
    report("");
    try {
      const result = await api(body);
      if (body.action === "test") {
        note(
          "Abruf erfolgreich · " +
            money(result.usdc) +
            (result.access === "trade"
              ? " · Handelsrechte vorhanden"
              : " · Lesezugriff") +
            " · noch nicht gespeichert",
        );
      } else {
        generation.current++;
        set(result);
        fail(false);
        pick("");
        dialog.current.close();
        note(
          body.action === "remove"
            ? "Verbindung aus Quant entfernt."
            : body.action === "plan"
              ? "Paper-Plan gespeichert."
              : "Konto verbunden.",
        );
      }
    } catch (err) {
      const message =
        err instanceof TypeError
          ? "Verbindung prüfen und ggf. erneut anmelden."
          : err.message;
      if (dialog.current?.open) report(message);
      else note(message);
    } finally {
      wait(false);
    }
  }
  function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const action = (
      (e.nativeEvent as SubmitEvent).submitter as HTMLButtonElement
    )?.value;
    if (!action || busy) return;
    const body = {
      ...Object.fromEntries(new FormData(e.currentTarget)),
      venue,
      action,
    };
    if (action === "test") send(body);
    else confirm(body);
  }
  if (!data)
    return (
      <section role="status">
        {failed
          ? "Konten nicht erreichbar. Bitte Anmeldung prüfen."
          : "Konten werden geladen …"}
      </section>
    );
  if (overview && !Object.keys(cards).length)
    return (
      <div className="p27-info">
        Simulation · keine privaten Konten verbunden
        <a href="#accounts">Konto hinzufügen ↗</a>
      </div>
    );
  return (
    <>
      <div className="p27-title">
        <h2>
          <ShieldCheck size={18} /> Private Konten
        </h2>
        {overview ? (
          <a href="#accounts">Verwalten ↗</a>
        ) : (
          <small>Nur Paper · keine Echtgeldorders</small>
        )}
      </div>
      {failed && (
        <div role="alert" className="warn">
          Aktualisierung fehlgeschlagen
        </div>
      )}
      <div className="p27-cards">
        {Object.entries(platforms).map(([id, title]) => {
          const c = cards[id];
          if (overview && !c) return null;
          const fresh = c?.stamp && !failed && Date.now() - c.stamp < 180000;
          return (
            <article
              className={fresh ? "p28-card p29-linked" : "p29-off"}
              key={id}
            >
              <div className="p28-line">
                <b>{title}</b>
                <span>{id === "hl" ? "Spot" : "Unified"}</span>
              </div>
              <div className="p29-name">{c?.name || "Nicht verbunden"}</div>
              {c?.access && (
                <span>
                  {c.access === "trade"
                    ? "Schlüssel mit Handelsrechten · nur Paper"
                    : "Lesezugriff"}
                </span>
              )}
              {c && (
                <div className="p29-sum">
                  {fresh
                    ? money(c.usdc)
                    : c.error || failed
                      ? "Zugriff prüfen"
                      : "Wird aktualisiert …"}
                </div>
              )}
              <div className="p28-line">
                <span>
                  {fresh
                    ? new Date(c.stamp).toLocaleTimeString("de-DE")
                    : c
                      ? "Status prüfen"
                      : id === "hl"
                        ? "Wallet-Adresse"
                        : "API · HMAC"}
                </span>
                {!overview && (
                  <button
                    disabled={busy}
                    aria-expanded={venue === id}
                    onClick={() => {
                      pick(id === venue ? "" : id);
                      note("");
                    }}
                  >
                    {venue === id ? "Schließen" : c ? "Trennen" : "Verbinden"}
                  </button>
                )}
              </div>
            </article>
          );
        })}
      </div>
      {venue && (
        <section>
          <h2>
            {platforms[venue]} {removing ? "trennen" : "verbinden"}
          </h2>
          <p>
            {removing ? (
              "Zugang und zugehörigen Paper-Plan mit Verlauf entfernen? Die unabhängigen Studien laufen weiter."
            ) : venue === "hl" ? (
              "Öffentliche Adresse des Haupt- oder Unterkontos. Ein Abruf bestätigt keinen Besitz. Niemals Private Key oder Seed eingeben."
            ) : (
              <>
                Bei Bybit unter API einen systemgenerierten Schlüssel erstellen.
                Nur Lesen genügt. Optional Lesen und Schreiben für Spot oder
                Kontrakte. Ausschließlich diese IP freigeben:{" "}
                <b className="up">{data.ip}</b>. Keine Transfers, Auszahlungen
                oder weiteren Rechte. Ein Handelsschlüssel kann bei Missbrauch
                echte Orders ermöglichen. Quant ruft nur Daten ab.
              </>
            )}
          </p>
          {removing && venue !== "hl" && (
            <p>Den API-Schlüssel anschließend auch bei Bybit löschen.</p>
          )}
          <form
            method="post"
            key={venue}
            className="p29-form"
            onSubmit={submit}
            autoComplete="off"
            onInput={() => note("")}
          >
            <fieldset disabled={busy}>
              {!removing && (
                <>
                  <label>
                    Kontoname
                    <input
                      required
                      name="name"
                      maxLength={32}
                      defaultValue={platforms[venue]}
                    />
                  </label>
                  {venue === "hl" ? (
                    <label>
                      Öffentliche Wallet-Adresse
                      <input
                        name="address"
                        placeholder="0x…"
                        required
                        pattern="0x[0-9a-fA-F]{40}"
                        title="Öffentliche 0x-Adresse mit 40 Hexadezimalstellen"
                        spellCheck={false}
                      />
                    </label>
                  ) : (
                    <>
                      <label>
                        API-Key
                        <input
                          required
                          type="password"
                          name="key"
                          maxLength={128}
                          autoComplete="off"
                        />
                      </label>
                      <label>
                        API-Secret
                        <input
                          required
                          type="password"
                          name="secret"
                          maxLength={128}
                          autoComplete="off"
                        />
                      </label>
                    </>
                  )}
                </>
              )}
            </fieldset>
            <div className="p27-picker">
              {!removing && (
                <button disabled={busy} value="test">
                  Verbindung testen
                </button>
              )}
              <button
                disabled={busy}
                className="p29-save"
                value={removing ? "remove" : "connect"}
              >
                {removing ? "Trennen" : "Verbinden"}
              </button>
            </div>
            <small>
              Zugangsdaten werden erst beim Verbinden verschlüsselt auf dem
              Server gespeichert.
            </small>
          </form>
        </section>
      )}
      {notice && <section role="status">{notice}</section>}
      {!overview && data.plans && Object.keys(cards).length > 0 && (
        <>
          <h2>Paper-Pläne</h2>
          <small>
            Unabhängige USDC-Perpetual-Simulationen mit öffentlichen Kursen.
            Beide Bybit-Regionen nutzen den globalen Referenzmarkt. Kein Zugriff
            auf dein Guthaben. Wallet-Signale stammen aus der laufenden
            P28-Studie.
          </small>
          {Object.keys(cards).map((id) => (
            <Plan
              key={id}
              title={platforms[id] + " · " + cards[id].name}
              busy={busy}
              plan={cards[id].plan}
              save={(values) =>
                confirm({ ...values, venue: id, action: "plan" })
              }
            />
          ))}
        </>
      )}
      <dialog
        ref={dialog}
        className="p30-dialog"
        onCancel={(e) => {
          if (busy) e.preventDefault();
        }}
        onClose={() => {
          pending.current = null;
          dialog.current?.querySelector("form")?.reset();
        }}
      >
        <form
          className="p29-form"
          method="post"
          onSubmit={(e) => {
            e.preventDefault();
            if (!busy && pending.current)
              send({
                ...pending.current,
                password: new FormData(e.currentTarget).get("password"),
              });
          }}
        >
          <h2>Änderung bestätigen</h2>
          <label>
            Quant-Passwort
            <input
              type="password"
              autoComplete="off"
              name="password"
              required
            />
          </label>
          {problem && <p role="alert">{problem}</p>}
          <div className="p27-picker">
            <button
              type="button"
              disabled={busy}
              onClick={() => dialog.current.close()}
            >
              Abbrechen
            </button>
            <button className="p29-save" disabled={busy}>
              Bestätigen
            </button>
          </div>
        </form>
      </dialog>
      {overview && <h2>Paper-Konten</h2>}
    </>
  );
}
