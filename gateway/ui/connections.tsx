import { Plan } from "./plan";
import React, { useEffect, useRef, useState } from "react";
import { ShieldCheck } from "lucide-react";

const platforms = {
  global: "Bybit Global",
  hl: "Hyperliquid",
  hlsub: "Hyperliquid Unterkonto",
};
const errors = {
  identity:
    "Bitte die öffentliche Hauptadresse aus MetaMask eingeben. Agent- und Unterkontoadressen gehören in die separaten Felder.",
  agent:
    "Hyperliquid bestätigt diesen Agenten für das Hauptkonto nicht. Öffentliche Agent-Adresse und Freigabe prüfen.",
  subaccount:
    "Unterkonto und Hauptkonto müssen zusammengehören. Bitte die Verbindung prüfen.",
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
  const visible = Object.keys(platforms).filter((id) => data?.cards?.[id]);
  const cards = Object.fromEntries(visible.map((id) => [id, data.cards[id]]));
  const [agentMode, editAgent] = useState(false);
  const [children, setChildren] = useState<any[]>([]);
  const removing = !!cards[venue] && !agentMode;
  const hyper = venue === "hl" || venue === "hlsub";
  async function wallet() {
    const provider = (window as any).ethereum;
    if (!provider?.isMetaMask) {
      note(
        "MetaMask nicht gefunden. Bitte die öffentliche Adresse manuell einfügen.",
      );
      return;
    }
    wait(true);
    try {
      const [address] = await provider.request({
        method: "eth_requestAccounts",
      });
      if (!/^0x[0-9a-fA-F]{40}$/.test(address)) throw Error();
      const field = document.querySelector<HTMLInputElement>("#hl-main");
      if (field) field.value = address;
      note("Adresse übernommen. Vor dem Verbinden mit MetaMask abgleichen.");
    } catch {
      note("Keine Adresse übernommen. Du kannst sie manuell einfügen.");
    } finally {
      wait(false);
    }
  }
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
      if (body.action === "children") {
        setChildren(result.children);
        if (!result.children.length)
          note(
            "Keine Unterkonten gefunden. Du kannst das Hauptkonto für Paper nutzen.",
          );
      } else if (body.action === "agentTest") {
        note("Agent gehört zum Hauptkonto · noch nicht gespeichert.");
      } else if (body.action === "test") {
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
        editAgent(false);
        dialog.current.close();
        note(
          body.action === "agent"
            ? "Agent-Zuordnung aktualisiert."
            : body.action === "remove"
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
  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const action = (
      (e.nativeEvent as SubmitEvent).submitter as HTMLButtonElement
    )?.value;
    if (!action || busy) return;
    const body: any = {
      ...Object.fromEntries(new FormData(e.currentTarget)),
      venue,
      action,
    };
    const key =
      e.currentTarget.querySelector<HTMLInputElement>("#agent-secret");
    if (key?.value) {
      wait(true);
      try {
        const { sealAgent } = await import("./agent");
        Object.assign(body, await sealAgent(key.value, data.agentPublic));
        if (action === "test" || action === "agentTest") delete body.box;
        else key.value = "";
      } catch {
        note("Agent-Schlüssel oder Verschlüsselung ungültig. Bitte prüfen.");
        return;
      } finally {
        wait(false);
      }
    }
    if (agentMode && !body.agent) {
      note("Agent-Schlüssel oder Adresse eingeben.");
      return;
    }
    if (action === "test" || action === "agentTest") send(body);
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
  if (overview && !visible.length)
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
      {overview &&
        !failed &&
        visible.every(
          (id) => cards[id].stamp && Date.now() - cards[id].stamp < 180000,
        ) && (
          <div className="p27-info">
            <span>
              USDC-Wallets gesamt ·{" "}
              {money(
                visible.reduce((sum, id) => sum + Number(cards[id].usdc), 0),
              )}
            </span>
            <span>Ohne weitere Coins und Perp-Bewertung</span>
          </div>
        )}
      {failed && (
        <div role="alert" className="warn">
          Aktualisierung fehlgeschlagen
        </div>
      )}
      <div className="p27-cards">
        {Object.entries(platforms).map(([id, title]) => {
          const c = cards[id];
          if (overview && !c) return null;
          if (
            id === "hlsub" &&
            !c &&
            (!cards.hl || cards.hl.role === "subAccount")
          )
            return null;
          const isHL = id === "hl" || id === "hlsub";
          const fresh = c?.stamp && !failed && Date.now() - c.stamp < 180000;
          return (
            <article
              className={fresh ? "p28-card p29-linked" : "p29-off"}
              key={id}
            >
              <div className="p28-line">
                <b>{title}</b>
                <span>{isHL ? "Spot" : "Unified"}</span>
              </div>
              <div className="p29-name">{c?.name || "Nicht verbunden"}</div>
              {c?.role === "missing" && (
                <span>
                  Adresse ohne aktives Hyperliquid-Konto · Paper möglich
                </span>
              )}
              {c?.sealedAgent && (
                <b>Schlüssel hinterlegt · Signieren gesperrt</b>
              )}
              {c?.agentStatus && (
                <span>
                  Agent ·{" "}
                  {fresh && c.agentStatus === "verified"
                    ? "Zuordnung bestätigt"
                    : "Freigabe prüfen"}
                </span>
              )}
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
              {fresh && c.detail && (
                <div className="p36-private">
                  <div>
                    {isHL ? "Perp-Kontowert" : "Unified gesamt"}{" "}
                    <b>{c.detail.perp || c.detail.equity || "–"} USD</b>
                  </div>
                  {!isHL && (
                    <div>
                      USDT <b>{c.detail.usdt}</b>
                    </div>
                  )}
                  <div>
                    {isHL ? "Auszahlbar" : "Verfügbar"}{" "}
                    <b>{c.detail.free || "–"}</b>
                  </div>
                  <div>
                    {isHL ? "Margin belegt" : "Initial Margin"}{" "}
                    <b>{c.detail.used || "–"}</b>
                  </div>
                  <div>
                    Positionen{" "}
                    <b>
                      {c.detail.partial
                        ? "Unvollständig"
                        : c.detail.positions.length}
                    </b>
                  </div>
                  {c.detail.positions.map((x, i) => (
                    <div key={i}>
                      {x.symbol} · {x.qty} @ {x.entry} <b>PnL {x.pnl}</b>
                    </div>
                  ))}
                </div>
              )}
              {fresh && !c.detail && <div>Positionsdaten nicht verfügbar</div>}
              <div className="p28-line">
                <span>
                  {fresh
                    ? new Date(c.stamp).toLocaleTimeString("de-DE")
                    : c
                      ? "Status prüfen"
                      : isHL
                        ? "Wallet-Adresse"
                        : "API · HMAC"}
                </span>
                {!overview && isHL && c && (
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => {
                      pick(id);
                      editAgent(true);
                      note("");
                    }}
                  >
                    Agent
                  </button>
                )}
                {!overview && (
                  <button
                    disabled={busy}
                    aria-expanded={venue === id}
                    onClick={() => {
                      editAgent(false);
                      setChildren([]);
                      pick(id === venue ? "" : id);
                      if (id === "hlsub" && id !== venue && !c)
                        send({ action: "children", venue: id });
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
            {platforms[venue]}{" "}
            {agentMode ? "· Agent prüfen" : removing ? "trennen" : "verbinden"}
          </h2>
          <p>
            {agentMode ? (
              <>
                Agent Private Key oder öffentliche Adresse eintragen. Quant
                prüft die Zuordnung zum Hauptkonto. Keine Signatur, keine Order.
                Die Freigabe kann auch andere Unterkonten betreffen.{" "}
                <a
                  href="https://app.hyperliquid.xyz/API"
                  target="_blank"
                  rel="noreferrer"
                >
                  API-Wallets bei Hyperliquid ↗
                </a>
              </>
            ) : removing ? (
              "Zugang und zugehörigen Paper-Plan mit Verlauf entfernen? Die unabhängigen Studien laufen weiter."
            ) : venue === "hlsub" ? (
              <>
                Wähle ein bestehendes Unterkonto. Hyperliquid schaltet
                Unterkonten ab 100.000 USD Handelsvolumen frei.{" "}
                <a
                  href="https://app.hyperliquid.xyz/subAccounts"
                  target="_blank"
                  rel="noreferrer"
                >
                  Unterkonten bei Hyperliquid ↗
                </a>
              </>
            ) : venue === "hl" ? (
              "Öffentliche Hauptadresse aus MetaMask übernehmen oder einfügen. Ein Abruf bestätigt keinen Besitz. Niemals Hauptschlüssel oder Seed eingeben."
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
          {removing && !hyper && (
            <p>Den API-Schlüssel anschließend auch bei Bybit löschen.</p>
          )}
          {hyper && !removing && (
            <p>
              Die Agent-Adresse wird im Browser abgeleitet. Quant speichert den
              Agent-Schlüssel verschlüsselt ohne Zugriff zum Signieren. Nur eine
              Adresse zu speichern ersetzt einen hinterlegten Schlüssel.
            </p>
          )}
          <form
            method="post"
            key={venue + String(agentMode)}
            className="p29-form"
            onSubmit={submit}
            autoComplete="off"
            onInput={() => note("")}
          >
            <fieldset disabled={busy}>
              {hyper && !removing && data.agentPublic && (
                <label>
                  Agent Private Key · optional
                  <input
                    id="agent-secret"
                    type="password"
                    autoComplete="off"
                    spellCheck={false}
                    pattern="(0x)?[0-9a-fA-F]{64}"
                    placeholder="Nur API-Wallet"
                  />
                </label>
              )}
              {agentMode && (
                <label>
                  Öffentliche Agent-Adresse
                  <input
                    name="agent"
                    placeholder="Alternativ öffentliche Adresse"
                    pattern="0x[0-9a-fA-F]{40}"
                    spellCheck={false}
                  />
                </label>
              )}
              {!removing && !agentMode && (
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
                  {venue === "hlsub" ? (
                    <label>
                      Unterkonto
                      <select name="address" required defaultValue="">
                        <option value="" disabled>
                          Unterkonto auswählen
                        </option>
                        {children.map((x) => (
                          <option key={x.address} value={x.address}>
                            {x.name} · {x.address.slice(0, 6)}…
                            {x.address.slice(-6)}
                          </option>
                        ))}
                      </select>
                    </label>
                  ) : venue === "hl" ? (
                    <label>
                      Öffentliche Wallet-Adresse
                      <input
                        id="hl-main"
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
              {venue === "hl" && !removing && !agentMode && (
                <button type="button" disabled={busy} onClick={wallet}>
                  MetaMask-Adresse übernehmen
                </button>
              )}
              {!removing && (
                <button
                  disabled={busy}
                  value={agentMode ? "agentTest" : "test"}
                >
                  Verbindung testen
                </button>
              )}
              <button
                disabled={busy}
                className="p29-save"
                value={agentMode ? "agent" : removing ? "remove" : "connect"}
              >
                {agentMode
                  ? "Agent zuordnen"
                  : removing
                    ? "Trennen"
                    : "Verbinden"}
              </button>
              {agentMode && cards[venue]?.agentStatus && (
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => confirm({ action: "agent", venue, agent: "" })}
                >
                  Zuordnung entfernen
                </button>
              )}
            </div>
            {agentMode ? (
              <small>
                Nur den separaten Agent-Schlüssel verwenden. Entfernen in Quant
                widerruft keine Rechte bei Hyperliquid.
              </small>
            ) : (
              <small>
                Zugangsdaten werden erst beim Verbinden verschlüsselt auf dem
                Server gespeichert.
              </small>
            )}
          </form>
        </section>
      )}
      {notice && <section role="status">{notice}</section>}
      {!overview && data.plans && visible.some((id) => cards[id].plan) && (
        <>
          <h2>Paper-Pläne</h2>
          <small>
            Unabhängige USDC-Perpetual-Simulationen mit öffentlichen Kursen.
            Bybit nutzt den globalen Referenzmarkt. Kein Zugriff auf dein
            Guthaben. Wallet-Signale stammen aus der laufenden P28-Studie.
          </small>
          {visible
            .filter((id) => cards[id].plan)
            .map((id) => (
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
      {overview ? (
        <small>
          Privater Lesezugriff. USDC und USDT sind Teilbestände. Spot- und
          Marginwerte können sich überschneiden und werden getrennt angezeigt.
        </small>
      ) : (
        <a href="#manage">180 und 500 USDC · Paper-Pläne verwalten ↗</a>
      )}
    </>
  );
}
