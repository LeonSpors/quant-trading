import React from "react";

const strategies = [
  "Wallet",
  "Wallet-Limit",
  "DD-Bremse",
  "Kombiniert",
  "Nur Long",
  "Nur Short",
  "Pool 24",
  "Trend",
  "Ausbruch",
];
const amount = (v) =>
  Number(v).toLocaleString("de-DE", { maximumFractionDigits: 4 });
export function Plan({ plan: p, title, busy, save }) {
  const fresh = p?.stamp && Date.now() - p.stamp < 30000;
  return (
    <section>
      <div className="p27-title">
        <h2>{title} · Paper</h2>
        <span>
          {!p
            ? "Nicht eingerichtet"
            : p.locked
              ? "DD-Sperre"
              : p.paused
                ? "Einstiege pausiert"
                : !fresh
                  ? "Warte auf Kurs"
                  : p.offline
                    ? "Wallet-Feed fehlt"
                    : p.reason}
        </span>
      </div>
      {p && (
        <>
          <strong>
            {amount(p.equity)}{" "}
            <small>
              USDC · {p.mode} · {p.market || p.venue}
            </small>
          </strong>
          <div className="p27-info">
            <span>
              {p.position
                ? (+p.position.qty > 0 ? "Long " : "Short ") +
                  p.position.coin +
                  " · " +
                  amount(Math.abs(+p.position.qty))
                : "Keine offene Position"}
            </span>
            <span>
              DD {amount(+p.dd * 100)} % · max. {amount(+p.maxDD * 100)} %
            </span>
            <span>
              Gebühren {amount(p.fees)} · Funding {amount(p.funding)} USDC
            </span>
            <span>
              {p.stamp ? new Date(p.stamp).toLocaleString("de-DE") : "Start"}
            </span>
          </div>
          {p.events.length > 0 && (
            <details>
              <summary>Letzte Paper-Ausführungen</summary>
              {p.events.map((e) => (
                <p key={e.stamp}>
                  {new Date(e.stamp).toLocaleString("de-DE")} · {e.kind} ·{" "}
                  {e.coin} · {e.qty} @ {e.price} USDC
                </p>
              ))}
            </details>
          )}
        </>
      )}
      <form
        method="post"
        className="p29-form"
        key={p?.revision || "new"}
        onSubmit={(e) => {
          e.preventDefault();
          const f = new FormData(e.currentTarget);
          save({
            revision: p?.revision || "",
            mode: f.get("mode") || p.mode,
            capital: Number(f.get("capital") || p?.capital),
            budget: Number(f.get("budget") || p?.budget),
            limit: Number(f.get("limit") || p?.limit),
            paused: f.has("paused"),
          });
        }}
      >
        <fieldset disabled={busy || !!p?.position}>
          <label>
            Strategie
            <select name="mode" defaultValue={p?.mode || "Wallet"}>
              {strategies.map((m) => (
                <option key={m} value={m}>
                  {m === "Wallet" ? "Wallet Following" : m}
                </option>
              ))}
            </select>
          </label>
          <label>
            Paper-Kapital · USDC
            <input
              required
              type="number"
              min={10}
              max={100000}
              name="capital"
              defaultValue={p?.capital ?? 180}
            />
          </label>
          <label>
            Max. Einsatz · %
            <input
              required
              type="number"
              min={1}
              max={100}
              name="budget"
              defaultValue={p?.budget ?? 25}
            />
          </label>
          <label>
            DD-Sperre · %
            <input
              required
              type="number"
              min={1}
              max={19}
              name="limit"
              defaultValue={p?.limit ?? 10}
            />
          </label>
        </fieldset>
        <p>
          {p?.position
            ? "Bei offener Position sind nur Einstiegspausen möglich."
            : "Ein Wechsel von Strategie oder Kapital ersetzt den bisherigen Paper-Lauf inklusive Verlauf."}{" "}
          Die DD-Sperre blockiert neue Einstiege und löst den Ausstieg am
          nächsten ausführbaren Kurs aus. Verluste können darüber hinausgehen.
        </p>
        <div className="p27-picker">
          <label className="p27-check">
            <input type="checkbox" name="paused" defaultChecked={p?.paused} />{" "}
            Einstiege pausieren
          </label>
          <button disabled={busy} className="p29-save">
            Paper-Plan speichern
          </button>
        </div>
      </form>
    </section>
  );
}
