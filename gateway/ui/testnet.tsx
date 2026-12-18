import React, { useEffect, useRef, useState } from "react";
import { FlaskConical } from "lucide-react";

const labels = {
  connect: "Testnet verbinden",
  remove: "Testnet trennen",
  cancel: "Post-Only testen",
  ioc: "IOC testen",
  resume: "Order abgleichen",
  refresh: "Guthaben prüfen",
};
const errors = {
  permissions:
    "Nur Lesen und Schreiben mit Spot-Handel freigeben. Andere Handels- und Transferrechte entfernen.",
  ip: "Die IP-Bindung muss genau der angezeigten Server-IP entsprechen.",
  credentials:
    "Bybit Testnet nicht erreichbar oder Zugangsdaten ungültig. Testnet-Schlüssel und IP prüfen.",
  password: "Dashboard-Passwort prüfen.",
  balance: "Mindestens 10 Test-USDT im Unified-Konto erforderlich.",
  limit: "Zu viele Versuche. Bitte später erneut versuchen.",
  market: "Keine gültige Marktaufnahme. Es wurde keine Order gesendet.",
  busy: "Prüfung läuft noch. Status erneut laden.",
  stale: "Stand geändert. Bitte Status erneut laden.",
  pending: "Zuerst den Orderstatus abgleichen.",
};
const when = (t) => new Date(t).toLocaleString("de-DE");
export function Testnet() {
  const [s, set] = useState<any>(),
    [busy, wait] = useState(false),
    [msg, note] = useState(""),
    [action, ask] = useState(""),
    [expanded, expand] = useState(false);
  const key = useRef<HTMLInputElement>(null),
    secret = useRef<HTMLInputElement>(null),
    modal = useRef<HTMLDialogElement>(null);
  async function run(op = "", password = "") {
    wait(true);
    note("");
    try {
      const body: any = { action: op, revision: s?.revision };
      if (op === "connect" || op === "test") {
        body.key = key.current?.value.trim();
        body.secret = secret.current?.value.trim();
      }
      if (op && op !== "test") body.password = password;
      const response = await fetch("/api/testnet", {
        method: op ? "POST" : "GET",
        cache: "no-store",
        redirect: "error",
        headers: { "Content-Type": "application/json" },
        body: op ? JSON.stringify(body) : undefined,
        signal: AbortSignal.timeout(45000),
      });
      const data = await response.json();
      if (!response.ok) {
        note(errors[data.error] || "Status unklar. Bitte neu laden.");
        return;
      }
      if (data.tested) {
        note(
          "Zugang geprüft · " +
            data.balance +
            " Test-USDT · noch nicht gespeichert",
        );
        return;
      }
      if (!data.testnet) throw Error();
      set(data);
      if (data.connected) expand(false);
      if (op === "remove")
        note(
          "Testnet-Verbindung entfernt. Den API-Key bei Bybit separat widerrufen.",
        );
    } catch {
      note(
        "Status unklar. Vor weiteren Aktionen neu laden und offene Testorders bei Bybit prüfen.",
      );
    } finally {
      wait(false);
    }
  }
  useEffect(() => {
    run();
  }, []);
  useEffect(() => {
    if (action) modal.current?.showModal();
  }, [action]);
  const button = (op: string) => (
    <button type="button" disabled={busy} onClick={() => ask(op)}>
      {labels[op]}
    </button>
  );
  return (
    <section className="p44 p29-form">
      <div className="p27-info">
        <h2>
          <FlaskConical size={19} /> Bybit Testnet
        </h2>
        <span className="up">{s?.connected ? "Verbunden" : "Optional"}</span>
      </div>
      <p>
        BTC/USDT Spot · Ausschließlich Testguthaben. Paper und Wallet Following
        laufen unabhängig davon.
      </p>
      {s &&
        !s.connected &&
        (!expanded ? (
          <button disabled={busy} onClick={() => expand(true)}>
            Testkonto hinzufügen
          </button>
        ) : (
          <>
            <p>
              Separaten systemgenerierten Testnet-Key für Spot-Handel mit Lese-
              und Schreibrechten anlegen. Nur diese IP freigeben · <b>{s.ip}</b>
            </p>
            <a
              href="https://testnet.bybit.com/app/user/api-management"
              target="_blank"
              rel="noreferrer"
            >
              Testnet-API verwalten ↗
            </a>
            <fieldset disabled={busy}>
              <label>
                Testnet API-Key
                <input
                  type="password"
                  ref={key}
                  autoComplete="off"
                  maxLength={128}
                />
              </label>
              <label>
                Testnet API-Secret
                <input
                  type="password"
                  ref={secret}
                  autoComplete="new-password"
                  maxLength={128}
                />
              </label>
            </fieldset>
            <div className="p44-actions">
              <button disabled={busy} onClick={() => run("test")}>
                Testnet-Zugang testen
              </button>
              {button("connect")}
              <button
                disabled={busy}
                onClick={() => {
                  expand(false);
                  note("");
                }}
              >
                Abbrechen
              </button>
            </div>
          </>
        ))}
      {s?.connected && (
        <>
          <strong>{s.balance} Test-USDT</strong>
          <small>Letzte Guthabenprüfung · {when(s.checked)}</small>
          {s.pending ? (
            <>
              <p className="warn">
                Abgleich offen · {s.pending.link} · Keine weitere Order möglich.
                Offene Order bei Bybit prüfen. Der Abgleich versucht eine offene
                Testorder zu stornieren.
              </p>
              {button("resume")}
            </>
          ) : (
            <>
              <p>
                Pro Test ein limitierter BTC-Kauf bis 10 Test-USDT. Post-Only
                versucht anschließend zu stornieren. IOC führt sofort verfügbare
                Mengen aus. Gekaufte Test-BTC verbleiben im Konto.
              </p>
              <div className="p44-actions">
                {button("cancel")}
                {button("ioc")}
                {button("refresh")}
                {button("remove")}
              </div>
            </>
          )}
          {(s.history || []).map((h) => (
            <div className="p44-order" key={h.link}>
              <b>
                {h.mode} · {h.status}
              </b>
              <p>
                {when(h.time)} · {h.qty} / {h.size} BTC · Limit {h.price} USDT ·{" "}
                {h.executions} Ausführungen
              </p>
              <small>{h.link}</small>
            </div>
          ))}
        </>
      )}
      <p role="status">{busy ? "Prüfung läuft …" : msg}</p>
      {!busy && msg && <button onClick={() => run()}>Status neu laden</button>}
      <dialog
        ref={modal}
        onClose={(e) => {
          e.currentTarget.querySelector("form")?.reset();
          ask("");
        }}
      >
        <form
          method="dialog"
          onSubmit={(e) => {
            e.preventDefault();
            const password = String(
              new FormData(e.currentTarget).get("password"),
            );
            e.currentTarget.reset();
            modal.current?.close();
            run(action, password);
          }}
        >
          <h2>{labels[action]}</h2>
          <p>
            {action === "ioc" || action === "cancel"
              ? "Jetzt eine BTC/USDT-Kauforder im Bybit Testnet bis 10 Test-USDT absenden?"
              : action === "remove"
                ? "Gespeicherte Testnet-Zugangsdaten und lokalen Orderverlauf entfernen?"
                : "Aktion für Bybit Testnet bestätigen"}
          </p>
          <label>
            Dashboard-Passwort
            <input
              required
              type="password"
              name="password"
              autoComplete="current-password"
            />
          </label>
          <div className="p44-actions">
            <button type="button" onClick={() => modal.current?.close()}>
              Abbrechen
            </button>
            <button type="submit" className="p29-save" disabled={busy}>
              Bestätigen
            </button>
          </div>
        </form>
      </dialog>
    </section>
  );
}
