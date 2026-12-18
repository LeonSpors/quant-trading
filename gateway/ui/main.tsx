import { compareStudies, type Comparison } from "./comparison";
import locks from "./protocols.json" with { type: "json" };
import React, { useEffect, useRef, useState, useMemo } from "react";
import { createRoot } from "react-dom/client";
import {
  createChart,
  AreaSeries,
  LineSeries,
  ColorType,
  LineStyle,
  TickMarkType,
} from "lightweight-charts";
import {
  getCoreRowModel,
  getSortedRowModel,
  useReactTable,
} from "@tanstack/react-table";
import {
  LayoutDashboard,
  PanelLeft,
  Plus,
  Wallet,
  Layers,
  Activity,
  FlaskConical,
  ArrowLeftRight,
  ShieldCheck,
  Server,
  ChartColumnIncreasing,
  LogOut,
  ChevronDown,
  Info,
  X,
  ArrowDownLeft,
  ArrowUpRight,
  ArrowDownUp,
  ChartNoAxesCombined,
  Download,
  Radio,
  Target,
  TrendingDown,
  MoreHorizontal,
  Search,
} from "lucide-react";
import { Button } from "./button";
import "@fontsource-variable/geist/index.css";
import "@fontsource-variable/geist-mono/index.css";
import "./style.css";
import { groups, type Revision } from "./platform";
import { Overview, Profiles } from "./workspace";
import { ReportStatus, useResults } from "./results";
import "./platform.css";

import { Paper, paperViews } from "./paper";
import "./paper.css";

const pages = [
  "Übersicht",
  "Varianten und Hebel",
  "Handelsregeln",
  "Märkte",
  "Kandidaten",
  "Ausführung",
  "30-Tage-Simulation",
  "Dienste",
  "Sitzung und Kosten",
  "Profitability",
  "Intelligence",
  "Discovery",
  "Smart Money",
  "Backtesting",
  "Copy Replay",
  "Risk Lab",
  "Trailing",
  "Einstiege",
  "Marktphasen",
  "Paper-Konten",
  "Archiventwürfe",
  "Vergleich",
  "Positionen", "Orders", "Handelsjournal", "Konfiguration", "Revisionen",
  "Aufteilung", "Risiko", "Archiv", "Studien", "Handelskonten",
  "Wallet Following", "Spot-Kurse",
];
const paths = [
  "overview",
  "portfolios",
  "strategies",
  "markets",
  "research",
  "execution",
  "risk",
  "system",
  "settings",
  "profitability",
  "intelligence",
  "discovery",
  "smart-money",
  "backtesting",
  "copy-replay",
  "risk-lab",
  "trailing",
  "selection",
  "regime",
  "lab",
  "profiles",
  "comparison",
  "positions", "orders", "journal", "manage", "versions",
  "allocation", "limits", "archive", "studies", "accounts",
  "following", "quotes",
];
const aliases = {
  "/mission.html": "portfolios",
  "/market.html": "markets",
  "/alpha.html": "research/Alpha",
  "/research.html": "research",
  "/single": "strategies/Einzelkonto",
};
const route = () => {
  const path = decodeURIComponent(
    location.hash.slice(1) || aliases[location.pathname] || "overview",
  ).split("/");
  if (location.pathname === "/p21" || path[0] === "p21") {
    history.replaceState(null, "", "/#selection");
    return ["selection"];
  }
  return path;
};
const cash = (x, n = 2) => (Number.isFinite(x) ? num(x, n) + " $" : "—");
const num = (x, n = 2) =>
  Number.isFinite(x)
    ? (Math.abs(x) < 0.5 * 10 ** -n ? 0 : x).toLocaleString("de-DE", {
        minimumFractionDigits: n,
        maximumFractionDigits: n,
      })
    : "—";
const pct = (x, n = 2) => (Number.isFinite(x) ? num(x * 100, n) + " %" : "—");
const signed = (x) =>
  Number.isFinite(x) ? (
    Math.abs(x) < 0.00005 ? (
      pct(0)
    ) : (
      <span className={x > 0 ? "up" : x < 0 ? "down" : ""}>
        {x > 0 ? "+" : ""}
        {pct(x)}
      </span>
    )
  ) : (
    "—"
  );
const date = (t) =>
  t
    ? new Date(t).toLocaleString("de-DE", {
        dateStyle: "short",
        timeStyle: "short",
      })
    : "—";
const clock = (t) => new Date(t).toLocaleTimeString("de-DE");
const average = (a: number[]) => a.reduce((s, x) => s + x, 0) / a.length;
const coin = (s) => s?.replace(/USDT$/, "") || "—";
const keys = [
  "/state",
  "/market",
  "/mission",
  "/alpha",
  "/research",
  "/single/state",
  "/profit",
  "/intelligence",
  "/discovery",
  "/smart",
];
function useFeed(enabled: boolean) {
  const [data, set] = useState<any>({}),
    [live, status] = useState(false);
  useEffect(() => {
    if (!enabled) return;
    let stopped = false,
      ws: WebSocket,
      timer,
      watch,
      connected = false;
    function accept(k, v) {
      if (!stopped) set((prev) => ({ ...prev, [k]: v }));
    }
    async function fallback() {
      await Promise.all(
        keys.map(async (k) => {
          try {
            const r = await fetch(k);
            if (r.redirected) {
              location.replace("/login");
              return;
            }
            if (!connected && r.ok) accept(k, await r.json());
          } catch {}
        }),
      );
    }
    function open() {
      if (stopped) return;
      ws = new WebSocket(
        "wss://" +
          location.host +
          "/stream" +
          ("DecompressionStream" in window ? "?gzip=1" : ""),
      );
      ws.onmessage = async (e) => {
        const raw =
          typeof e.data === "string"
            ? e.data
            : await new Response(
                e.data.stream().pipeThrough(new DecompressionStream("gzip")),
              ).text();
        if (stopped || e.target !== ws) return;
        const [key, v] = JSON.parse(raw);
        connected = true;
        accept(key, v);
        status(true);
        clearTimeout(watch);
        watch = setTimeout(() => ws.close(), 25000);
      };
      ws.onclose = (e) => {
        clearTimeout(watch);
        if (stopped) return;
        connected = false;
        status(false);
        if (e.code === 1008) {
          location.replace("/login");
          return;
        }
        fallback();
        timer = setTimeout(open, 8000);
      };
    }
    open();
    return () => {
      stopped = true;
      clearTimeout(timer);
      clearTimeout(watch);
      ws.close();
      status(false);
    };
  }, [enabled]);
  return { data, live };
}
function Spark({ values }) {
  const low = Math.min(...values),
    high = Math.max(...values);
  return (
    <svg width="86" height="28" viewBox="0 0 86 28" aria-label="Verlauf">
      <polyline
        fill="none"
        stroke={values.at(-1) >= values[0] ? "#34d399" : "#fb7185"}
        strokeWidth="1.5"
        points={values
          .map((v, i) =>
            [
              (i * 85) / Math.max(values.length - 1, 1),
              25 - (21 * (v - low)) / (high - low || 1),
            ].join(","),
          )
          .join(" ")}
      />
    </svg>
  );
}
function Chart({
  lines,
  identity,
  fan = false,
}: {
  lines: any[];
  identity: string;
  fan?: boolean;
}) {
  const box = useRef<HTMLDivElement>(null),
    api = useRef<any>(null);
  useEffect(() => {
    const time = (t) =>
      fan
        ? "Tag " + (t / 86400 - 1)
        : new Date(t * 1000).toLocaleString("de-DE", {
            day: "2-digit",
            month: "2-digit",
            hour: "2-digit",
            minute: "2-digit",
          });
    const chart = createChart(box.current!, {
      autoSize: true,
      layout: {
        background: { type: ColorType.Solid, color: "transparent" },
        textColor: "#9999a8",
        fontFamily: "Geist Mono Variable",
        fontSize: 11,
      },
      grid: {
        vertLines: { visible: false },
        horzLines: { color: "#242429", style: LineStyle.Dashed },
      },
      rightPriceScale: {
        borderVisible: false,
        scaleMargins: { top: 0.14, bottom: 0.1 },
      },
      timeScale: {
        borderVisible: false,
        timeVisible: true,
        secondsVisible: false,
        tickMarkFormatter: (t: any, k) =>
          fan
            ? time(t)
            : k <= TickMarkType.DayOfMonth
              ? time(t).slice(0, 6)
              : clock(t * 1000).slice(0, 5),
      },
      localization: { locale: "de-DE", timeFormatter: time },
      handleScroll: { vertTouchDrag: false, mouseWheel: false },
      handleScale: { mouseWheel: false },
    });
    const series = lines.map((l, i) => {
      const opts = {
        priceFormat: { type: "price" as const, precision: 3, minMove: 0.001 },
        priceLineVisible: false,
        lastValueVisible: !i,
      };
      return i
        ? chart.addSeries(LineSeries, {
            ...opts,
            color: l.color,
            lineWidth: 2,
            lineStyle: LineStyle.Dashed,
          })
        : chart.addSeries(AreaSeries, {
            ...opts,
            lineColor: "#ccf657",
            topColor: "#ccf65738",
            bottomColor: "#ccf65700",
            lineWidth: 2,
          });
    });
    api.current = { chart, series, init: false };
    return () => chart.remove();
  }, [identity]);
  useEffect(() => {
    const a = api.current;
    lines.forEach((l, i) => a.series[i]?.setData(l.points));
    if (!a.init && lines[0]?.points.length) {
      a.chart.timeScale().fitContent();
      a.init = true;
    }
  }, [lines, identity]);
  return <div ref={box} className="plot" />;
}
const points = (rows, fn) =>
  Array.from(
    new Map(
      rows.map((r) => [Math.floor(r[0] / 1000), fn(r)] as [number, number]),
    ).entries(),
  ).map(([time, value]) => ({ time, value }));
function Performance({ lab, fixed = -1, single = false }) {
  const [idx, choose] = useState(fixed),
    [compare, second] = useState(-2),
    [range, period] = useState(0);
  const rows = useMemo(() => {
    let r = single ? lab.series.map((x) => [x.t, x.net]) : lab.series;
    const last = single
      ? [lab.updated, lab.net]
      : [lab.updated, ...lab.accounts.map((x) => x.net)];
    return [...r, last].filter(
      (x) => !range || x[0] >= last[0] - range * 86400000,
    );
  }, [lab, range]);
  const accounts = single ? [] : lab.accounts;
  const option = accounts.map((x, i) => (
    <option key={i} value={i}>
      {x.id} · {x.name}
    </option>
  ));
  const lines = [idx, compare]
    .filter((i) => i >= -1)
    .map((i) => ({
      points: points(rows, (r) => (i < 0 ? average(r.slice(1)) : r[i + 1])),
      color: "#2dd4bf",
    }));
  return (
    <section>
      <div className="head">
        <h2>Performance · USD</h2>
        <div className="tabs">
          {[1, 7, 30, 0].map((v) => (
            <button
              key={v}
              aria-pressed={range===v} className={range === v ? "on" : ""}
              onClick={() => period(v)}
            >
              {v ? v + "T" : "Alle"}
            </button>
          ))}
        </div>
      </div>
      {!single && (
        <div className="selectors">
          <select
            aria-label="Konto"
            value={idx}
            onChange={(e) => choose(+e.target.value)}
          >
            <option value="-1">Ø 10 Konten</option>
            {option}
          </select>
          <select
            aria-label="Vergleich"
            value={compare}
            onChange={(e) => second(+e.target.value)}
          >
            <option value="-2">+ Vergleich</option>
            <option value="-1">Ø 10 Konten</option>
            {option}
          </select>
        </div>
      )}
      <Chart lines={lines} identity={[idx, compare, range].join("/")} />
    </section>
  );
}
function Facts({ obj }) {
  return (
    <div className="facts">
      {Object.entries(obj ?? {}).map(([k, x]: any) =>
        x == null || k === "series" ? null : typeof x === "object" ? (
          <details key={k}>
            <summary>
              {k} · {Object.keys(x).length}
            </summary>
            <Facts obj={x} />
          </details>
        ) : (
          <div key={k}>
            <span>{k}</span>
            <b>
              {typeof x === "boolean"
                ? x
                  ? "Ja"
                  : "Nein"
                : typeof x === "number"
                  ? x > 1e12
                    ? date(x)
                    : Number(x.toFixed(7)).toLocaleString("de-DE", {
                        maximumFractionDigits: 7,
                      })
                  : String(x)}
            </b>
          </div>
        ),
      )}
    </div>
  );
}
function Modal({ title, children, close }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    ref.current?.showModal();
  }, []);
  return (
    <dialog
      ref={ref}
      onCancel={close}
      onClick={(e) => {
        if (e.target === ref.current) close();
      }}
    >
      <div className="inside">
        <div className="head">
          <h2>{title}</h2>
          <Button size="icon" aria-label="Schließen" onClick={close}>
            <X size={19} />
          </Button>
        </div>
        {children}
      </div>
    </dialog>
  );
}
function Grid({
  title,
  labels,
  rows,
  limit = 10,
  tools = null,
  info = null,
}: any) {
  const [sort, setSort] = useState([]),
    [count, more] = useState(limit),
    [item, select] = useState<any>(null);
  const columns = useMemo(
    () =>
      labels.split("|").map((header, i) => ({
        header,
        id: String(i),
        accessorFn: (r) => r.order?.[i] ?? r.cells[i],
        enableSorting:
          typeof (rows[0]?.order?.[i] ?? rows[0]?.cells[i]) !== "object",
      })),
    [labels, rows.length],
  );
  const table = useReactTable<any>({
    data: rows,
    columns,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    state: { sorting: sort },
    onSortingChange: setSort,
  });
  const shown = table.getRowModel().rows.slice(0, count);
  return (
    <section>
      <div className="head">
        <h2>
          {title}
          {info && (
            <button
              aria-label="Details"
              onClick={() => select({ title, extra: info })}
            >
              <Info size={15} />
            </button>
          )}
        </h2>
        {tools}
      </div>
      {shown.length ? (
        <>
          <div className="desk">
            <table>
              <thead>
                <tr>
                  {table.getFlatHeaders().map((h) => (
                    <th key={h.id}>
                      <button onClick={h.column.getToggleSortingHandler()}>
                        {String(h.column.columnDef.header)}
                        {h.column.getIsSorted() ? (
                          h.column.getIsSorted() === "asc" ? (
                            " ↑"
                          ) : (
                            " ↓"
                          )
                        ) : h.column.getCanSort() ? (
                          <ArrowDownUp size={11} />
                        ) : null}
                      </button>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {shown.map(({ original: r, id }) => (
                  <tr
                    key={id}
                    onClick={() => select(r)}
                    tabIndex={0}
                    onKeyDown={(e) => {
                      if (e.key === "Enter") select(r);
                    }}
                  >
                    {r.cells.map((c, i) => (
                      <td key={i}>{c}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mobile">
            <select
              aria-label="Sortierung"
              value={sort[0]?.id ?? ""}
              onChange={(e) =>
                setSort(
                  e.target.value ? [{ id: e.target.value, desc: true }] : [],
                )
              }
            >
              <option value="">Sortierung</option>
              {table
                .getAllColumns()
                .filter((c) => c.getCanSort())
                .map((c) => (
                  <option key={c.id} value={c.id}>
                    {String(c.columnDef.header)}
                  </option>
                ))}
            </select>
            {sort.length > 0 && (
              <button
                aria-label="Reihenfolge"
                onClick={() => setSort([{ ...sort[0], desc: !sort[0].desc }])}
              >
                <ArrowDownUp size={16} />
              </button>
            )}
            {shown.map(({ original: r, id }) => (
              <button className="row" key={id} onClick={() => select(r)}>
                <div>
                  <b>{r.cells[0]}</b>
                  <strong>{r.cells[1]}</strong>
                </div>
                <div>
                  {r.cells.slice(2).map((c, i) => (
                    <span key={i}>
                      {React.isValidElement(c) && c.type === Spark
                        ? ""
                        : labels.split("|")[i + 2] + " "}
                      {c}
                    </span>
                  ))}
                </div>
              </button>
            ))}
          </div>
        </>
      ) : (
        <div className="empty">Keine Daten</div>
      )}
      {count < rows.length && (
        <Button className="more" onClick={() => more(count + 20)}>
          Mehr anzeigen <ChevronDown size={16} />
        </Button>
      )}
      {item && (
        <Modal title={item.title || title} close={() => select(null)}>
          {item.extra}
          <Facts obj={item.raw} />
        </Modal>
      )}
    </section>
  );
}
function Metrics({ items }) {
  return (
    <div className="metrics" role="group" aria-label="Kennzahlen">
      {items.map(([name, value, Icon], i) => (
        <article key={i} className="metric-card">
          <div>
            {Icon && <Icon size={16} />}
            {name}
          </div>
          <b>{value}</b>
        </article>
      ))}
    </div>
  );
}
function Tabs({ items, value, set }) {
  return (
    <div className="tabs">
      {items.map((x) => (
        <button
          aria-pressed={x===value} className={x === value ? "on" : ""}
          key={x}
          onClick={() => set(x)}
        >
          {x}
        </button>
      ))}
    </div>
  );
}
const rowsOf = (list, fn) =>
  list?.map((raw, i) => ({ raw, cells: fn(raw, i) })) ?? [];
const entries = (o) =>
  Object.entries(o || {}).map(([name, v]: any) => ({ name, ...v }));

function Dashboard({ page, tab, data }) {
  const lab = data["/state"],
    market = data["/market"],
    m = market?.state,
    a = data["/alpha"],
    d = data["/mission"],
    r = data["/research"],
    single = data["/single/state"];
  const [horizon, chooseHorizon] = useState(300);
  const [query, filter] = useState(""),
    [month, windowIndex] = useState(0),
    [choice, setChoice] = useState(0);
  const tabs = (items) => (
    <Tabs
      items={items}
      value={tab || items[0]}
      set={(v) => (location.hash = paths[page] + "/" + v)}
    />
  );
  const waiting = <section role="status" className="empty">Daten ausstehend</section>;
  const fills = [...(lab?.events || []), ...(m?.events || [])]
    .filter((x) => x.fee != null)
    .sort((a, b) => b.t - a.t);
  const fillRows = fills.map((raw) => {
    const q = raw.qty ?? raw.q,
      p = raw.price ?? raw.px;
    return {
      raw,
      title: raw.symbol,
      order: [raw.symbol, p, q, raw.t],
      cells: [
        <span className="pair">
          <i className={q > 0 ? "buy" : "sell"}>
            {q > 0 ? <ArrowDownLeft size={16} /> : <ArrowUpRight size={16} />}
          </i>
          {coin(raw.symbol)}
        </span>,
        cash(p, p < 1 ? 6 : 3),
        q,
        clock(raw.t),
      ],
    };
  });
  const strategyRows = lab?.accounts
    .map((x, i) => ({
      raw: x,
      title: x.name,
      order: [x.name, x.net, x.max_dd, x.entries, null],
      cells: [
        <span className="name">
          {x.name}
          <small>
            {x.id} · {x.style}
          </small>
        </span>,
        signed(x.net / 100 - 1),
        pct(x.max_dd),
        x.entries,
        <Spark values={lab.series.slice(-90).map((r) => r[i + 1])} />,
      ],
      extra: <Performance lab={lab} fixed={i} />,
    }))
    .sort((a, b) => b.raw.net - a.raw.net);
  const ranking = (
    <Grid
      title="Strategien"
      labels="Konto|Netto|Max. DD|Einstiege|Verlauf"
      rows={strategyRows}
      limit={page ? 10 : 5}
    />
  );
  if (page === 18) return <RegimeLab />;
  if (page === 17) return <SelectionLab />;
  if (page === 16) return <Trailing />;
  if (page === 15) return <RiskLab />;
  if (page === 14) return <CopyReplay />;
  if (page === 13) return <Backtesting live={data["/smart"]} />;
  if (page === 12)
    return (
      <SmartMoney
        data={data["/smart"]}
        budget={data["/intelligence"]?.budget}
      />
    );
  if (page === 11)
    return (
      <Discovery
        data={data["/discovery"]}
        budget={data["/intelligence"]?.budget}
      />
    );
  if (page === 10) return <Intelligence info={data["/intelligence"]} />;
  if (page === 9) return <Profitability data={data["/profit"]} />;
  if (page === 0) {
    if (!lab) return waiting;
    const complete =
      a?.accounts?.filter(
        (x) => x.name.startsWith("6/") && Number.isFinite(x.return),
      ) || [];
    const achieved =
      complete.length === lab.accounts.length && d?.goal
        ? average(complete.map((x) => x.return)) / d.goal
        : null;
    const net = average(lab.accounts.map((x) => x.net)),
      dd = average(lab.accounts.map((x) => x.dd));
    return (
      <>
        <Metrics
          items={[
            ["Ø Kontostand", cash(net), Wallet],
            ["Ø Netto seit Start", signed(net / 100 - 1), ChartNoAxesCombined],
            ["Ø Drawdown", pct(dd), TrendingDown],
            [
              achieved === null ? "Ziel · 30 Tage" : "Zielerreichung · 30 Tage",
              pct(achieved ?? d?.goal),
              Target,
            ],
          ]}
        />
        <Performance lab={lab} />
        <div className="split">
          {ranking}
          <Grid
            title="Letzte Fills"
            labels="Markt|Preis|Menge|Zeit"
            rows={fillRows}
            limit={5}
          />
        </div>
      </>
    );
  }
  if (page === 1) {
    if (!d) return waiting;
    const list = tab === "Hebel" ? d.books.slice(7) : d.books.slice(0, 7);
    return (
      <>
        {tabs(["Portfolios", "Hebel"])}
        <Grid
          title={tab || "Portfolios"}
          info={
            <Facts
              obj={{
                Start: date(d.start),
                Kapital: "100 USD",
                Rebalancing: "Signalwechsel · Regimewechsel · stündlich",
                Aufwärmzeit: "48 volle Stunden",
                Stunden: d.hoursReady,
                Slippage: "1 bp",
                Taker: "5,5 bp",
                Betrieb: cash(d.monthly, 3),
              }}
            />
          }
          labels="Variante|Stand|Netto 30T|Max. DD|Fills|Status"
          rows={list.map((x, i) => ({
            raw: x,
            title: x.name,
            order: [x.name, x.net, x.month, x.dd, x.fills],
            cells: [
              x.name,
              cash(x.net, 3),
              signed(x.month),
              pct(x.dd),
              x.fills,
              x.liquidated
                ? "Liquidiert"
                : tab !== "Hebel" &&
                    [1, 2, 3, 6].includes(i) &&
                    d.hoursReady < 48
                  ? "Lernt"
                  : "Aktiv",
            ],
            extra: (
              <Facts
                obj={{
                  Brutto: cash(x.gross, 4),
                  Gebühren: cash(x.fees, 4),
                  Funding: cash(x.funding, 4),
                  Ausführung: cash(x.slip, 4),
                  Betrieb: cash(x.cost, 4),
                  Margin: cash(x.margin),
                  Ausgelassen: x.skips,
                }}
              />
            ),
          }))}
        />
        <Grid
          title="Kosten · USD"
          labels="Variante|Gebühren|Funding|Ausführung|Betrieb"
          rows={rowsOf(list, (x) => [
            x.name,
            ...[x.fees, x.funding, x.slip, x.cost].map((v) => num(v, 4)),
          ])}
        />
      </>
    );
  }
  if (page === 2)
    return (
      <>
        {tabs(["Konten", "Orderbuch", "Einzelkonto"])}
        {tab === "Einzelkonto" ? (
          single ? (
            <>
              <Metrics
                items={[
                  ["Stand", cash(single.net)],
                  ["Kurs", cash(single.price)],
                  ["Hebel", single.leverage + "×"],
                  ["Drawdown", pct(single.drawdown)],
                ]}
              />
              <Performance lab={single} single />
              <section>
                <h2>{single.strategy}</h2>
                <Facts obj={single} />
              </section>
            </>
          ) : (
            waiting
          )
        ) : tab === "Orderbuch" ? (
          m ? (
            <>
              <Grid
                title="Orderbuchstrategien"
                labels="Name|Netto|Max. DD|Trades|Treffer|Status"
                rows={m.accounts.map((x) => ({
                  raw: x,
                  title: x.name,
                  order: [x.name, x.net, x.max_dd, x.closed, x.wins / x.closed],
                  cells: [
                    x.name,
                    signed(x.net / 100 - 1),
                    pct(x.max_dd),
                    x.closed,
                    pct(x.wins / x.closed),
                    x.status,
                  ],
                  extra: (
                    <Facts
                      obj={{
                        Signal: m.picks[x.id],
                        Verlauf: m.history
                          .filter((y) => y.account === x.id)
                          .reverse(),
                      }}
                    />
                  ),
                }))}
              />
              <Grid
                title="Abgeschlossene Trades"
                labels="Markt|Ergebnis|Konto|Zeit"
                rows={rowsOf([...m.history].reverse(), (x) => [
                  x.symbol,
                  cash(x.pnl, 5),
                  m.accounts[x.account]?.name,
                  date(x.t),
                ])}
              />
            </>
          ) : (
            waiting
          )
        ) : lab ? (
          <>
            {ranking}
            <Grid
              title="Positionen"
              labels="Konto|Markt|Menge|Einstieg|Stopp"
              rows={rowsOf(
                lab.accounts.filter((x) => x.qty),
                (x) => [
                  x.id,
                  x.symbol,
                  x.qty,
                  cash(x.entry, 5),
                  cash(x.stop, 5),
                ],
              )}
            />
          </>
        ) : (
          waiting
        )}
      </>
    );
  if (page === 3)
    return market ? (
      <>
        <Grid
          title="Perpetuals"
          tools={
            <label className="search">
              <Search size={16} />
              <input
                aria-label="Markt suchen"
                placeholder="Suchen"
                value={query}
                onChange={(e) => filter(e.target.value)}
              />
            </label>
          }
          labels="Markt|Preis|Änderung|Spread|Funding|Tiefe|Orderflow"
          limit={40}
          rows={market.radar
            .filter((x) => x.symbol.includes(query.trim().toUpperCase()))
            .map((x) => ({
              raw: x,
              title: x.symbol,
              order: [
                x.symbol,
                x.mid,
                x.change,
                x.spread,
                x.rate,
                x.depth,
                x.flow,
              ],
              cells: [
                x.symbol,
                cash(x.mid, x.mid < 1 ? 6 : 3),
                signed(x.change),
                pct(x.spread, 4),
                pct(x.rate, 4),
                cash(x.depth, 0),
                num(x.flow, 3),
              ],
            }))}
        />
        <Grid
          title="Kontext"
          labels="Quelle|Wert|Messungen|Fehler|Abruf"
          rows={rowsOf(entries(d?.context), (x) => [
            x.name,
            x.value,
            x.samples,
            x.errors,
            date(x.t),
          ])}
        />
      </>
    ) : (
      waiting
    );
  if (page === 4) {
    const alpha = tab === "Alpha";
    return (
      <>
        {tabs(["Kandidaten", "Tagesbilanz", "Alpha", "Krisen"])}
        {alpha ? (
          a ? (
            <>
              <Metrics
                items={[
                  ["Signale", a.events],
                  ["Offen", a.pending],
                  ["Status", a.phase],
                  ["Freigabe", date(a.unlock)],
                ]}
              />
              {Object.entries(a.results || {}).map(([stage, v]: any) => (
                <Grid
                  key={stage}
                  title={"Alpha · " + stage}
                  labels="Signal · s|Ø Netto|Ø Brutto|Stress|Treffer|Anzahl"
                  info={
                    <Facts
                      obj={{
                        Gruppen: v.groups,
                        Ausstiege: v.exits,
                        Modelle: v.models,
                        Training: a.training,
                      }}
                    />
                  }
                  tools={
                    <select
                      aria-label="Horizont"
                      value={horizon}
                      onChange={(e) => chooseHorizon(+e.target.value)}
                    >
                      {[5, 30, 60, 300, 900].map((n) => (
                        <option key={n} value={n}>
                          {n} s
                        </option>
                      ))}
                    </select>
                  }
                  rows={entries(v.signals)
                    .filter((x) => x.name.endsWith("|" + horizon))
                    .map((x) => ({
                      raw: x,
                      order: [
                        x.name,
                        x.net / x.n,
                        x.gross / x.n,
                        x.stress / x.n,
                        x.wins / x.n,
                        x.n,
                      ],
                      cells: [
                        x.name.replace("|", " · "),
                        signed(x.net / x.n),
                        pct(x.gross / x.n),
                        pct(x.stress / x.n),
                        pct(x.wins / x.n),
                        x.n,
                      ],
                    }))}
                />
              ))}
              {Object.entries(a.results || {}).map(([stage, v]: any) => (
                <React.Fragment key={stage}>
                  <Grid
                    title={"Bedingungen · " + stage}
                    labels="Gruppe|Netto|Treffer|Stress|Anzahl"
                    rows={rowsOf(entries(v.groups), (x) => [
                      x.name,
                      signed(x.net / x.n),
                      pct(x.wins / x.n),
                      pct(x.stress / x.n),
                      x.n,
                    ])}
                  />
                  <Grid
                    title={"Ausstiege · " + stage}
                    labels="Regel|Netto|Zeitausstieg|Anzahl"
                    rows={rowsOf(entries(v.exits), (x) => [
                      x.name,
                      signed(x.net / x.n),
                      pct(x.control / x.n),
                      x.n,
                    ])}
                  />
                  {Object.keys(v.models || {}).length > 0 && (
                    <Grid
                      title={"Filter · " + stage}
                      labels="Filter|Netto|Ohne Filter|Brier|Prognosen"
                      rows={rowsOf(entries(v.models), (x) => [
                        x.name,
                        signed(x.net / x.n),
                        pct(x.control / x.n),
                        num(x.brier / x.n, 4),
                        x.n,
                      ])}
                    />
                  )}
                </React.Fragment>
              ))}
              <Grid
                title="Kontovergleich"
                labels="Konto|Stand|30 Tage|Abstand zum Ziel"
                rows={rowsOf(a.accounts, (x) => [
                  x.name,
                  cash(x.net, 3),
                  signed(x.return),
                  x.return == null ? "—" : pct(a.target - x.return),
                ])}
              />
              <Grid
                title="Signale"
                labels="Name|Markt|Seite|Zeit"
                rows={rowsOf([...a.recent].reverse(), (x) => [
                  x.name,
                  x.symbol,
                  x.side > 0 ? "Long" : "Short",
                  date(x.t),
                ])}
              />
              <Grid
                title="Exit-Analyse"
                labels="Konto|Ist|MFE|MAE|Anzahl"
                rows={rowsOf(a.audit, (x) => [
                  x.name,
                  signed(x.actual),
                  pct(x.mfe),
                  pct(x.mae),
                  x.n,
                ])}
              />
            </>
          ) : (
            waiting
          )
        ) : tab === "Krisen" ? (
          <Grid
            title="BTC/USD"
            tools={
              <select
                aria-label="Krisenregel"
                value={month}
                onChange={(e) => windowIndex(+e.target.value)}
              >
                {["Halten", "Trend 18T", "Trend 20T", "Trend 22T"].map(
                  (v, i) => (
                    <option value={i} key={v}>
                      {v}
                    </option>
                  ),
                )}
              </select>
            }
            info="Coinbase Spot · Tageskerzen · 15 bp pro Seite · Holdout 30 % · BTC-Auswahlverzerrung"
            labels="Monat|Netto|Brutto|Max. DD|Holdout netto|Holdout brutto"
            rows={Object.entries(d?.crises || {}).map(([k, v]) => {
              const x = v[month];
              return {
                raw: x,
                order: [k, x.net, x.gross, x.dd, x.holdNet, x.holdGross],
                cells: [
                  k,
                  signed(x.net),
                  pct(x.gross),
                  pct(x.dd),
                  pct(x.holdNet),
                  pct(x.holdGross),
                ],
              };
            })}
          />
        ) : tab === "Tagesbilanz" ? (
          r ? (
            <>
              {[r.today, ...r.days].filter(Boolean).map((day, i) => (
                <Grid
                  key={i}
                  title={
                    new Date(day.day * 86400000).toLocaleDateString("de-DE", {
                      timeZone: "UTC",
                    }) + (day.complete ? "" : " · Teilzeitraum")
                  }
                  labels="Konto|Tagesrendite|Stand|Fills|Gebühren"
                  info={<Facts obj={day} />}
                  rows={rowsOf(day.ranking, (x) => [
                    x.id,
                    signed(x.daily),
                    cash(x.net),
                    x.fills,
                    cash(x.fees, 4),
                  ])}
                />
              ))}
            </>
          ) : (
            waiting
          )
        ) : r ? (
          <>
            <Metrics
              items={[
                ["Durchläufe", r.runs],
                ["Versuche", r.trials],
                ["Regime", r.regime],
                ["Aktiv", r.connected ? "Ja" : "Nein"],
              ]}
            />
            <Grid
              title="Kandidaten"
              labels="Regel|Test netto|Training|Gesamt|Stress|Score"
              rows={(r.study?.candidates || []).map((x) => ({
                raw: x,
                title: x.rule.kind,
                order: [
                  x.id,
                  x.test?.net,
                  x.train?.net,
                  x.full?.net,
                  x.stress?.net,
                  x.score,
                ],
                cells: [
                  x.rule.kind + " #" + x.id,
                  signed(x.test?.net),
                  pct(x.train?.net),
                  pct(x.full?.net),
                  pct(x.stress?.net),
                  num(x.score, 4),
                ],
              }))}
            />
            <section>
              <Facts
                obj={{
                  Vergleich: r.study?.incumbents,
                  Pläne: r.study?.plans,
                  Regeln: r.slots,
                  Archiv: r.archive,
                  Wechsel: r.changes,
                }}
              />
            </section>
          </>
        ) : (
          waiting
        )}
      </>
    );
  }
  if (page === 5)
    return (
      <>
        <Grid
          title="Szenarien"
          labels="Szenario|Füllanteil|Geprüft|Teilfills|Lücken|Abweichung|Gebühren"
          info="Öffentliche Markttiefe und Ausführungen · gemessene Feed-Latenz · Stress mit reduzierter Liquidität"
          rows={rowsOf(d?.execution, (x) => [
            x.name,
            pct(x.filled / x.n),
            x.n,
            x.partial,
            x.missing,
            cash(x.slip, 5),
            cash(x.fees, 5),
          ])}
        />
        <Grid title="Fills" labels="Markt|Preis|Menge|Zeit" rows={fillRows} />
        <Grid
          title="Orderjournal"
          labels="Markt|Aktion|Konto|Zeit"
          tools={
            <a href="/journal" download aria-label="Journal herunterladen">
              <Download size={18} />
            </a>
          }
          rows={rowsOf(
            [...(lab?.events || []), ...(m?.events || [])].sort(
              (a, b) => b.t - a.t,
            ),
            (x) => [
              x.symbol || x.order?.symbol || "—",
              x.reason || x.label,
              x.id || m?.accounts[x.account]?.name,
              date(x.t),
            ],
          )}
        />
      </>
    );
  if (page === 6) {
    if (!d) return waiting;
    const stats = d.stats.map((x, i) => ({ ...x, name: d.books[i].name })),
      fan = stats[choice]?.fan;
    return (
      <>
        <section>
          <div className="head">
            <h2>30-Tage-Simulation</h2>
            <select
              aria-label="Variante"
              value={choice}
              onChange={(e) => setChoice(+e.target.value)}
            >
              {d.books.map((x, i) => (
                <option value={i} key={i}>
                  {x.name}
                </option>
              ))}
            </select>
          </div>
          {fan ? (
            <Chart
              identity={"risk" + choice}
              fan
              lines={[1, 0, 2].map((j) => ({
                points: fan[j].map((v, i) => ({
                  time: (i + 1) * 86400,
                  value: v * 100,
                })),
                color: "#737399",
              }))}
            />
          ) : (
            <div className="gate">
              <ShieldCheck size={32} />
              <h2>
                {d.complete < 90
                  ? d.complete + " / 90 Tage"
                  : stats[choice]?.status || "Zu wenige Daten"}
              </h2>
              <progress max="90" value={d.complete} />
            </div>
          )}
        </section>
        <Grid
          title="100.000 Pfade"
          labels="Portfolio|Ziel|Verlust|≤ 50 $|DD P95|10 Verluste"
          info="5-Tage-Blöcke · Median und 5./95. Perzentil · Stress mit zehn mittleren Verlusttagen"
          rows={rowsOf(stats, (x) => [
            x.name,
            ...[x.goal, x.loss, x.half, x.dd, x.ten].map((v) => pct(v)),
          ])}
        />
        <Grid
          title="Validierung"
          labels="Variante|Status|DSR|PBO|p korr.|Prüfungen|Holdout"
          rows={rowsOf(stats, (x) => [
            x.name,
            x.status,
            pct(x.dsr),
            pct(x.pbo),
            pct(x.adjusted),
            x.cv,
            pct(x.holdout),
          ])}
        />
      </>
    );
  }
  if (page === 7)
    return (
      <>
        <Metrics
          items={[
            ["Kontrakte", d?.feed.quotes],
            ["Feed", num(d?.feed.lag, 0) + " ms"],
            ["Speicher frei", num(d?.free / 1e9, 1) + " GB"],
            ["Lücken", d?.gaps],
          ]}
        />
        <Grid
          title="Dienste"
          labels="Dienst|Status|Aktualisiert"
          rows={keys.map((k, i) => {
            const x = data[k],
              t = x?.state?.updated ?? x?.updated;
            return {
              raw: x,
              cells: [
                [
                  "Konten",
                  "Marktdaten",
                  "Portfolios",
                  "Alpha",
                  "Forschung",
                  "Einzelkonto",
                  "Profitability",
                  "Intelligence",
                  "Discovery",
                  "Smart Money",
                ][i],
                !x
                  ? "Offline"
                  : x.gap ||
                      x.connected === false ||
                      x.online === false ||
                      Date.now() - t > (i === 5 ? 600000 : 65000)
                    ? "Prüfen"
                    : "Aktiv",
                date(t),
              ],
            };
          })}
        />
        <Grid
          title="Börsen"
          labels="Börse|Kurs|Updates|Reconnects|Status"
          rows={rowsOf(entries(a?.venues), (x) => [
            x.name,
            cash(x.px),
            x.count,
            x.retries,
            x.fresh ? "Aktiv" : "Veraltet",
          ])}
        />
      </>
    );
  return (
    <>
      <section>
        <h2>Kosten</h2>
        <Facts
          obj={{
            "Betrieb · 30 Tage": cash(d?.monthly, 4),
            Annahme: d?.estimated,
            "Maker · Konten": "0,020 %",
            Taker: "0,055 %",
            "Portfolio-Slippage": "1 bp",
            "Einzelkonto · Monat": cash(single?.monthly),
          }}
        />
      </section>
      <section>
        <h2>Sitzung</h2>
        <div className="actions">
          <a href="/journal" download>
            Journal exportieren
          </a>
          <form method="post" action="/logout">
            <Button>
              <LogOut size={15} /> Abmelden
            </Button>
          </form>
        </div>
      </section>
      <section>
        <details>
          <summary>Lizenzen</summary>
          <a href="/assets/licenses.md" download>
            Open Source
          </a>
          <br />
          <a
            href="https://www.tradingview.com/"
            target="_blank"
            rel="noreferrer"
          >
            TradingView Lightweight Charts™ © 2026 TradingView, Inc.
          </a>
        </details>
      </section>
    </>
  );
}

function App() {
  const [[path, tab], go] = useState(route),
    [menu, toggle] = useState(false),
    [searching, openSearch] = useState(false),
    [term, find] = useState("");
  const page = Math.max(paths.indexOf(path), 0);
  const paper = paperViews.includes(paths[page]);
  const localView = paper || ["archive", "profiles", "comparison", "studies"].includes(paths[page]);
  const { data, live } = useFeed(!localView);
  useEffect(() => {
    const on = () => {
      go(route());
      toggle(false);
      window.scrollTo(0, 0);
    };
    const shortcut = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        openSearch(true);
      }
    };
    window.addEventListener("hashchange", on);
    window.addEventListener("keydown", shortcut);
    return () => {
      window.removeEventListener("hashchange", on);
      window.removeEventListener("keydown", shortcut);
    };
  }, []);
  const [drafts, setDrafts] = useState<Revision[]>([]);
  const results = useResults();
  const [wide, expand] = useState(false);
  const group = groups.find(item => item.routes.includes(paths[page])) ?? groups[0];
  const link = (item: typeof group, i: number) => {
    const Icon = [LayoutDashboard, ArrowLeftRight, Layers, Wallet, FlaskConical, Activity, Server][i];
    return (
      <a
        key={item.title}
        title={item.title}
        aria-label={item.title}
        href={"#" + item.routes[0]}
        aria-current={item === group ? "page" : undefined}
        onClick={() => toggle(false)}
      >
        <Icon size={19} />
        <span>{item.title}</span>
      </a>
    );
  };
  const stale =
    keys.some((k) => !data[k]) ||
    !data["/state"]?.connected ||
    Date.now() - data["/state"]?.updated > 20000 ||
    data["/mission"]?.gap;
  return (
    <>
      <aside className={wide?"wide":""}>
        <a className="brand" href="#overview" aria-label="Quant · Startseite">
          <img src="/q.svg" width="32" height="32" alt="" /><span>Quant</span>
        </a>
        <nav>
          {groups.map(link)}
        </nav>
        <form action="/logout" method="post">
          <Button variant="ghost" title="Abmelden" aria-label="Abmelden">
            <LogOut size={17} />
          </Button>
        </form>
      </aside>
      <main data-route={paths[page]}>
        <header>
          <button type="button" className="rail-toggle" aria-label="Navigation erweitern" aria-pressed={wide} onClick={()=>expand(!wide)}><PanelLeft size={17}/></button>
          <div className="qp-crumb"><a href="#overview" aria-label="Quant · Startseite"><img src="/q.svg" width="27" height="27" alt="" /></a><b>Quant</b><span>/</span>{group.title}</div>
          <div className="badges">
            <span>Paper</span>
            {localView ? <strong>{paper ? (path === "following" ? "Perps" : "Konten") : path === "profiles" ? "Entwurf" : "Archiv"}</strong> :
            <strong className={live && !stale ? "up" : "warn"}>
              <Radio size={15} />
              {!live ? "Verbinden" : stale ? "Prüfen" : "Live"}
            </strong>}
          </div>
          <div className="qp-quick">
            <button title="Suche (Strg+K)" aria-label="Suche" onClick={() => openSearch(true)}><Search size={16}/></button>
            <a href="#comparison" className={results.warning?"warn":""} title={results.warning?"Serverprüfung prüfen":"Prüfbericht und Vergleich"} aria-label="Vergleich"><ShieldCheck size={16}/><span>{results.warning?"Prüfung offen":"Vergleich"}</span></a>
            <a href="#manage" aria-label="Profil bearbeiten"><Plus size={16}/><span>Strategieprofil</span></a>
          </div>
        </header>
        {searching && <Modal title="Bereich suchen" close={() => {openSearch(false); find("")}}>
          <input className="qp-query" aria-label="Bereich suchen" autoFocus placeholder="Name oder Bereich …"
            value={term} onChange={e => find(e.target.value)}/>
          <div className="qp-hits">
            {groups.flatMap(item => item.routes.map(route => {
              const name = item.title + " / " + pages[paths.indexOf(route)];
              return name.toLowerCase().includes(term.trim().toLowerCase()) &&
                <a key={route} href={"#" + route} onClick={() => {openSearch(false); find("")}}>{name}</a>;
            }))}
          </div>
        </Modal>}
        <div className="qp-routes" role="navigation" aria-label={group.title}>
          <h1>{page === 0 ? "Dashboard" : pages[page]}</h1>
          {(group.title === "Research" ? group.routes.slice(0,4) : group.routes.length > 1 ? group.routes : []).map(route => (
            <a key={route} href={"#" + route} aria-current={route === paths[page] ? "page" : undefined}>
              {pages[paths.indexOf(route)]}
            </a>
          ))}
        </div>
        {paper ? <Paper path={paths[page]} />
          : path === "studies" ? <section><h2>Unabhängige Kontrollläufe</h2><p>Diese Studien führen eigene Konten. Ihre Ergebnisse fließen nicht in die Spot-Konten ein.</p><div className="p27-studies">{group.routes.slice(4).map(r=><a key={r} href={"#"+r}>{pages[paths.indexOf(r)]} ↗</a>)}</div></section>
          : path === "archive" ? <Overview drafts={drafts} results={results}/>
          : path === "profiles" ? <Profiles drafts={drafts} save={setDrafts}/>
          : path === "comparison" ? <><ReportStatus results={results} expanded/><SharedResults/></>
          : <Dashboard key={page + path + (tab || "")} page={path === "lab" ? 0 : page} tab={tab} data={data}/>}

      </main>
      <nav className="bottom">
        {groups.slice(0, 4).map(link)}
        <button aria-expanded={menu} onClick={() => toggle(!menu)}>
          <MoreHorizontal size={19} />
          Mehr
        </button>
      </nav>
      {menu && (
        <Modal title="Menü" close={() => toggle(false)}>
          <nav>
            {groups.map(link)}
          </nav>
          <form action="/logout" method="post"><Button variant="ghost"><LogOut size={17}/>Abmelden</Button></form>
        </Modal>
      )}
    </>
  );
}
window.addEventListener("pageshow", (e) => {
  if (e.persisted) location.reload();
});
if ("serviceWorker" in navigator)
  navigator.serviceWorker.register("/sw.js").catch(() => {});
createRoot(document.getElementById("root")!).render(<App />);
function Waterfall({ x }) {
  const amounts = [
    x.gross,
    -x.maker,
    -x.taker,
    -x.slip,
    -x.funding,
    -x.ops,
    x.net,
  ];
  const labels = [
    "Brutto",
    "Maker",
    "Taker",
    "Ausführung",
    "Funding",
    "Betrieb",
    "Netto",
  ];
  let balance = 0;
  const segments = amounts.map((v, i) => {
    const start = i === 6 ? 0 : balance;
    balance = start + v;
    return [start, balance];
  });
  const low = Math.min(...segments.flat(), 0),
    high = Math.max(0, ...segments.flat());
  const at = (v) => ((v - low) / Math.max(high - low, 0.01)) * 100;
  return (
    <section>
      <div className="head">
        <h2>Gewinn und Kosten</h2>
        <span>USD</span>
      </div>
      {segments.map(([a, b], i) => (
        <div className="cascade" key={i}>
          <span>{labels[i]}</span>
          <div>
            <i style={{ left: at(0) + "%" }} />
            <b
              style={{
                left: at(Math.min(a, b)) + "%",
                width: Math.abs(at(b) - at(a)) + "%",
                background: amounts[i] >= 0 ? "#34d399" : "#fb7185",
              }}
            />
          </div>
          <strong>{num(amounts[i], 4)}</strong>
        </div>
      ))}
    </section>
  );
}
function Funnel({ x }) {
  const labels = [
    "Signale",
    "Akzeptiert",
    "Orders",
    "Ausgeführt",
    "Geschlossen",
    "Profitabel",
  ];
  return (
    <section>
      <div className="head">
        <h2>Signalverlauf</h2>
        <span>{pct(x.fills / x.orders)} Fills</span>
      </div>
      {[x.signals, x.accepted, x.orders, x.fills, x.closed, x.wins].map(
        (v, i) => (
          <div className="cascade funnel" key={i}>
            <span>{labels[i]}</span>
            <div>
              <b style={{ width: (100 * v) / Math.max(1, x.signals) + "%" }} />
            </div>
            <strong>{v}</strong>
          </div>
        ),
      )}
    </section>
  );
}
function Profitability({ data: p }) {
  const [group, change] = useState("Ausführung"),
    [selected, pick] = useState(0),
    [stage, show] = useState(""),
    [stress, scenario] = useState(false);
  if (!p) return <section className="empty">Daten ausstehend</section>;
  const period = p.periods.find((x) => x.name === stage) || p.periods.at(-1);
  const variants = period.rows.filter((x) => x.group === group);
  const ref = variants[selected] || variants[0];
  const x = stress ? ref.stress : ref;
  const hurdle = ref.capital * p.goal;
  const progress = x.realized / hurdle;
  const groups = [...new Set(p.registry.map((v) => v.group))];
  const info = (
    <Facts
      obj={{
        Start: date(p.start),
        Freigabe: date(p.release),
        "Korrigierte Vergleiche": p.trials,
        Tagesblöcke: 15,
        Zielbasis: "Realisierter Nettoertrag",
        "Uhrkorrektur (ms)": p.clock,
        Kontrolle: "Gepaart je Familie · 2-Tage-Blöcke",
        Mindestabdeckung: "99 %",
        Mindestabschlüsse: 20,
        Stress: "Doppelte Gebühren · 1,5 s · 4 bp",
        Betrieb: "12 USD pro Jahr",
        Freigaberegel: "Drei positive Zeiträume · manuelle Prüfung",
        Spot: p.spot,
        Perpetuals: p.linear,
        Minuten: period.samples,
        Lücken: period.gaps,
        Unterbrechungen: period.invalid,
        Protokoll: p.sha,
      }}
    />
  );
  return (
    <>
      <div className="profit-head">
        <Tabs
          items={groups}
          value={group}
          set={(g) => {
            change(g);
            pick(0);
          }}
        />
        <span className={p.sealed || p.gap ? "warn" : "up"}>
          {p.gap ? "Datenlücke" : p.phase}
          {p.sealed ? " · versiegelt" : ""}
        </span>
      </div>
      <div className="profit-head">
        <select
          aria-label="Experiment"
          value={ref.id}
          onChange={(e) =>
            pick(variants.findIndex((v) => v.id === e.target.value))
          }
        >
          {variants.map((v) => (
            <option key={v.id} value={v.id}>
              {v.name}
            </option>
          ))}
        </select>
        <select
          aria-label="Zeitraum"
          value={period.name}
          onChange={(e) => show(e.target.value)}
        >
          {p.periods.map((v) => (
            <option key={v.name}>{v.name}</option>
          ))}
        </select>
        <Tabs
          items={["Basis", "Stress"]}
          value={stress ? "Stress" : "Basis"}
          set={(v) => scenario(v === "Stress")}
        />
      </div>
      <Metrics
        items={[
          ["Kontostand", cash(x.balance), Wallet],
          ["Netto", signed(x.return), ChartNoAxesCombined],
          ["Realisiert", cash(x.realized, 3), ArrowLeftRight],
          ["Max. Drawdown", pct(x.dd), TrendingDown],
        ]}
      />
      <section className="goal">
        <div className="head">
          <h2>30-Tage-Ziel · {pct(p.goal)}</h2>
          <strong>{cash(Math.max(0, hurdle - x.realized))} offen</strong>
        </div>
        <div>
          <progress
            aria-label="Zielerreichung"
            value={Math.max(0, Math.min(progress, 1))}
            max={1}
          />
          <span>{pct(progress, 1)}</span>
        </div>
      </section>
      <div className="profit-pair">
        <Waterfall x={x} />
        <Funnel x={x} />
      </div>
      <Grid
        title={group + " · " + period.name}
        labels="Variante|Netto|Brutto|Stress netto|Trades|Max. DD|Status"
        info={info}
        rows={variants.map((v) => ({
          title: v.name,
          order: [
            v.name,
            v.return,
            v.gross / v.capital,
            v.stress.return,
            v.closed,
            v.dd,
          ],
          cells: [
            v.name,
            signed(v.return),
            pct(v.gross / v.capital),
            signed(v.stress.return),
            v.closed,
            pct(v.dd),
            v.verdict || (v.open ? "Offen" : "Aktiv"),
          ],
          extra: (
            <Facts
              obj={{
                Kapital: cash(v.capital),
                Treffer: pct(v.wins / v.closed),
                Teilfüllungen: v.partial,
                Verpasst: v.misses,
                "Zu klein": v.small,
                "Verpasster Gewinn": cash(v.missed, 4),
                "Vermiedener Verlust": cash(v.avoided, 4),
                "Ungünstige Fills": v.adverse,
                "Taker-Ersatz": v.forced,
                "Ø MFE": pct(v.mfe),
                "Ø MAE": pct(v.mae),
                "BTC-Beta": num(v.beta, 3),
                Korrelation: num(v.correlation, 3),
                "p korrigiert": num(v.adjusted, 5),
              }}
            />
          ),
          raw: v,
        }))}
      />
      <Grid
        title="Experimentregister"
        labels="Experiment|Status|Gruppe|Beobachtung|Blindtest|Replikation"
        limit={30}
        info={info}
        tools={p.release ? <span>Freigabe · {date(p.release)}</span> : null}
        rows={p.registry.map((v) => ({
          raw: v,
          title: v.name,
          cells: [
            v.name,
            v.status,
            v.group,
            ...[0, 1, 2].map((j) => v.results[j] || "—"),
          ],
        }))}
      />
    </>
  );
}
const jobNames = {
  daily: "Tagesanalyse",
  context: "Marktregime",
  weekly: "Wochenanalyse",
  proposal: "Hypothese",
  critique: "Gegenprüfung",
  anomaly: "Auffälligkeit",
  monthly: "Monatsbericht",
  chat: "Frage",
};
const eur = (n, d = 2) => (n == null ? "—" : num(n / 1e6, d) + " €");
function Intelligence({ info }) {
  const [tab, choose] = useState("Analysen"),
    [question, write] = useState(""),
    [busy, wait] = useState(false),
    [error, notify] = useState("");
  if (!info) return <section className="empty">Daten ausstehend</section>;
  const { budget: b, paper, context, quote, summary } = info;
  const state = !info.configured
    ? "API-Key fehlt"
    : info.gap
      ? "Datenlücke"
      : b.remaining <= 0
        ? "Pausiert"
        : b.remaining <= 2e6
          ? "Reserve"
          : info.calls[0]?.status?.startsWith("HTTP")
            ? info.calls[0].status
            : "Bereit";
  async function ask(e) {
    e.preventDefault();
    if (busy || !question.trim()) return;
    wait(true);
    notify("");
    try {
      const r = await fetch("/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const v = await r.json();
      if (v.status === "ok") {
        write("");
        choose("Chat");
      } else
        notify(
          {
            busy: "Eine Analyse läuft bereits.",
            budget: "Budget ausgeschöpft.",
            rate: "Anfragelimit erreicht.",
            invalid: "Frage prüfen. Keine Zugangsdaten senden.",
            offline: "API-Key fehlt.",
            stale: "Marktdaten veraltet.",
            size: "Anfrage zu groß.",
          }[v.status] || "Anfrage nicht abgeschlossen.",
        );
    } catch {
      notify("Verbindung unterbrochen. Kostenprotokoll prüfen.");
    } finally {
      wait(false);
    }
  }
  const list = info.calls.filter(
    (x) => x.result && (tab === "Chat" ? x.kind === "chat" : x.kind !== "chat"),
  );
  const grid = paper.accounts.length ? paper.accounts : [null, null, null];
  return (
    <>
      <div className="profit-head">
        <Tabs
          items={["Analysen", "Chat", "Paper-Test", "Gedächtnis", "Kosten"]}
          value={tab}
          set={choose}
        />
        <span className={state === "Bereit" ? "up" : "warn"}>{state}</span>
      </div>
      <Metrics
        items={[
          [b.period, eur(b.cap), Wallet],
          ["Verbraucht", eur(b.spent, 3), ChartColumnIncreasing],
          ["Reserviert", eur(b.held, 3), ShieldCheck],
          ["Verfügbar", eur(b.remaining), Target],
        ]}
      />
      <section className="goal">
        <div className="head">
          <h2>Monatsbudget</h2>
          <span>{b.n} Anfragen</span>
        </div>
        <div>
          <progress
            aria-label="Monatsbudget"
            value={b.spent + b.held}
            max={b.cap}
          />
          <span>{pct((b.spent + b.held) / b.cap, 1)}</span>
        </div>
      </section>
      {tab === "Analysen" && summary && (
        <section>
          <div className="head">
            <h2>Marktübersicht</h2>
            <span>{date(summary.t * 1000)}</span>
          </div>
          <Facts
            obj={{
              "Ø Konten": cash(summary.lab, 3),
              "Ø Orderbuch": cash(summary.book, 3),
              "Gebühren · 16 Konten": cash(summary.fees, 3),
              "Max. Drawdown": pct(summary.dd),
              Regime: context?.regime,
              Exposition: context ? pct(context.exposure / 100) : null,
              Filter: context?.allow,
              Einschätzung: context ? date(context.time * 1000) : null,
            }}
          />
        </section>
      )}
      {tab === "Chat" && (
        <section>
          <form className="ask" onSubmit={ask}>
            <textarea
              aria-label="Frage"
              value={question}
              maxLength={400}
              rows={3}
              placeholder="Welche Strategie verliert am meisten durch Gebühren?"
              onChange={(e) => write(e.target.value)}
            />
            <div className="actions">
              <span>
                {quote
                  ? "Schätzung " +
                    eur(quote.expected, 3) +
                    " · Reservierung ca. " +
                    eur(quote.hold, 3)
                  : state}
              </span>
              <Button
                disabled={
                  busy || !question.trim() || !quote || quote.hold > b.remaining
                }
                type="submit"
              >
                {busy ? "Läuft …" : "Fragen"}
                <ArrowUpRight size={16} />
              </Button>
            </div>
            {error && (
              <div role="alert" className="warn">
                {error}
              </div>
            )}
          </form>
        </section>
      )}
      {(tab === "Chat" || tab === "Analysen") &&
        (list.length ? (
          list.map((c) => (
            <section className="reading" key={c.id}>
              <div className="head">
                <h2>{c.question || c.result.title}</h2>
                <span>
                  {jobNames[c.kind]} · {date(c.stamp * 1000)} ·{" "}
                  {eur(c.charged, 4)}
                </span>
              </div>
              <p>{c.result.analysis}</p>
              <details>
                <summary>Details</summary>
                <Facts obj={c.result} />
              </details>
            </section>
          ))
        ) : (
          <section className="empty">
            {tab === "Chat" ? "Keine Fragen" : "Noch keine Berichte"}
          </section>
        ))}
      {tab === "Gedächtnis" && (
        <>
          <Grid
            title="Forschungsnotizen"
            labels="Bereich|Erkenntnis|Datum"
            rows={rowsOf(info.memory, (x) => [
              jobNames[x.kind],
              x.finding,
              date(x.stamp * 1000),
            ])}
          />
          <Grid
            title="Hypothesen"
            labels="Name|Status|Start|Regel"
            rows={rowsOf(paper.trials, (x) => [
              x.title,
              x.status,
              date(x.start * 1000),
              x.rule.family,
            ])}
          />
        </>
      )}
      {tab === "Paper-Test" && (
        <>
          <Grid
            title="ETH / USDT"
            labels="Vergleich|Handel|Betrieb inkl.|All-in|Trades|Max. DD"
            info={
              <Facts
                obj={{
                  Start: "100 USD pro Konto",
                  Signal: "15 Min. Momentum · 20 bp",
                  Auswertung: "Stündlich · 30 Minuten Haltedauer",
                  Kosten: "12 USD pro Jahr und Konto",
                  "All-in": "Je Einzelkonto mit den gesamten Forschungskosten",
                  Signale: paper.paired,
                  Ausgesetzt: paper.missed,
                }}
              />
            }
            rows={grid.map((x, i) => ({
              raw: x,
              cells: [
                ["Kontrolle", "Marktregime", "Risikofilter"][i],
                ...(x
                  ? [
                      cash(x.trading, 3),
                      cash(x.operational, 3),
                      cash(x.standalone, 3),
                      x.closed,
                      pct(x.dd),
                    ]
                  : ["Wartet", "—", "—", "—", "—"]),
              ],
            }))}
          />
          <section>
            <h2>Vergleich gesamt</h2>
            <Facts
              obj={{
                "API-Kosten einmalig": cash(info.apiUSD, 4),
                "Netto inkl. API": paper.accounts.length
                  ? cash(info.platform, 4)
                  : "—",
              }}
            />
          </section>
          <Grid
            title="Vorwärtstests"
            labels="Hypothese|Status|Netto|Kontrolle|Blindtest"
            rows={rowsOf(paper.trials, (x) => [
              x.title,
              x.status,
              cash(x.periods[0]?.[0].operational, 3),
              cash(x.periods[0]?.[1].operational, 3),
              cash(x.periods[1]?.[0].operational, 3),
            ])}
          />
        </>
      )}
      {tab === "Kosten" && (
        <>
          <section>
            <h2>Abrechnung · UTC</h2>
            <Facts
              obj={{
                Eingabetokens: b.incoming,
                Ausgabetokens: b.outgoing,
                "API laut Verbrauch": cash(b.usd / 1e6, 5),
                "Budgetkurs inkl. Puffer": num(b.rate) + " €/USD",
                Automatik: "8 €",
                Reserve: "2 €",
                Vorschläge: "bis 5 €",
                "Wochenbericht & Regime": "bis 7 €",
              }}
            />
          </section>
          <Grid
            title="Kostenprotokoll"
            labels="Typ|Budgetkosten|Geschätzt|Gebunden|Status|Zeit"
            rows={rowsOf(info.calls, (x) => [
              jobNames[x.kind],
              eur(x.charged, 4),
              eur(x.estimate, 4),
              eur(x.reserved, 4),
              x.status,
              date(x.stamp * 1000),
            ])}
          />
        </>
      )}
    </>
  );
}

function Discovery({ data: d, budget }) {
  const [tab, choose] = useState("Signale"),
    [stage, show] = useState(""),
    [index, setIndex] = useState(2),
    [selected, select] = useState(0);
  if (!d) return <section className="empty">Daten ausstehend</section>;
  const period = d.periods.find((p) => p.name === stage) || d.periods.at(-1);
  const { rows } = period;
  const rank = [...rows].sort(
    (a, b) =>
      (b.cells[index].edge ?? -Infinity) - (a.cells[index].edge ?? -Infinity),
  );
  const edge = (x) =>
    x == null ? (
      "—"
    ) : (
      <span className={x > 0 ? "up" : x < 0 ? "down" : ""}>{cash(x, 4)}</span>
    );
  const interval = (c) =>
    c.interval ? c.interval.map((v) => pct(v, 0)).join(" – ") : "—";
  const bp = (v) => (v == null ? "—" : num(v * 10000, 1));
  const count = rows.reduce((n, r) => n + r.signals, 0);
  const costs = d.reviews.filter(
    (r) => r.stamp >= period.start && r.stamp < period.end,
  );
  const fees = costs.reduce((n, v) => n + (v.receipt?.usd || 0) / 1e6, 0);
  const pnl = rows.reduce((n, r) => n + r.book.balance - 100, 0);
  const active = rows[selected];
  const tools = (
    <select
      aria-label="Horizont"
      value={index}
      onChange={(e) => setIndex(+e.target.value)}
    >
      {d.horizons.map((n, i) => (
        <option key={i} value={i}>
          {n} min
        </option>
      ))}
    </select>
  );
  const protocol = (
    <Facts
      obj={{
        Start: date(d.start),
        Blindtest: date(d.cut),
        Freigabe: date(d.unlock),
        Varianten: 30,
        Kontrolle: "Gleicher Markt und Richtung, Einstieg 1–14 min später",
        Einsatz: "Max. 50 $ je Konto",
        Ausstieg: "15 Minuten",
        Taker: "5,5 bp je Seite",
        Ausführung: "Buchtiefe + 1 bp je Seite",
        Betrieb: "12 $ je Jahr und Konto",
        Prüfung:
          "Zweiseitiger Vorzeichentest · Tagesdifferenzen · Bonferroni × 30",
        Intervall: "95 % Wilson · Anteil positiver Tage ohne Gleichstand",
        Datenlücken: d.gaps,
        "Unvollständige Minuten": d.missing,
        Protokoll: d.sha,
      }}
    />
  );
  return (
    <>
      <div className="profit-head discovery">
        <Tabs
          items={[
            "Signale",
            "Heatmap",
            "Konten",
            "Märkte",
            "Statistik",
            "Forschung",
          ]}
          value={tab}
          set={choose}
        />
        <select
          aria-label="Stichprobe"
          value={period.name}
          onChange={(e) => show(e.target.value)}
        >
          {d.periods.map((p) => (
            <option key={p.name}>{p.name}</option>
          ))}
        </select>
      </div>
      <Metrics
        items={[
          [
            d.sealed ? "Blindtest gesperrt" : "Phase",
            d.sealed ? date(d.unlock) : period.name,
            ShieldCheck,
          ],
          ["Signale", count, Activity],
          ["Marktbreite", pct(d.breadth, 0), Radio],
          ["Daten", d.gap ? "Anlauf / Lücke" : d.regime, Layers],
        ]}
      />
      {tab === "Signale" && (
        <>
          <Grid
            title="Signal-Ranking"
            info={protocol}
            tools={tools}
            labels="Strategie|Signale|Paare|Ø Brutto|Ø Netto|Ø Vorteil|Tiefpunkt"
            rows={rank.map((r) => {
              const c = r.cells[index];
              return {
                raw: { Regel: r.rule, ...c },
                order: [r.name, r.signals, c.n, c.gross, c.net, c.edge, c.mae],
                cells: [
                  r.name,
                  r.signals,
                  c.n,
                  cash(c.gross, 4),
                  cash(c.net, 4),
                  edge(c.edge),
                  cash(c.mae, 4),
                ],
              };
            })}
          />
          <Grid
            title="Letzte Signale"
            labels="Strategie|Markt|Richtung|Regime|Kontrolle|Zeit"
            rows={rowsOf(period.recent, (x) => [
              x.name,
              coin(x.symbol),
              x.side > 0 ? "Long" : "Short",
              x.regime,
              "+" + x.delay + " min",
              date(x.t),
            ])}
          />
        </>
      )}
      {tab === "Heatmap" && (
        <section>
          <div className="head">
            <h2>Ø Vorteil · USD je Paar</h2>
          </div>
          <div className="alpha-map">
            <div>
              <b>Signal</b>
              {d.horizons.map((h) => (
                <b key={h}>{h} m</b>
              ))}
            </div>
            {rows.map((r, j) => (
              <div key={j}>
                <b>{r.name}</b>
                {r.cells.map((c, i) => (
                  <button
                    key={i}
                    aria-pressed={i === index && selected === j}
                    aria-label={r.name + " " + d.horizons[i] + " min"}
                    style={{
                      background:
                        c.edge == null
                          ? "var(--panel)"
                          : (c.edge > 0
                              ? "rgba(23,186,129,"
                              : "rgba(234,84,86,") +
                            (0.09 + Math.min(0.5, Math.abs(c.edge) * 4)) +
                            ")",
                    }}
                    onClick={() => {
                      setIndex(i);
                      select(j);
                    }}
                  >
                    {num(c.edge, 3)}
                  </button>
                ))}
              </div>
            ))}
          </div>
          <h2>
            {active.name} · {d.horizons[index]} min
          </h2>
          <Facts
            obj={{
              Paare: active.cells[index].n,
              "Ø Vorteil": cash(active.cells[index].edge, 5),
              "Ø Netto": cash(active.cells[index].net, 5),
              Tiefpunkt: cash(active.cells[index].mae, 5),
              Regel: active.rule,
            }}
          />
        </section>
      )}
      {tab === "Konten" && (
        <>
          <Metrics
            items={[
              ["Startkapital", cash(600)],
              ["Realisiert inkl. Betrieb", cash(pnl, 4)],
              ["Forschung", cash(fees, 5)],
              [
                "Nach allen Kosten",
                rows.some((r) => r.book.missing) ||
                costs.some((r) => r.receipt?.usd == null)
                  ? "Offen"
                  : cash(pnl - fees, 4),
              ],
            ]}
          />
          <Grid
            title="Paper-Konten · 15 min"
            info={protocol}
            labels="Strategie|Trades|Brutto|Netto inkl. Betrieb|Stand|Kontrolle|DD realisiert|Fehlend"
            rows={rowsOf(rows, (r) => [
              r.name,
              r.book.closed,
              cash(r.book.gross, 4),
              edge(r.book.balance - 100),
              cash(r.book.balance, 3),
              cash(r.control.balance, 3),
              pct(r.book.dd),
              r.book.missing,
            ])}
          />
          <Grid
            title="Zielvergleich · 6,18 % in 30 Tagen"
            labels="Strategie|Laufzeit|Netto inkl. Forschungsanteil|Rendite|Differenz zu 6,18 $"
            rows={rowsOf(rows, (r) => {
              const net = r.book.balance - 100 - fees / 6,
                known =
                  !costs.some((v) => v.receipt?.usd == null) && !r.book.missing;
              return [
                r.name,
                num((period.end - period.start) / 86400000, 2) + " d",
                known ? cash(net, 4) : "Offen",
                known ? pct(net / 100, 3) : "—",
                known && period.name !== "Gesamt" ? cash(net - 6.18, 4) : "—",
              ];
            })}
          />
          <Grid
            title="Kontrollkonten · 15 min"
            labels="Strategie|Trades|Brutto|Netto inkl. Betrieb|Stand|DD realisiert|Fehlend"
            rows={rowsOf(rows, (r) => [
              r.name,
              r.control.closed,
              cash(r.control.gross, 4),
              edge(r.control.balance - 100),
              cash(r.control.balance, 3),
              pct(r.control.dd),
              r.control.missing,
            ])}
          />
          <Grid
            title="Handelskosten"
            labels="Strategie|Gebühren|Spread & Slippage|Funding|Betrieb|Netto Handel"
            rows={rowsOf(rows, (r) => [
              r.name,
              ...["fees", "slip", "funding", "ops", "net"].map((k) =>
                cash(r.book[k], 5),
              ),
            ])}
          />
        </>
      )}
      {tab === "Märkte" && (
        <>
          <Grid
            title={"Perpetuals · " + clock(d.bar)}
            labels="Markt|Kurs|1 min|Open Interest|Δ OI|Funding 8h · bp|Δ bp|Basis · bp"
            rows={rowsOf(d.live, (x) => [
              coin(x.symbol),
              cash(x.mid, 4),
              pct(x.move, 3),
              num(x.oi, 0),
              pct(x.oiChange, 3),
              bp(x.rate),
              bp(x.fundingChange),
              bp(x.basis),
            ])}
          />
          <Grid
            title="Orderflow · 1 min"
            labels="Markt|Käufe|Verkäufe|Flow|Buch|Liq. Long − Short|Spot Δ"
            rows={rowsOf(d.live, (x) => [
              coin(x.symbol),
              cash(x.buy, 0),
              cash(x.sell, 0),
              pct(x.flow, 1),
              pct(x.book, 1),
              cash(x.liq, 0),
              pct(x.lead, 3),
            ])}
          />
        </>
      )}
      {tab === "Statistik" && (
        <>
          <Grid
            title="Tagesvergleich"
            tools={tools}
            info={protocol}
            labels="Strategie|Paare|Tage|Positive Tage · 95 %|p korrigiert|Ø Vorteil"
            rows={rowsOf(rows, (r) => {
              const c = r.cells[index];
              return [
                r.name,
                c.n,
                c.days,
                interval(c),
                num(c.p, 5),
                edge(c.edge),
              ];
            })}
          />
          <Grid
            title="Regime · Ø Vorteil · 15 min"
            labels="Strategie|Trend|Seitwärts|Stress"
            rows={rowsOf(rows, (r) => [
              r.name,
              ...Object.values(r.regimes).map((v: any) => edge(v.edge)),
            ])}
          />
          <section>
            <h2>Versuchsplan</h2>
            {protocol}
          </section>
        </>
      )}
      {tab === "Forschung" && (
        <>
          <Grid
            title="Prüfwarteschlange · 15 min"
            info={protocol}
            labels="Hypothese|Paare|Befund|Ø Vorteil"
            rows={rowsOf(
              [...rows].sort((a, b) => b.cells[2].n - a.cells[2].n),
              (r) => {
                const c = r.cells[2];
                return [
                  r.name,
                  c.n,
                  !c.n
                    ? "Offen"
                    : c.days < 10
                      ? "Daten sammeln"
                      : c.edge <= 0
                        ? "Kein Vorteil"
                        : c.p < 0.05
                          ? "Prüfen"
                          : "Unsicher",
                  edge(c.edge),
                ];
              },
            )}
          />
          <section>
            <h2>Wochenprüfung</h2>
            <Facts
              obj={{
                Beginn: date(d.start + 86400000),
                Ende: date(d.cut),
                Prüfungen: d.reviews.length,
                "Monatsbudget frei": eur(budget?.remaining),
                "Budgetgrenze für Prüfung": "4,50 € inkl. Reservierungen",
              }}
            />
          </section>
          {d.reviews.map((v) => (
            <section key={v.stamp}>
              <div className="head">
                <h2>{v.receipt?.result?.title || "Prüfung"}</h2>
                <span>
                  {date(v.stamp)} · {eur(v.receipt?.charged, 4)}
                </span>
              </div>
              <p>
                {v.receipt?.result?.analysis ||
                  v.receipt?.status ||
                  "Ausstehend"}
              </p>
              <details>
                <summary>Prüfauftrag</summary>
                {v.question}
              </details>
            </section>
          ))}
          <Grid
            title="Feste Regeln"
            labels="Strategie|Auslöser"
            rows={rowsOf(rows, (r) => [
              r.name,
              <span style={{ whiteSpace: "normal" }}>{r.rule}</span>,
            ])}
          />
        </>
      )}
    </>
  );
}

function SmartMoney({ data: d, budget }) {
  const [tab, set] = useState("Übersicht"),
    [stage, show] = useState(""),
    [selected, pick] = useState(""),
    [filter, narrow] = useState("Alle"),
    [delay, lag] = useState(0);
  if (!d) return <section className="empty">Daten ausstehend</section>;
  const period = d.periods.find((p) => p.name === stage) || d.periods.at(-1),
    rows = period.rows;
  const who = (x) => x?.slice(0, 8) || "—";
  const review = d.reviews.filter(
    (r) => r.stamp >= period.start && r.stamp < period.end,
  );
  const api = review.some((v) => v.receipt?.usd == null)
    ? null
    : review.reduce((n, r) => n + r.receipt.usd / 1e6, 0);
  const books = rows.map((r) => r.delays[0].book);
  const closed = books.reduce((n, b) => n + b.closed, 0);
  const net =
    api == null || books.some((b) => b.missing)
      ? null
      : books.reduce((n, b) => n + b.balance - 100, 0) - api;
  const trader = d.traders.find((x) => x.id === selected) || d.traders[0];
  const list = d.traders.filter(
    (v) =>
      filter === "Alle" ||
      (filter === "Rangliste" ? v.rank : v.grade === filter),
  );
  const see = (x) => {
    pick(x.id);
    set("Profil");
  };
  const label = (v, n = 4) =>
    v == null ? (
      "—"
    ) : (
      <span className={v > 0 ? "up" : v < 0 ? "down" : ""}>{cash(v, n)}</span>
    );
  const settings = (
    <Facts
      obj={{
        Start: date(d.start),
        Blindtest: date(d.cut),
        Freigabe: date(d.unlock),
        Versuche: 60,
        Kapital: "100 USDC je Konto",
        Einsatz: "Max. 50 USDC",
        Ausführung: "Bybit EU · Spot · USDC",
        Haltedauer: "60 min",
        Kontrolle: "Zufällige andere Kaufadresse der letzten Minute",
        Gebühren: "0,1 % je Seite + Buch und 1 bp",
        Betrieb: "12 $ je Jahr und Konto",
        Forschung: "Wochenkosten gleichmäßig auf zwölf Konten",
        Referenz: "Kursänderung ab Quellpreis bis zum simulierten Ausstieg",
        Prüfung: "Tagesvorzeichen · zweiseitig · Bonferroni × 60",
        Unterbrechungen: d.interruptions,
        Protokoll: d.sha,
      }}
    />
  );
  const sources = (
    <section>
      <h2>Datenquellen</h2>
      <Facts
        obj={{
          "Hyperliquid · Trades": date(d.sources.trades),
          "Trader-Stream": date(d.sources.users),
          "Letztes Profil": date(d.sources.profile),
          "Bybit EU": date(d.sources.spot),
          "Frische Bücher": d.coins.join(" · ") || "—",
          "GMX · Arbitrum": date(d.sources.gmx),
          Discovery: date(d.sources.context),
          "dYdX · MegaVault": date(d.sources.dydx),
          "Vault Equity": cash(Number(d.vault?.equity)),
          Fehler: d.errors,
        }}
      />
    </section>
  );
  const hidden = (
    <section className="empty">Blindtest bis {date(d.unlock)}</section>
  );
  const delayPicker = (
    <select
      aria-label="Verzögerung"
      value={delay}
      onChange={(e) => lag(+e.target.value)}
    >
      {d.delays.map((n, i) => (
        <option key={i} value={i}>
          {n} s
        </option>
      ))}
    </select>
  );
  const comparison = (
    <Grid
      title="Paper-Vergleich · 1 s"
      info={settings}
      limit={12}
      labels="Strategie|Signale|Paare|Netto|Kontrolle|Ø Vorteil|Lücken"
      rows={rowsOf(rows, (r) => {
        const x = r.delays[0];
        return [
          r.name,
          r.count,
          x.n,
          label(x.book.balance - 100),
          label(x.control.balance - 100),
          label(x.edge),
          x.book.missing + x.control.missing,
        ];
      })}
    />
  );
  return (
    <>
      <div className="profit-head smart">
        <Tabs
          items={[
            "Übersicht",
            "Trader",
            "Profil",
            "Live-Feed",
            "Konsens",
            "Whales",
            "Kopierbarkeit",
            "Strategien",
            "Forschung",
          ]}
          value={tab}
          set={set}
        />
        <select
          aria-label="Stichprobe"
          value={period.name}
          onChange={(e) => show(e.target.value)}
        >
          {d.periods.map((p) => (
            <option key={p.name}>{p.name}</option>
          ))}
        </select>
      </div>
      <Metrics
        items={[
          ["Adressen", num(d.wallets, 0), Wallet],
          ["Profile", d.profiles, Layers],
          ["Qualifiziert", d.ranked, Target],
          [
            d.sealed ? "Blindtest bis" : "Quellen",
            d.sealed
              ? date(d.unlock)
              : d.gap
                ? "Datenlücke"
                : d.coins.length + " / 8 Bücher",
            Radio,
          ],
        ]}
      />
      {tab === "Übersicht" && (
        <>
          <Metrics
            items={[
              ["Paper-Kapital", cash(1200)],
              ["Abschlüsse", closed],
              ["Forschung", cash(api, 4)],
              ["Realisiert nach Kosten", net == null ? "Offen" : label(net)],
            ]}
          />
          {comparison}
          {!!d.open?.length && period === d.periods.at(-1) && (
            <Grid
              title="Offene Positionen · 1 s"
              labels="Strategie|Konto|Markt|Einstieg|Menge|Zeit"
              rows={rowsOf(d.open, (x) => [
                rows[x.i].name,
                x.leg ? "Kontrolle" : "Signal",
                x.coin,
                cash(x.price, 5),
                num(x.qty, 6),
                clock(x.entry),
              ])}
            />
          )}
          <Grid
            title="Letzte Signale"
            labels="Strategie|Markt|Quelle|Preis|Kontrollmarkt|Zeit"
            rows={rowsOf(period.recent, (r) => [
              rows[r.i].name,
              r.source.coin,
              who(r.source.id),
              cash(r.source.price, 4),
              r.control.coin,
              date(r.t),
            ])}
          />
          {sources}
        </>
      )}
      {tab === "Trader" &&
        (d.sealed ? (
          hidden
        ) : (
          <Grid
            title="Trader-Ranking"
            tools={
              <select
                aria-label="Traderfilter"
                value={filter}
                onChange={(e) => narrow(e.target.value)}
              >
                {["Alle", "Rangliste", "Plus", "Minus", "Beobachtung"].map(
                  (k) => (
                    <option key={k}>{k}</option>
                  ),
                )}
              </select>
            }
            labels="Profil|Rang|Score|7 d|30 d|DD¹|Fills · Tage|Status"
            info={
              <Facts
                obj={{
                  "DD¹":
                    "Größter Rückgang der Tages-PnL relativ zum medianen Kontowert",
                  Zeiträume: "Stichproben · Perpetuals in USD",
                  Auswahl:
                    "Bis zu 100 Profile · ähnliche Verläufe zusammengefasst",
                }}
              />
            }
            rows={list.map((r) => ({
              raw: r,
              order: [
                r.id,
                r.rank,
                r.score,
                r.periods["7"],
                r.periods["30"],
                r.dd,
                r.span,
                r.grade,
              ],
              cells: [
                <span
                  className="smart-link"
                  onClick={(e) => {
                    e.stopPropagation();
                    see(r);
                  }}
                >
                  {who(r.id)}
                </span>,
                r.rank || "—",
                num(r.score, 1),
                label(r.periods["7"], 2),
                label(r.periods["30"], 2),
                pct(r.dd),
                num(r.span, 1),
                r.grade,
              ],
              extra: <Button onClick={() => see(r)}>Profil ansehen</Button>,
            }))}
          />
        ))}
      {tab === "Profil" &&
        (d.sealed ? (
          hidden
        ) : !trader ? (
          <section className="empty">Erstes Profil ausstehend</section>
        ) : (
          <>
            <section>
              <div className="head">
                <h2>Kontowert · USD</h2>
                <select
                  aria-label="Trader"
                  value={trader.id}
                  onChange={(e) => pick(e.target.value)}
                >
                  {d.traders.map((r) => (
                    <option key={r.id} value={r.id}>
                      {who(r.id)}
                    </option>
                  ))}
                </select>
              </div>
              {trader.series.length > 1 && (
                <Chart
                  identity={"wallet" + trader.id}
                  lines={[{ points: points(trader.series, (r) => r[1]) }]}
                />
              )}
              <Facts
                obj={{
                  Score: trader.score,
                  Stand: date(trader.stamp),
                  Kapital: cash(trader.capital),
                  "Hebel effektiv": num(trader.leverage),
                  "Haltedauer · h": num(trader.hold),
                  "DD-Schätzung": pct(trader.dd),
                  "Profit Factor": num(trader.factor),
                  "Ø Gewinn / Ø Verlust": num(trader.ratio),
                  Liquidationen: trader.liquidations,
                  Nachkäufe: trader.adds,
                  "Davon im Verlust": trader.lossAdds,
                  "Historie begrenzt": trader.limited,
                  "Fill-Spanne · Tage": num(trader.span, 2),
                  "Brutto · Stichprobe": cash(trader.gross),
                  Gebühren: cash(trader.fees),
                  Funding: cash(trader.funding),
                  "Netto · Stichprobe": cash(trader.net),
                  Einzahlungen: cash(trader.deposits),
                  Auszahlungen: cash(trader.withdrawals),
                  Buchungen: trader.transfers,
                }}
              />
            </section>
            <Metrics
              items={[7, 30, 90, 180].map((k) => [
                "PnL ≈ " + k + " d",
                label(trader.periods[k], 2),
              ])}
            />
            <Grid
              title={"Positionen · " + date(trader.asof)}
              labels="Markt|Menge|Einstieg|Hebel|Margin|Offen|Liquidation"
              rows={rowsOf(trader.positions, (x) => [
                x.coin,
                num(x.size, 5),
                cash(x.price, 4),
                x.leverage,
                cash(x.margin),
                label(x.unreal, 2),
                cash(x.liquidation, 4),
              ])}
            />
            <Grid
              title="Ausführungen"
              labels="Markt|Aktion|Menge|Preis|Brutto|Gebühr|Zeit"
              rows={rowsOf(trader.recent, (x) => [
                x.coin,
                x.side,
                num(x.size, 5),
                cash(x.price, 4),
                label(x.pnl),
                cash(x.fee, 4),
                date(x.t),
              ])}
            />
            <section>
              <h2>Bewertung</h2>
              <Facts
                obj={Object.fromEntries(
                  [
                    "Risikoadjustiert / 20",
                    "Drawdown / 20",
                    "Kopierbarkeit / 20",
                    "Stabilität / 15",
                    "Risiko / 10",
                    "Datenqualität / 10",
                    "Gebühren / 5",
                  ].map((k, i) => [k, num(trader.parts[i], 1)]),
                )}
              />
            </section>
          </>
        ))}
      {(tab === "Live-Feed" || tab === "Whales") &&
        (d.sealed ? (
          hidden
        ) : (
          <Grid
            title={
              tab === "Whales"
                ? "Transaktionen ab 100.000 $"
                : "Bestätigte Positionsänderungen"
            }
            labels="Markt|Profil|Aktion|Volumen|Preis|Zeit"
            rows={rowsOf(tab === "Whales" ? d.whales : d.events, (x) => [
              x.coin,
              who(x.id),
              x.action || x.side,
              cash(x.usd, 0),
              cash(x.price, 4),
              clock(x.time),
            ])}
          />
        ))}
      {tab === "Konsens" && (
        <Grid
          title="Long-Positionen"
          labels="Markt|Top 5|Top 10|Top 50|GMX · Netto 5 min"
          rows={rowsOf(d.votes, (x) => [
            x.coin,
            ...x.votes.map((v, i) => {
              const n = [5, 10, 50][i];
              return d.ranked < n ? (
                "—"
              ) : (
                <span className="smart-vote">
                  <progress value={v} max={n} />
                  {v} / {n}
                </span>
              );
            }),
            label(x.gmx, 0),
          ])}
        />
      )}
      {tab === "Kopierbarkeit" && (
        <>
          <Grid
            title="Ø Vorteil je Paar · USD"
            info={settings}
            labels="Strategie|1 s|5 s|15 s|60 s|300 s"
            limit={12}
            rows={rowsOf(rows, (r) => [
              r.name,
              ...r.delays.map((x) => label(x.edge, 5)),
            ])}
          />
          <Grid
            title="Verzögerung"
            tools={delayPicker}
            labels="Strategie|Paare|Ø ab Quelle|Ø Preisabweichung|Referenz|Tage|p korr."
            limit={12}
            rows={rowsOf(rows, (r) => {
              const x = r.delays[delay];
              return [
                r.name,
                x.n,
                x.lag == null ? "—" : num(x.lag / 1000, 2) + " s",
                pct(x.basis, 3),
                pct(x.ref, 3),
                x.days,
                num(x.p, 5),
              ];
            })}
          />
        </>
      )}
      {tab === "Strategien" && (
        <>
          {comparison}
          <Grid
            title="Hauptkonten"
            labels="Strategie|Trades|Brutto|Gebühren|Slippage|Betrieb|Stand|DD"
            limit={12}
            rows={rowsOf(rows, (r) => {
              const b = r.delays[0].book;
              return [
                r.name,
                b.closed,
                cash(b.gross, 4),
                cash(b.fees, 4),
                cash(b.slip, 4),
                cash(b.ops, 4),
                cash(b.balance, 4),
                pct(b.dd),
              ];
            })}
          />
          <Grid
            title="Kontrollkonten"
            labels="Strategie|Trades|Brutto|Gebühren|Slippage|Betrieb|Stand|DD"
            limit={12}
            rows={rowsOf(rows, (r) => {
              const b = r.delays[0].control;
              return [
                r.name,
                b.closed,
                cash(b.gross, 4),
                cash(b.fees, 4),
                cash(b.slip, 4),
                cash(b.ops, 4),
                cash(b.balance, 4),
                pct(b.dd),
              ];
            })}
          />
          <Grid
            title="30-Tage-Ziel · 6,18 %"
            labels="Strategie|Laufzeit|Netto inkl. Forschung|Rendite|Differenz"
            limit={12}
            rows={rowsOf(rows, (r) => {
              const b = r.delays[0].book,
                v =
                  api == null || b.missing ? null : b.balance - 100 - api / 12;
              return [
                r.name,
                num((period.end - period.start) / 86400000, 2) + " d",
                label(v),
                v == null ? "—" : pct(v / 100, 3),
                v == null || period.name === "Gesamt" ? "—" : cash(v - 6.18, 3),
              ];
            })}
          />
        </>
      )}
      {tab === "Forschung" && (
        <>
          <section>
            <h2>Versuchsplan</h2>
            {settings}
          </section>
          <Grid
            title="Hypothesen"
            labels="Strategie|Auslöser|Signale"
            limit={12}
            rows={rowsOf(rows, (r) => [
              r.name,
              <span style={{ whiteSpace: "normal" }}>{r.rule}</span>,
              r.count,
            ])}
          />
          <section>
            <h2>Wochenprüfung</h2>
            <Facts
              obj={{
                Beginn: date(d.start + 86400000),
                Ende: date(d.cut),
                Prüfungen: d.reviews.length,
                "Budget frei": eur(budget?.remaining),
                "Grenze inkl. Reservierungen": "4,50 €",
              }}
            />
          </section>
          {d.reviews.map((v) => (
            <section key={v.stamp}>
              <div className="head">
                <h2>{v.receipt?.result?.title || "Prüfung"}</h2>
                <span>
                  {date(v.stamp)} · {eur(v.receipt?.charged, 4)}
                </span>
              </div>
              <p>
                {v.receipt?.result?.analysis ||
                  v.receipt?.status ||
                  "Ausstehend"}
              </p>
              <details>
                <summary>Prüfauftrag</summary>
                {v.question}
              </details>
            </section>
          ))}
          {sources}
        </>
      )}
    </>
  );
}

function Validation({ view, title }) {
  const [study, setStudy] = useState<any>(null);
  const [failed, fail] = useState(false);
  const [period, choose] = useState("archive");
  useEffect(() => {
    const controller = new AbortController();
    let timer;
    async function poll() {
      try {
        const res = await fetch("/p22/data", {
          cache: "no-store",
          signal: controller.signal,
        });
        if (res.redirected) return location.replace("/login");
        if (!res.ok) throw Error();
        setStudy(await res.json());
        fail(false);
      } catch {
        if (!controller.signal.aborted) fail(true);
      }
      if (!controller.signal.aborted) timer = setTimeout(poll, 30000);
    }
    poll();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, []);
  if (!study)
    return (
      <section>
        {failed
          ? "Validierung nicht erreichbar · erneuter Abruf in 30 Sekunden"
          : "Lade Validierung …"}
      </section>
    );
  const d = study,
    a = d[period],
    check = d.comparison;
  const periods = !["coverage", "walk", "wallets", "plan", "forward"].includes(
    view,
  );
  const mismatch = check?.different || check?.checks.some((r) => r.different);
  return (
    <>
      <section>
        <div className="head">
          <h2>{title}</h2>
          {periods && (
            <select
              aria-label="Validierungszeitraum"
              value={period}
              onChange={(e) => choose(e.target.value)}
            >
              <option value="archive">
                Archivjahr · {d.archive?.days ?? 0} / 365 Tage
              </option>
              <option value="extra">
                Zusatztest · {d.extra?.days ?? 0} / 27 Tage
              </option>
            </select>
          )}
        </div>
        <Facts
          obj={{
            Quelle: "Hyperliquid · separate Paper-Konten",
            Stand: date(d.stamp),
            Import: d.days + " / 392 Tage",
            Signale: periods ? a?.signals : undefined,
            Bestätigt: periods ? a?.confirmed : undefined,
          }}
        />
        <progress max={392} value={d.days} />
        {failed && (
          <p className="down">
            Aktualisierung fehlgeschlagen. Letzter empfangener Stand.
          </p>
        )}
        {d.error && <p className="down">{d.error}</p>}
        {mismatch ? (
          <p className="down">
            Abweichung bei Quellen oder Kontrollkurven. Details unter
            Marktphasen → Protokoll.
          </p>
        ) : null}
        {periods &&
          (!a ? (
            <p>Für diesen Zeitraum liegen noch keine Daten vor.</p>
          ) : (
            <p>
              Zwischenstand ohne Rangfolge. Offene Positionen werden zum letzten
              verfügbaren Kurs bewertet.
            </p>
          ))}
      </section>
      {(!periods || a) && (
        <ValidationTables key={period} d={d} a={a} view={view} />
      )}
    </>
  );
}

function ValidationTables({ d, a, view }) {
  const check = d.comparison,
    f = d.forward;
  const base = "Bestätigung 2×",
    flex = "Flexibel";
  const results = (title, rows) =>
    replayTable(
      title,
      "Regel|Verlauf|Netto|Monat geom.|Max. DD|Abschlüsse|Offen|Reduziert|Datenvorfälle",
      rows,
      (r) => [
        r.rule,
        <Spark values={r.series} />,
        pct(r.net),
        pct(r.monthly),
        pct(r.dd),
        r.trades,
        r.open,
        r.scaled,
        r.gaps,
      ],
    );
  const selected = (names) => a.rows.filter((r) => names.includes(r.rule));
  const groups = (title, items) =>
    replayTable(
      title,
      "Gruppe|Abschlüsse|Gewinner|Netto vor Betrieb",
      items,
      (r) => [r.name, r.trades, r.wins, cash(r.net)],
    );
  const analysis = a?.analysis[flex];
  const day = (ms) => replayUtc(ms).slice(0, 10);
  if (view === "coverage")
    return (
      <>
        {d.days > 0 &&
          replayTable(
            "Archiv · Minuten je Coin",
            "Coin|Andere Märkte aktiv|Gesamtes Archiv ohne Fills|Volumen null",
            entries(d.coverage),
            (r) => [r.name, r.other, r.silent, r.zero],
          )}
        <section>
          Geprüft werden sämtliche Märkte der jeweiligen Originaldatei. Eine
          Minute ohne Fill belegt keinen Handelsstillstand. Märkte mit fehlenden
          Beobachtungen bleiben ungeklärt. Es werden keine Preise ergänzt.
        </section>
      </>
    );
  if (view === "walk") {
    const tests = d.blocks.filter((b) => b.train);
    const valid = tests.filter((b) => b.train.rule);
    const chosen = (b) => b.daily.find((x) => x.rule === b.train.rule);
    return (
      <>
        <section>
          <Facts
            obj={{
              "30-Tage-Blöcke": d.blocks.length + " / 11",
              Prüffenster: tests.length + " / 9",
              "Mit Regel": valid.length,
              Positiv: valid.length
                ? valid.filter((b) => chosen(b).net > 0).length
                : "—",
              Auswahl:
                "Nach 30 Tagen Vorlauf zählen jeweils die letzten zwei vollständigen Blöcke. Rendite beider Blöcke abzüglich des größeren Drawdowns. Je Test 100 USD Startkapital.",
            }}
          />
        </section>
        {replayTable(
          "Nur nachfolgende Zeiträume · UTC",
          "Training ab|Test ab|Regel|Test netto|Flexibel|Max. DD|Trades|Vorfälle",
          tests,
          (b) => {
            const r = chosen(b);
            return [
              day(b.train.start),
              day(b.start),
              b.train.rule ?? "Keine Abschlüsse",
              pct(r?.net),
              pct(b.daily.find((x) => x.rule === flex)?.net),
              pct(r?.dd),
              r?.trades ?? "—",
              r?.gaps ?? "—",
            ];
          },
        )}
      </>
    );
  }
  if (view === "wallets")
    return (
      <>
        {replayTable(
          "Gleicher Start und Hebel · je 30 Tage",
          "Start UTC|Wallets fix|Täglich netto|Fix netto|DD täglich|DD fix|Abschlüsse täglich / fix|Vorfälle täglich / fix",
          d.blocks,
          (b) => {
            const daily = b.daily.find((x) => x.rule === flex),
              fixed = b.fixed.find((x) => x.rule === flex);
            return [
              day(b.start),
              b.wallets,
              pct(daily.net),
              pct(fixed.net),
              pct(daily.dd),
              pct(fixed.dd),
              daily.trades + " / " + fixed.trades,
              daily.gaps + " / " + fixed.gaps,
            ];
          },
        )}
        <section>
          Ab Tag 31 startet alle 30 Tage ein neues Kontopaar. Die feste Gruppe
          behält ihre Wallets vom ersten Tag. Die tägliche Auswahl basiert
          ausschließlich auf vorherigen Tagen.
        </section>
      </>
    );
  if (view === "plan")
    return (
      <>
        <section>
          <a className="smart-link" href="/p22/export" download="p22.json">
            Prüfplan, Tagesquellen und Journale · JSON ↓
          </a>
          <Facts
            obj={{
              Protokoll: d.protocol.sha.slice(0, 16),
              Archiv: d.protocol.plan.source.slice(0, 16),
              "Geprüfte Fill-Zeilen": num(d.fills, 0),
              "Abgeglichene Tagesquellen": check?.days ?? "Ausstehend",
              "Abweichungen der Tagesquellen": check?.different,
              Regeln:
                "5 Minuten Bestätigung · 50 % Kapital · 5 % Trailing · bis 7 Tage · Folgeminute",
              Prüfziel:
                "6,18 % geometrisch pro Monat bei unter 20 % Drawdown. Keine automatische Freigabe.",
              Datenvorfälle:
                "Fehlende Bestätigung, Lücken bei offenen Positionen und betroffene Einstiegsminuten. Die Gruppen können sich überschneiden.",
              Kosten:
                "0,045 % Gebühr und ab 0,04 % Slippage pro Seite, Funding und 12 USD pro Jahr. Ergebnisse unter 30 Tagen ohne Monatswert.",
            }}
          />
        </section>
        {replayTable(
          "Tagesstände gegen bestehende Nachrechnung",
          "Zeitraum|Regel|Geprüfte Tage|Abweichungen",
          check?.checks,
          (x) => [
            x.period === "archive" ? "Archiv" : "Zusatztest",
            x.rule,
            x.days,
            x.different,
          ],
        )}
      </>
    );
  if (view === "forward")
    return (
      <>
        <section>
          <Facts
            obj={{
              Status: f?.result
                ? "Abgeschlossen"
                : f
                  ? "Versiegelt"
                  : "Start nach 365 Archivtagen und 27 Zusatztagen zum nächsten UTC-Tageswechsel",
              Start: date(f?.start),
              Ende: date(f?.end),
              Tage: (f?.days ?? 0) + " / 30",
              "Beobachtete Wallets": f?.pool,
              "Feste Kontrolle": f?.fixed,
              Prüfsumme: f?.hash?.slice(0, 16),
              Auswahl:
                "Tägliche Neubewertung innerhalb eines vorab festgelegten Pools von bis zu 24 Wallets. Nur verfügbare Vortage der letzten 30 Tage zählen. Keine nachträgliche Ergänzung der Zeit zwischen Archiv und Test.",
              Daten:
                "Öffentliche Fills in 15-Minuten-Fenstern, Minutenkerzen und Funding. Ergebnisse erst nach Testende.",
            }}
          />
          <progress max={30} value={f?.days ?? 0} />
        </section>
        {f?.result && (
          <>
            {results("Tägliche Auswahl", f.result.rows)}
            {results("Feste Auswahl", f.control.rows)}
          </>
        )}
      </>
    );

  if (view === "concentration") {
    const panels = [
      { name: "Flexibel", value: analysis },
      { name: "Wallet-Limit", value: a.analysis["Wallet-Limit"] },
      { name: base, value: a.analysis[base] },
    ];
    if (check && a === d.archive)
      panels.push({
        name: "Bestandslauf 2× · " + check.archiveDays + " Tage",
        value: check.analysis,
      });
    return (
      <>
        {replayTable(
          "Geschlossene Trades vor Betrieb",
          "Konto|Netto|Zwei größte Gewinne|Anteil an Gewinnen|Restbetrag",
          panels.filter((x) => x.value.groups.wallet?.length),
          (x) => [
            x.name,
            cash(x.value.net),
            cash(x.value.top),
            pct(x.value.share),
            cash(x.value.remaining),
          ],
        )}
        {replayTable(
          "Größte Gewinne · Flexibel",
          "Tag UTC|Coin|Richtung|Wallet|Netto",
          analysis.winners,
          (r) => [
            day(r.end * 60000),
            r.coin,
            r.side,
            r.wallet.slice(0, 8),
            cash(r.net),
          ],
        )}
        <section>
          Der Anteil bezieht sich auf die Summe der positiven Trades. Der
          Restbetrag ist eine Aufschlüsselung des Ergebnisses. Spätere
          Positionen bleiben dabei unverändert.
        </section>
      </>
    );
  }
  if (view === "cap")
    return (
      <>
        {results(
          "Folgeeinstieg derselben Wallet innerhalb von 30 Tagen · halbe Größe",
          selected([flex, "Wallet-Limit"]),
        )}
        {groups(
          "Beiträge mit Wallet-Limit",
          a.analysis["Wallet-Limit"].groups.wallet,
        )}
        {groups("Beiträge ohne Limit · Flexibel", analysis.groups.wallet)}
      </>
    );
  if (view === "phase")
    return (
      <>
        {groups("BTC-Phase bei Einstieg · Flexibel", analysis.groups.phase)}
        {groups("Richtung · Flexibel", analysis.groups.side)}
        {results(
          "Separate Konten nach Richtung",
          selected([flex, "Nur Long", "Nur Short"]),
        )}
        <section>
          Der Trend vergleicht den letzten abgeschlossenen BTC-Tag mit dem Stand
          sieben Tage zuvor. Ab 5 % Tagesbewegung, bei Gleichstand oder zu
          kurzer Historie gilt die neutrale Stufe.
        </section>
      </>
    );
  if (view === "coin")
    return (
      <>
        {groups("Coin-Beiträge · Flexibel", analysis.groups.coin)}
        {results(
          "Je Coin ein vollständiger Lauf ohne diesen Markt",
          a.rows.filter((r) => r.rule === flex || r.rule.startsWith("Ohne ")),
        )}
        <section>
          Nach einem ausgelassenen Signal können andere Einstiege folgen. Der
          BTC-Trend dient allen Konten als Marktindikator.
        </section>
      </>
    );
  if (view === "cash")
    return (
      <>
        {results(
          "Flexibel mit und ohne 50 USD Reserve",
          selected([flex, "50 % Cash"]),
        )}
        <section>
          50 USD bleiben unverzinst. Nur das zweite Teilkonto handelt. Rendite
          und Drawdown beziehen sich auf das Gesamtvermögen. Betriebskosten
          fallen einmal an.
        </section>
      </>
    );
  if (view === "brake")
    return (
      <>
        {results(
          "Reduzierte Einstiege nach Verlusten",
          selected([flex, "DD-Bremse"]),
        )}
        <section>
          Ab 10 % Rückgang vom bisherigen Höchststand halbiert sich die Größe
          neuer Positionen. Ab 15 % gilt ein Viertel. Bestehende Positionen
          behalten ihre Größe.
        </section>
      </>
    );
  return (
    <>
      {results(
        "Bestätigte Einstiege · je 100 USD Startkapital",
        selected([base, flex, "Wallet-Limit", "DD-Bremse", "50 % Cash"]),
      )}
      <section>
        Flexibel nutzt 2× beim ersten bestätigten Signal in BTC-Trendrichtung,
        sonst 1×. Die Spalte „Reduziert“ zählt zusätzliche Kürzungen durch
        Wallet-Limit oder Drawdown.
      </section>
    </>
  );
}

function Backtesting({ live }) {
  const [d, show] = useState<any>(null),
    [tab, set] = useState("Übersicht"),
    [key, pick] = useState(""),
    [delay, lag] = useState(1),
    [failed, fail] = useState(false);
  useEffect(() => {
    let stopped = false,
      timer;
    async function poll() {
      try {
        const res = await fetch("/backtest", { cache: "no-store" });
        if (res.redirected) {
          location.replace("/login");
          return;
        }
        if (!res.ok) throw Error();
        const payload = await res.json();
        if (!stopped) {
          show(payload);
          fail(false);
        }
      } catch {
        if (!stopped) fail(true);
      }
      if (!stopped) timer = setTimeout(poll, 30000);
    }
    poll();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, []);
  if (!d)
    return (
      <section className="empty">
        {failed ? "Dienst nicht erreichbar" : "Archiv wird geladen"}
      </section>
    );
  const w = d.wallet || {},
    last = w.latest || {},
    job = d.importing || {},
    all = d.results?.rows || [],
    name = (r) => r.venue + " · " + r.name,
    base = all.filter((r) => r.case === "Taker 6 h"),
    r = base.find((v) => name(v) === key) || base[0],
    cases = all.filter((v) => r && name(v) === name(r)),
    smart = (w.rows || []).filter((v) => v.delay === delay),
    quality = [
      "EU",
      "Linear",
      "Funding",
      "Open Interest",
      "Long/Short",
    ].flatMap(
      (k) => d[k]?.quality || (job.kind === k ? job.quality || [] : []),
    ),
    utc = (t) => (t ? new Date(t).toISOString().slice(0, 10) : "—"),
    missing = <section className="empty">Import läuft</section>,
    progress = (
      <section>
        <h2>Historische Daten</h2>
        <Facts
          obj={{
            Marktdaten:
              d.marketJob?.error ||
              [job.kind, job.coin, utc(job.at)].filter(Boolean).join(" · "),
            Wallets: d.walletJob?.error || w.status || "Start",
            "Nächste Etappe": (w.stage || 7) + " Tage",
            "Letzter Tag": utc(last.day),
            Laufzeit: num(last.seconds, 0) + " s",
            "Fills · 8 Märkte": num(w.fills, 0),
            "Fehlende Minuten": num(w.gaps, 0),
            "GMX · letzter Tag": num(last.gmx, 0),
            "Speicher · GiB": num(d.disk?.used / 2 ** 30) + " / 12",
            "Frei · GiB": num(d.disk?.free / 2 ** 30),
          }}
        />
        <progress aria-label="Wallet-Archiv" max={365} value={w.days || 0} />
      </section>
    ),
    details = (
      <Facts
        obj={{
          Kapital: "100 $ · bis 50 % des Restkapitals · 1×",
          Stichprobe: "8 feste Coins · Überlebensbias möglich",
          Zeitachse: "50 % Entwicklung · 25 % Validierung · 25 % Hold-out",
          Varianten: "105 Marktversuche + 60 Wallet-Versuche",
          Ziel: "6,18 % netto · rollierende 30 Tage ab 100 $",
          Betrieb: "12 $ pro Jahr je Konto · keine externen Analysen",
          EU: "10 bp je Seite · Maker und Taker",
          Linear: "5,5 bp Taker · 2 bp Maker · Funding",
          "Spread und Slippage": "3–13 bp je Taker-Seite · modelliert",
          Zeitpunkt:
            "Eine volle Stunde Abstand nach Signal · Ende vor UTC-Tageswechsel",
          Maker:
            "5 bp unter letztem Schluss · Durchhandel in erster Stunde · kein Orderbuch",
          Liquidität: "50.000 $ Signalumsatz · Stress 500.000 $",
          Statistik: "t ≈ Sharpe × √Jahre · ohne Korrektur für Mehrfachtests",
          Grenze:
            "Tageswerte · kein Intraday-Drawdown · keine Freigabe für Echtgeld",
        }}
      />
    ),
    curve = r && (
      <section>
        <h2>{name(r)} · Netto / Brutto gestrichelt · $</h2>
        <Chart
          identity={name(r)}
          lines={[
            { points: points(r.curve, (v) => 100 + 100 * v[2]) },
            {
              points: points(r.curve, (v) => 100 + 100 * v[1]),
              color: "#a1a1aa",
            },
          ]}
        />
      </section>
    ),
    score = (title, list) => (
      <Grid
        title={title}
        info={details}
        labels="Fenster|Tage|Trades|Brutto|Netto|Ø 30 T.|Max. DD|t"
        rows={rowsOf(list, ([label, x]) => [
          label,
          x.days,
          x.trades,
          signed(x.gross),
          signed(x.net),
          signed(x.monthly),
          pct(x.dd),
          num(x.t),
        ])}
      />
    ),
    chartData = [
      ...base.map((v) => [name(v), v.mc]),
      ...(w.rows || []).filter((v) => v.delay === 1).map((v) => [v.name, v.mc]),
    ].filter((v) => v[1]),
    paper = live?.periods?.at(-1)?.rows || [],
    tabs = [
      "Übersicht",
      "Data Center",
      "Replay",
      "Ranking",
      "Smart Money",
      "Monte Carlo",
      "Robustheit",
      "Ausführung",
      "Validierung",
      "Live-Vergleich",
    ];
  return (
    <>
      <div className="profit-head smart history">
        <Tabs items={tabs} value={tab} set={set} />
        {r &&
          [
            "Übersicht",
            "Replay",
            "Robustheit",
            "Ausführung",
            "Validierung",
            "Monte Carlo",
          ].includes(tab) && (
            <select
              aria-label="Marktstrategie"
              value={name(r)}
              onChange={(e) => pick(e.target.value)}
            >
              {base.map((v) => (
                <option key={name(v)}>{name(v)}</option>
              ))}
            </select>
          )}
        {tab === "Smart Money" && (
          <select
            aria-label="Verzögerung"
            value={delay}
            onChange={(e) => lag(+e.target.value)}
          >
            {[1, 5, 15, 60, 300].map((t) => (
              <option key={t} value={t}>
                {t} s
              </option>
            ))}
          </select>
        )}
      </div>
      {(failed || d.marketJob?.error || d.walletJob?.error) && (
        <section className="down">
          {failed
            ? "Verbindung unterbrochen"
            : "Import pausiert · automatischer Neustart"}{" "}
          · {date(Math.max(w.stamp || 0, job.stamp || 0))}
        </section>
      )}
      <Metrics
        items={[
          ["Marktvarianten", all.length + " / 105", Layers],
          ["Replay-Tage", (w.days || 0) + " / 365", Activity],
          ["Rangliste · Proxy", last.ranked ?? "—", Wallet],
          ["Ziel · 30 Tage", "6,18 %", Target],
        ]}
      />
      {tab === "Übersicht" && (
        <>
          {progress}
          {curve}
          {r &&
            score(name(r), [
              ["Gesamt", r.full],
              ["Hold-out", r.hold],
            ])}
        </>
      )}
      {tab === "Data Center" && (
        <>
          {progress}
          <Grid
            title="Abdeckung · UTC"
            labels="Quelle|Coin|Von|Bis|Zeilen|Lücken"
            rows={rowsOf(quality, (q) => [
              q.kind,
              q.coin,
              utc(q.first),
              utc(q.last),
              num(q.count, 0),
              q.gaps,
            ])}
          />
        </>
      )}
      {tab === "Data Center" && (
        <ReplayCheck
          title="Archivabdeckung und Liquidität"
          component={FillCoverage}
        />
      )}
      {tab === "Replay" &&
        (r ? (
          <>
            {curve}
            <Grid
              title="Kontoverlauf · USD"
              labels="UTC|Brutto|Netto|Kosten inkl. Funding"
              rows={rowsOf([...r.curve].reverse(), ([t, g, n]) => [
                utc(t),
                cash(100 + g * 100),
                cash(100 + n * 100),
                cash((g - n) * 100),
              ])}
            />
          </>
        ) : (
          missing
        ))}
      {tab === "Ranking" && (
        <Grid
          title="Basismodelle · nach Validierung"
          info={details}
          limit={15}
          labels="Strategie|Trades|Brutto|Netto|Validierung Ø 30 T.|Hold-out brutto|Hold-out netto|Hold-out Ø 30 T.|DD"
          rows={rowsOf(
            [...base].sort(
              (a, b) => b.validation.monthly - a.validation.monthly,
            ),
            (v) => [
              name(v),
              v.full.trades,
              signed(v.full.gross),
              signed(v.full.net),
              signed(v.validation.monthly),
              signed(v.hold.gross),
              signed(v.hold.net),
              signed(v.hold.monthly),
              pct(v.hold.dd),
            ],
          )}
        />
      )}
      {tab === "Smart Money" && (
        <>
          <Grid
            title={"Kopierbarkeit · " + (w.days || 0) + " Tage"}
            limit={12}
            labels="Signal|Paare|Verpasst|Brutto|Netto|Kontrolle|Differenz|Hold-out"
            rows={rowsOf(smart, (v) => [
              v.name,
              v.trades,
              v.miss,
              signed(v.gross),
              signed(v.net),
              signed(v.control),
              v.trades ? signed(v.net - v.control) : "—",
              signed(v.hold?.net),
            ])}
          />
          <section>
            <h2>Hyperliquid · Bybit EU</h2>
            <Facts
              obj={{
                "Profile · Vortage": last.profiles ?? "—",
                Rang: "30 Tage · ≥ 5 aktive Tage und ≥ 20 Fills · realisierter Gewinn nach Gebühren / √Fills",
                Näherung:
                  "Ohne Wallet-Funding und offene Gewinne · Haltedauer innerhalb eines Tages",
                Kontrolle: "Andere zufällige Kaufadresse · letzte Minute",
                Ausführung:
                  "50 % Restkapital · erste Minute nach Verzögerung · 60 min halten · 70 min Pause",
                Auflösung:
                  "1, 5 und 15 s können zusammenfallen · keine Tickdaten",
                Kosten:
                  "14 bp je Seite · 20 bp extra bei dünnem Ausstieg · 12 $ jährlich",
                Bedingung:
                  "≥ 500 USDC in 5 abgeschlossenen Minuten · paarweise",
                Archiv:
                  "Hydromancer Hyperliquid Reservoir · CC BY 4.0 · gefiltert und aggregiert",
              }}
            />
            <a
              className="smart-link"
              href="https://hydromancer.xyz"
              rel="noreferrer"
              target="_blank"
            >
              Hydromancer
            </a>{" "}
            ·{" "}
            <a
              className="smart-link"
              href="https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir"
              rel="noreferrer"
              target="_blank"
            >
              Reservoir
            </a>{" "}
            ·{" "}
            <a
              className="smart-link"
              href="https://creativecommons.org/licenses/by/4.0/"
              target="_blank"
              rel="noreferrer"
            >
              CC BY 4.0
            </a>
          </section>
          <Grid
            title="Letzte Paare · 1 s · vor Betrieb"
            labels="Zeit|Regel|Coin|Kontrolle|Netto|Zufall"
            rows={rowsOf([...(last.samples || [])].reverse(), (v) => [
              date(v[0]),
              ...v.slice(1, 4),
              signed(v[4]),
              signed(v[5]),
            ])}
          />
        </>
      )}
      {tab === "Monte Carlo" && (
        <>
          <Grid
            title="10.000 Pfade · 30 Tage"
            info={
              <Facts
                obj={{
                  Quelle: "Hold-out · ≥ 90 Tage und 30 Trades · 5-Tage-Blöcke",
                  Risiko: "Historische Häufigkeiten · keine Prognose",
                  Wallets: "Nach 365 Tagen · 1 s",
                }}
              />
            }
            labels="Strategie|Verlust|≤ −10 %|≥ 6,18 %|P05|Median|P95|DD P95"
            rows={rowsOf(chartData, ([v, m]) => [
              v,
              pct(m.loss),
              pct(m.tail),
              pct(m.goal),
              ...m.q.map((x) => signed(x)),
              pct(m.dd),
            ])}
          />
          {r?.mc ? (
            <Grid
              title={name(r)}
              labels="Rendite bis exklusiv|Pfade|Anteil"
              rows={rowsOf(r.mc.bins, (v, i) => [
                ["−10 %", "−5 %", "0 %", "3 %", "6,18 %", "10 %", "ab 10 %"][i],
                v,
                <span className="smart-vote">
                  <progress max={10000} value={v} />
                  {pct(v / 10000)}
                </span>,
              ])}
            />
          ) : (
            <section>
              Mindestens 90 Hold-out-Tage und 30 Trades erforderlich
            </section>
          )}
        </>
      )}
      {tab === "Robustheit" &&
        (r
          ? score(
              "Fortlaufende 90-Tage-Fenster",
              r.folds.map((x, i) => [utc(r.curve[i * 90][0]), x]),
            )
          : missing)}
      {tab === "Ausführung" && (
        <Grid
          title="Ausführung und Stress"
          info={details}
          labels="Szenario|Trades|Verpasst|Brutto|Netto|DD|Hold-out netto|Ø 30 T. im Hold-out"
          rows={rowsOf(cases, (v) => [
            v.case,
            v.full.trades,
            v.miss,
            signed(v.full.gross),
            signed(v.full.net),
            pct(v.full.dd),
            signed(v.hold.net),
            signed(v.hold.monthly),
          ])}
        />
      )}
      {tab === "Validierung" && (
        <>
          {r &&
            score("Chronologische Prüfung", [
              ["Entwicklung", r.train],
              ["Validierung", r.validation],
              ["Hold-out", r.hold],
              ["Gesamt", r.full],
            ])}
          <section>
            <h2>Versuchsplan</h2>
            {details}
          </section>
        </>
      )}
      {tab === "Live-Vergleich" && (
        <Grid
          title="Getrennte Zeiträume · 1 s"
          limit={12}
          labels="Strategie|Historische Paare|Replay nach Betrieb|Paper-Paare|Paper-Konto vor Forschung"
          rows={rowsOf(
            (w.rows || []).filter((v) => v.delay === 1),
            (v) => {
              const p = paper.find((q) => q.name === v.name)?.delays[0];
              return [
                v.name,
                v.trades,
                signed(v.net),
                p?.n ?? "—",
                signed(p?.book.balance / 100 - 1),
              ];
            },
          )}
        />
      )}
      {tab === "Data Center" && (
        <Validation view="coverage" title="Minuten ohne Ausführung" />
      )}
      {tab === "Validierung" && (
        <Validation
          view="walk"
          title="Walk-forward · 60 Tage Auswahl, 30 Tage Prüfung"
        />
      )}
    </>
  );
}

function CopyReplay() {
  const [d, show] = useState<any>(null),
    [tab, set] = useState("Übersicht"),
    [key, select] = useState("Full Copy"),
    [place, choose] = useState("Bybit EU"),
    [hold, period] = useState(0),
    [failed, fail] = useState(false);
  useEffect(() => {
    let stopped = false,
      timer;
    async function poll() {
      try {
        const res = await fetch("/mirror", { cache: "no-store" });
        if (res.redirected) {
          location.replace("/login");
          return;
        }
        if (!res.ok) throw Error();
        const payload = await res.json();
        if (!stopped) {
          show(payload);
          fail(false);
        }
      } catch {
        if (!stopped) fail(true);
      }
      if (!stopped) timer = setTimeout(poll, 30000);
    }
    poll();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, []);
  if (!d?.history)
    return (
      <section className="empty">
        {failed ? "Dienst nicht erreichbar" : d?.error || "Archiv wird geladen"}
      </section>
    );
  const h = d.history,
    f = d.forward,
    c = d.config,
    rows = h.rows,
    rules = [
      "Full Copy",
      "Proportional Copy",
      "Swing Copy",
      "Conviction Copy",
      "Profitable Exit",
      "Konsens",
    ],
    venues = ["Bybit EU", "Hyperliquid 1×", "Hyperliquid 2×", "Hyperliquid 3×"],
    venue = (x) =>
      x.venue === "Bybit EU" ? x.venue : x.venue + " " + x.lev + "×",
    label = (n) =>
      n === 0 ? "Synchron" : n >= 1440 ? n / 1440 + " T." : n / 60 + " h",
    holds = [0, 240, 720, 1440, 4320, 10080],
    same = (x) => x.rule === key && venue(x) === place && x.hold === hold,
    active = rows.find(same),
    stats = (x, v) => (x?.entries ? signed(v / 100) : "—"),
    utc = (t) => (t ? new Date(t).toISOString().slice(0, 10) : "—"),
    start = d.start,
    series = active.curve.map((v, i) => [start + i * 86400000, v]),
    summary = (title, list, fn) => (
      <Grid
        key={title}
        title={title}
        limit={8}
        labels="Modell|Einstiege|Offen|Brutto|Netto|Ø 30 T.|DD|≥ 6,18 %¹"
        info={
          <Facts
            obj={{
              "¹ Anteil": "Überlappende 30-Tage-Fenster · deskriptiv",
              Basis: "100 $ · Tagesendwerte · ohne Signal keine Renditewertung",
              Brutto: "Kursgewinn der ausgeführten Positionen vor Kosten",
            }}
          />
        }
        rows={rowsOf(list, (x) => [
          fn(x),
          x.entries,
          x.open ? "Ja" : "Nein",
          stats(x, x.gross),
          stats(x, x.net),
          x.entries ? signed(x.monthly) : "—",
          pct(x.dd),
          x.entries ? pct(x.goal, 1) : "—",
        ])}
      />
    ),
    selected = rows.filter((x) => x.hold === hold && venue(x) === place),
    chart = (
      <section>
        <h2>
          {key} · {place} · {label(hold)}
        </h2>
        {series.length >= 2 && (
          <Chart
            identity={[key, place, hold].join("/")}
            lines={[{ points: points(series, (v) => v[1]) }]}
          />
        )}
        <Facts
          obj={{
            Kontostand: cash(active.balance),
            Abgeschlossen: active.closed,
            Shorts: active.shorts,
            "Ø Haltedauer": active.closed
              ? num(active.duration / active.closed / 60, 1) + " h"
              : "—",
            Größenänderungen: active.resizes,
            "Margin-Stopps": active.forced,
            "Abgelehnte Kandidaten": active.miss,
          }}
        />
      </section>
    ),
    tabs = [
      "Übersicht",
      "Strategien",
      "Haltedauer",
      "Handelsplätze",
      "Kosten",
      "Ausstiege",
      "Blindtest",
      "Daten",
    ],
    fee = place === "Bybit EU" ? c.bybitTaker : c.hyperTaker;
  return (
    <>
      <div className="profit-head smart history">
        <Tabs items={tabs} value={tab} set={set} />
      </div>
      <div className="mirror-controls">
        <select
          aria-label="Kopierregel"
          value={key}
          onChange={(e) => select(e.target.value)}
        >
          {rules.map((n) => (
            <option key={n}>{n}</option>
          ))}
        </select>
        <select
          aria-label="Handelsplatz"
          value={place}
          onChange={(e) => choose(e.target.value)}
        >
          {venues.map((n) => (
            <option key={n}>{n}</option>
          ))}
        </select>
        <select
          aria-label="Haltedauer"
          value={hold}
          onChange={(e) => period(+e.target.value)}
        >
          {holds.map((n) => (
            <option value={n} key={n}>
              {label(n)}
            </option>
          ))}
        </select>
      </div>
      {(failed || d.error) && (
        <section className="down">
          {failed
            ? "Verbindung unterbrochen"
            : "Import pausiert · " + d.error + " · neuer Versuch in 3 min"}
        </section>
      )}
      <Metrics
        items={[
          ["Archiv · Tage", h.days + " / 365", Layers],
          ["Ausgewählte Wallets", h.ranked, Wallet],
          [
            "Modelle mit Einstieg",
            rows.filter((x) => x.entries).length + " / 144",
            Activity,
          ],
          ["Ziel · 30 Tage", "6,18 %", Target],
        ]}
      />
      {tab === "Übersicht" && (
        <>
          <section>
            <h2>
              {d.stage} · {utc(d.day)}
            </h2>
            <progress max={365} value={h.days} />
            <Facts
              obj={{
                "Geprüfte Fills": num(h.fills, 0),
                "Letzter Tag": h.seconds ? num(h.seconds, 0) + " s" : "—",
                Rangliste: "Ab fünf aktiven Vortagen",
                "Bestehende Tests": "Getrennte Konten",
              }}
            />
          </section>
          {chart}
        </>
      )}
      {tab === "Strategien" && (
        <>
          {summary(place + " · " + label(hold), selected, (x) => x.rule)}
          <section>
            <h2>Synchronisierte Ausstiege</h2>
            <Facts
              obj={{
                "Full Copy":
                  "Neu eröffnete Position bis zum Schließen oder Richtungswechsel",
                "Proportional Copy":
                  "Einstieg nach relativer Größe · Teilverkäufe und Aufstockungen bis zur Obergrenze",
                "Swing Copy": "Median beobachteter Haltedauern ab 4 h",
                "Conviction Copy":
                  "Minutenumsatz ≥ 3× typischer Einzel-Fill der Adresse",
                "Profitable Exit":
                  "Erster profitabler Abbau oder Ende der Position",
                Konsens:
                  "3 aktive Adressen in gleicher Richtung binnen 60 min · Ausstieg der auslösenden Adresse",
                "Feste Dauer":
                  "Eigener Ausstieg nach Zeit · keine Anpassung an die Quelle",
              }}
            />
          </section>
        </>
      )}
      {tab === "Haltedauer" &&
        summary(
          key + " · " + place,
          rows.filter((x) => x.rule === key && venue(x) === place),
          (x) => label(x.hold),
        )}
      {tab === "Handelsplätze" &&
        summary(
          key + " · " + label(hold),
          rows.filter((x) => x.rule === key && x.hold === hold),
          venue,
        )}
      {tab === "Kosten" && (
        <>
          <Grid
            title={place + " · " + label(hold)}
            labels="Modell|Ohne Kosten²|Gebühren|Slippage|Funding|Betrieb|Transfer|Netto"
            rows={rowsOf(selected, (x) => [
              x.rule,
              stats(x, x.free),
              cash(x.fees),
              cash(x.slip),
              cash(x.funding),
              cash(x.ops),
              cash(x.gas),
              stats(x, x.net),
            ])}
          />
          <section>
            <h2>Kostendeckung</h2>
            <Facts
              obj={{
                "Hin und zurück":
                  pct(((fee + c.slip) * 2) / 10000, 3) +
                  " vor Funding und Betrieb",
                "Dünner Markt":
                  "+20 bp bei weniger als 10× Umsatz in der Vorminute",
                "Bybit EU Maker / Taker":
                  pct(c.bybitMaker / 10000, 3) +
                  " / " +
                  pct(c.bybitTaker / 10000, 3),
                "Hyperliquid Maker / Taker":
                  pct(c.hyperMaker / 10000, 3) +
                  " / " +
                  pct(c.hyperTaker / 10000, 3),
                "Betrieb pro Jahr": cash(c.annual),
                "Transfer einmalig": cash(c.gas),
                "² Vergleich":
                  "Eigene Konten ohne Gebühren, Slippage, Funding und Betrieb · Größen können abweichen",
              }}
            />
          </section>
        </>
      )}
      {tab === "Ausstiege" && (
        <Grid
          title="Letzte Ausstiege · alle Modelle"
          labels="Zeit|Markt|Regel|Plan|Coin|Richtung|Dauer|Δ Konto"
          rows={rowsOf([...h.latest].reverse(), (x) => [
            date(x[0]),
            x[1] + " " + x[2] + "×",
            x[3],
            label(x[4]) + " · " + x[8],
            x[5],
            x[6] > 0 ? "Long" : "Short",
            x[7] + " min",
            cash(x[9]),
          ])}
        />
      )}
      {tab === "Blindtest" && (
        <>
          <section>
            <h2>
              {f?.result
                ? "Abgeschlossen"
                : f
                  ? "Ergebnisse gesperrt"
                  : "Nach dem Archivlauf"}
            </h2>
            <Facts
              obj={{
                Zeitraum: utc(f?.start) + " bis " + utc(f?.end) + " UTC",
                Tage: (f?.days || 0) + " / 30",
                "Feste Kohorte": f?.ranked ?? "—",
                Varianten: "144 + 144 kostenfreie Kontrollen",
                Protokoll: d.digest.slice(0, 16),
                "Historischer Vergleich":
                  "Letzte 92 Tage · eigene 100 $ · Zeitraum bereits bekannt",
                Freigabe: "Nur Simulation",
              }}
            />
          </section>
          {active.holdout &&
            summary(
              "Historische Schlussperiode · 92 Tage",
              selected.map((x) => x.holdout),
              (x) => x.rule,
            )}
          {f?.result &&
            summary(
              "Neue Daten · 30 Tage",
              f.result.rows.filter(
                (x) => x.hold === hold && venue(x) === place,
              ),
              (x) => x.rule,
            )}
        </>
      )}
      {tab === "Blindtest" && (
        <ReplayCheck
          title="Feste und täglich aktualisierte Wallets"
          component={WalletControls}
          periods={false}
        />
      )}
      {tab === "Daten" && (
        <section>
          <h2>Ausführung und Datenqualität</h2>
          <Facts
            obj={{
              Archiv: utc(start) + " bis " + utc(start + 364 * 86400000),
              Positionsminuten: num(h.events, 0),
              "Hyperliquid · fehlende Handelsminuten": num(h.gaps, 0),
              Quelle:
                "Hydromancer Hyperliquid Reservoir · aggregiert · CC BY 4.0",
              Universum: "BTC ETH SOL XRP DOGE ADA LINK BNB · feste Auswahl",
              Rangliste:
                "Top 50 · realisierter Gewinn nach Gebühren / √Fills · 30 Vortage · ≥ 5 aktive Tage und ≥ 20 Fills",
              Grenzen:
                "Keine vollständige Wallet-Equity · Haltedauer aus Intraday-Abschlüssen",
              Ausführung:
                "Taker · Folgekerze · zusammengefasste Minuten · Ausstieg beim nächsten Handel",
              Größe: "50 % je Konto × Hebel · eine Position",
              "Bybit EU": "USDC Spot · nur Long",
              Hyperliquid:
                "Perps · Long und Short · Funding stündlich mit letztem Handelspreis",
              Risiko:
                "Margin-Stopp bei 10 % Restdeckung am ungünstigsten Minutenkurs · Modellwert",
              "Live-Kontrolle":
                "Öffentliche Trades alle 15 min · Auswertung nach Tagesende",
              Stand: date(d.stamp),
            }}
          />
          <a
            className="smart-link"
            href="https://hydromancer.xyz"
            rel="noreferrer"
            target="_blank"
          >
            Hydromancer
          </a>{" "}
          ·{" "}
          <a
            className="smart-link"
            href="https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir"
            rel="noreferrer"
            target="_blank"
          >
            Reservoir
          </a>{" "}
          ·{" "}
          <a
            className="smart-link"
            href="https://creativecommons.org/licenses/by/4.0/"
            target="_blank"
            rel="noreferrer"
          >
            CC BY 4.0
          </a>
        </section>
      )}
      {tab === "Blindtest" && (
        <Validation
          view="wallets"
          title="Flexibler Hebel · tägliche und feste Auswahl"
        />
      )}
    </>
  );
}

function RiskLab() {
  const [d, show] = useState<any>(null),
    [tab, set] = useState("Übersicht"),
    [key, select] = useState("Risikogewichtet · 3×"),
    [place, choose] = useState("Tagesmodell"),
    [failed, fail] = useState(false);
  useEffect(() => {
    let stopped = false,
      timer;
    async function poll() {
      try {
        const res = await fetch("/risklab", { cache: "no-store" });
        if (res.redirected) {
          location.replace("/login");
          return;
        }
        if (!res.ok) throw Error();
        const payload = await res.json();
        if (!stopped) {
          show(payload);
          fail(false);
        }
      } catch {
        if (!stopped) fail(true);
      }
      if (!stopped) timer = setTimeout(poll, 30000);
    }
    poll();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, []);

  if (!d?.daily)
    return (
      <section className="empty">
        {failed ? "Dienst nicht erreichbar" : d?.error || "Analyse läuft"}
      </section>
    );
  const replay = d.replay,
    minute = place === "Minuten-Replay",
    group = minute ? replay : d.daily,
    list = group?.rows || [],
    ref = list.find((x) => x.mode === (minute ? "Referenz" : "7 Tage · 3×")),
    active = list.find((x) => x.mode === key) || ref,
    tabs = [
      "Übersicht",
      "Portfolios",
      "Monate",
      "Risiko",
      "Korrelation",
      "Stops",
      "Stresstest",
      "Trader",
      "Journal",
      "Prüfung",
    ],
    change = (t) => {
      set(t);
      if (["Stops", "Stresstest", "Trader", "Journal"].includes(t) && !minute) {
        choose("Minuten-Replay");
        select("Referenz");
      }
    },
    chart = (x, dd = false) => {
      let peak = 100;
      return points(
        x.series.map((v, i) => {
          peak = Math.max(v, peak);
          return [d.start + i * 86400000, dd ? 100 * (v / peak - 1) : v];
        }),
        (v) => v[1],
      );
    },
    labels = ["Synchron", "24 h", "7 Tage"],
    monte = list.filter((x) => x.mc),
    table = (title, rows) => (
      <Grid
        key={title + place}
        title={title}
        limit={16}
        labels="Variante|Netto|Monat eff.|DD Tag|DD Minute|t|Zielmonate"
        rows={rowsOf(rows, (x) => [
          x.mode,
          signed(x.net),
          signed(x.monthly),
          pct(x.dd),
          pct(x.minuteDD),
          num(x.t),
          x.goal,
        ])}
        info={
          <Facts
            obj={{
              Monat: "Geometrisch aus dem gesamten Zeitraum · ab 30 Tagen",
              Zielmonate: "Volle Kalendermonate ≥ 6,18 % · ohne Randmonate",
              Statistik: "t ≈ Sharpe × √Jahre · ohne Mehrfachtestkorrektur",
            }}
          />
        }
      />
    ),
    dd = (x) => x.minuteDD ?? x.dd,
    heat = (v) => (
      <span
        className="risk-cell"
        style={{
          backgroundColor:
            (v >= 0 ? "rgba(45,203,157," : "rgba(244,97,111,") +
            Math.min(0.6, 0.06 + Math.abs(v) * 1.5) +
            ")",
        }}
      >
        {pct(v, 1)}
      </span>
    );
  return (
    <>
      <div className="profit-head smart history">
        <Tabs items={tabs} value={tab} set={change} />
      </div>
      <div className="mirror-controls">
        <select
          aria-label="Datenbasis"
          value={place}
          onChange={(e) => {
            choose(e.target.value);
            select(
              e.target.value === "Tagesmodell"
                ? "Risikogewichtet · 3×"
                : "Referenz",
            );
            set("Übersicht");
          }}
        >
          <option>Tagesmodell</option>
          <option>Minuten-Replay</option>
        </select>
        <select
          aria-label="Risikomodell"
          value={active?.mode || ""}
          onChange={(e) => select(e.target.value)}
        >
          {list.map((x) => (
            <option key={x.mode}>{x.mode}</option>
          ))}
        </select>
      </div>
      {(failed || d.error) && (
        <section className="down">
          {failed
            ? "Verbindung unterbrochen"
            : "Wiederholung nach Importfehler · " + d.error}
        </section>
      )}
      {active && (
        <>
          <Metrics
            items={[
              ["Replay-Tage", (replay?.days || 0) + " / 365", Activity],
              ["Netto", pct(active.net), Wallet],
              ["Max. Rückgang", pct(dd(active)), TrendingDown],
              ["Monat effektiv", pct(active.monthly), Target],
            ]}
          />
          {tab === "Übersicht" && (
            <>
              <section>
                <h2>{active.mode} · USD</h2>
                {active.series.length > 1 && (
                  <Chart
                    identity={place + active.mode}
                    lines={[
                      { points: chart(active) },
                      { points: chart(ref), color: "#e5ad68" },
                    ]}
                  />
                )}
                <Facts
                  obj={{
                    Referenz: ref.mode + " · gestrichelt",
                    Datenbasis: place,
                    Minutenimport: d.stage,
                    "Verarbeitete Fills": num(replay?.fills, 0),
                    "Minuten ohne Handel": num(replay?.gaps, 0),
                    "Adaptiver Einsatz": pct(replay?.scale),
                    "Ziel pro Monat": "6,18 %",
                  }}
                />
                <progress max={365} value={replay?.days || 0} />
              </section>
              <section>
                <h2>Rückgang vom Höchststand · Tagesende in %</h2>
                {active.series.length > 1 && (
                  <Chart
                    identity={"dd" + place + active.mode}
                    lines={[
                      { points: chart(active, true) },
                      { points: chart(ref, true), color: "#e5ad68" },
                    ]}
                  />
                )}
              </section>
            </>
          )}
          {tab === "Portfolios" && table("Rendite und Risiko", list)}
          {tab === "Monate" && (
            <section>
              <h2>Monatsrenditen · UTC</h2>
              <div className="risk-months">
                {Object.entries(active.months).map(([m, v]) => (
                  <div key={m}>
                    {m}
                    {heat(v)}
                  </div>
                ))}
              </div>
              <p>Erster und letzter Monat anteilig</p>
            </section>
          )}
          {tab === "Risiko" &&
            (monte.length ? (
              <Grid
                title="10.000 Pfade · 365 Tage"
                limit={16}
                info={
                  <Facts
                    obj={{
                      Methode: "5-Tage-Blöcke · Tagesrenditen mit Zurücklegen",
                      Ziel: "6,18 % monatlich aufgezinst",
                      Grenze: "Historische Häufigkeiten · keine Prognose",
                    }}
                  />
                }
                labels="Variante|Verlust|DD > 25 %|Ziel erreicht|P05|Median|P95|DD P95"
                rows={rowsOf(monte, (x) => [
                  x.mode,
                  pct(x.mc.loss),
                  pct(x.mc.dd25),
                  pct(x.mc.goal),
                  ...x.mc.q.map((v) => signed(v)),
                  pct(x.mc.tail),
                ])}
              />
            ) : (
              <section>Monte Carlo nach 365 Replay-Tagen</section>
            ))}
          {tab === "Korrelation" && (
            <Grid
              title="Swing Copy · 3× · 365 Tage"
              labels="Ausstieg|Synchron|24 h|7 Tage"
              rows={rowsOf(d.daily.corr, (r, i) => [
                labels[i],
                ...r.map((v) => num(v, 3)),
              ])}
            />
          )}
          {tab === "Stops" && (
            <>
              {table(
                "Stop-Vergleich · Hyperliquid 3×",
                list.filter((x) =>
                  [
                    "Referenz",
                    "Fest",
                    "ATR",
                    "Trailing",
                    "Zeit",
                    "Portfoliostopp",
                  ].includes(x.mode),
                ),
              )}
              <section>
                <Facts
                  obj={{
                    Fest: "5 % Kursverlust",
                    ATR: "3 × mittlere True Range der letzten 60 Handelsminuten",
                    Trailing: "5 % Abstand · Anpassung nach Kerzenschluss",
                    Zeit: "3 statt 7 Tage",
                    Portfoliostopp:
                      "15 % Rückgang · Ausstieg beim nächsten Handel · 7 Tage Pause",
                    Referenz: "7 Tage · ohne zusätzlichen Stop",
                  }}
                />
              </section>
            </>
          )}
          {tab === "Stresstest" && (
            <Grid
              title="Geschlossene Trades · USD"
              limit={16}
              labels="Modell|Trades|Brutto|Kosten¹|Long²|Short²|Ohne Top 3 Trades³|Ohne Top 3 Trader³"
              info={
                <Facts
                  obj={{
                    "¹ Kosten": "Gebühren, Slippage und Funding",
                    "² Richtung": "Vor Betrieb",
                    "³ Sensitivität":
                      "Gebuchte Gewinne abgezogen, inklusive Betrieb · keine Neuskalierung",
                    Ausfall: "10 % deterministischer Signalausfall",
                    Verzug: "5 Minuten zusätzlich",
                  }}
                />
              }
              rows={rowsOf(list, (x) => [
                x.mode,
                x.closed,
                cash(x.gross),
                cash(x.cost),
                cash(x.long),
                cash(x.short),
                cash(x.withoutTrades),
                cash(x.withoutTraders),
              ])}
            />
          )}
          {tab === "Trader" && (
            <Grid
              key={active.mode}
              title="Ergebnisbeiträge vor Betrieb"
              labels="Trader-ID|Abschlüsse|Netto|Anteil Abschlüsse"
              rows={rowsOf(active.traders, (x) => [
                x[0],
                x[1],
                cash(x[2]),
                pct(x[1] / active.closed),
              ])}
            />
          )}
          {tab === "Journal" && (
            <>
              <a className="smart-link" href="/risk-trades" download>
                Handelsjournal · alle abgeschlossenen Trades herunterladen
              </a>
              <Grid
                key={active.mode}
                title="Letzte Ausstiege"
                labels="Zeit|Coin|Richtung|Grund|Dauer h|MAE|MFE|Netto"
                rows={rowsOf(active.latest, (x) => [
                  date(x.end * 60000),
                  x.coin,
                  x.side === 1 ? "Long" : "Short",
                  x.reason,
                  num((x.end - x.start) / 60, 1),
                  cash(x.mae),
                  cash(x.mfe),
                  cash(x.net),
                ])}
              />
            </>
          )}
          {tab === "Prüfung" && (
            <>
              <Grid
                title="Walk-forward · Auswahl aus vorigen 90 Tagen"
                labels="Tage|Auswahl|Vorlauf|Folgefenster"
                rows={rowsOf(group.walk, (x) => [
                  x.start + 1 + "–" + x.end,
                  x.name,
                  signed(x.prior),
                  signed(x.next),
                ])}
              />
              <section>
                <h2>Versuchsplan</h2>
                <Facts
                  obj={{
                    Stichprobe:
                      "365 bekannte Tage · 14 Tagesmodelle und 16 Minutenmodelle",
                    Status: "Explorativ · 100 $ · keine Echtgeldorders",
                    "Drittel / Fokus / Langfristig":
                      "Synchron, 24 h, 7 Tage · gleich / 25–25–50 / 20–20–60 %",
                    Risikogewichtet: "30 Vortage · Volatilität und Korrelation",
                    Adaptiv:
                      "30 % Volatilitätsziel · halber Einsatz ab 10 % Referenzverlust · Pause ab 20 %",
                    Minutenlimits:
                      "Eine Position je Trader und Coin · gleichgerichtete Korrelation ab 0,7 gesperrt im adaptiven Modell",
                    Kosten:
                      "4,5 bp Taker + 4 bp Slippage · Funding stündlich · 12 $ Betrieb pro Jahr",
                    Daten:
                      "Hydromancer Hyperliquid Reservoir · aggregiert · CC BY 4.0",
                    Protokoll: d.digest.slice(0, 16),
                    Stand: date(d.stamp),
                  }}
                />
                <a
                  className="smart-link"
                  rel="noreferrer"
                  target="_blank"
                  href="https://hydromancer.xyz"
                >
                  Hydromancer
                </a>{" "}
                ·{" "}
                <a
                  className="smart-link"
                  rel="noreferrer"
                  target="_blank"
                  href="https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir"
                >
                  Reservoir
                </a>{" "}
                ·{" "}
                <a
                  className="smart-link"
                  href="https://creativecommons.org/licenses/by/4.0/"
                  target="_blank"
                  rel="noreferrer"
                >
                  CC BY 4.0
                </a>
              </section>
            </>
          )}
        </>
      )}
      {tab === "Trader" && (
        <ReplayCheck
          title="Ergebnisbeiträge und Wallet-Ausschlüsse"
          component={TradeAttribution}
        />
      )}
      {tab === "Trader" && (
        <Validation view="cap" title="Wiederholte Wallet-Einstiege" />
      )}
      {tab === "Risiko" && (
        <Validation
          view="concentration"
          title="Abhängigkeit von Einzelgewinnen"
        />
      )}
    </>
  );
}

function Trailing() {
  const [d, show] = useState<any>(null),
    [tab, set] = useState("Übersicht"),
    [key, select] = useState("Folgeminute"),
    [place, choose] = useState("Einzel · 3×"),
    [failed, fail] = useState(false);
  useEffect(() => {
    let stopped = false,
      timer;
    async function poll() {
      try {
        const res = await fetch("/trailing", { cache: "no-store" });
        if (res.redirected) {
          location.replace("/login");
          return;
        }
        if (!res.ok) throw Error();
        const payload = await res.json();
        if (!stopped) {
          show(payload);
          fail(false);
        }
      } catch {
        if (!stopped) fail(true);
      }
      if (!stopped) timer = setTimeout(poll, 30000);
    }
    poll();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, []);

  if (!d?.archive)
    return (
      <section className="empty">
        {failed ? "Dienst nicht erreichbar" : d?.error || "Analyse läuft"}
      </section>
    );
  const a = d.archive,
    f = d.forward,
    label = (x) => (x.mix ? "Portfolio" : "Einzel") + " · " + x.lev + "×",
    options = Array.from(new Set<string>(a.rows.map(label))),
    models = a.rows.filter((x) => label(x) === place),
    chosen = models.find((x) => x.case === key) || models[0],
    ref = models.find((x) => x.case === "Phase 17"),
    methods = a.rows.filter((x) => x.case === key),
    tabs = [
      "Übersicht",
      "Hebel",
      "Ausführung",
      "Stop-Journal",
      "Risiko",
      "Forward-Test",
      "Protokoll",
    ],
    utc = (t) => (t ? new Date(t).toISOString().slice(0, 10) : "—"),
    line = (x) =>
      points(
        x.series.map((v, i) => [d.start + i * 86400000, v]),
        (v) => v[1],
      ),
    rank = (title, rows, fn) => (
      <Grid
        key={title}
        title={title}
        labels="Variante|Trades|Offen|Brutto¹|Netto|Monat eff.|DD Minute|Stopps"
        rows={rowsOf(rows, (x) => [
          fn(x),
          x.closed,
          x.opened,
          cash(x.gross),
          signed(x.net),
          signed(x.monthly),
          pct(x.minuteDD),
          x.stops,
        ])}
        info={
          <Facts
            obj={{
              "¹ Brutto": "Abgeschlossene Positionen vor Kosten",
              Netto: "Inklusive offener Positionen und Betrieb",
              Monat: "Geometrische Rate ab 30 Tagen",
              "DD Minute": "Rückgang auf Basis der Minutenschlusskurse",
            }}
          />
        }
      />
    ),
    forward = f?.result?.rows?.[0];
  return (
    <>
      <div className="profit-head smart history">
        <Tabs items={tabs} value={tab} set={set} />
      </div>
      {tab !== "Forward-Test" && tab !== "Protokoll" && (
        <div className="mirror-controls">
          <select
            aria-label="Portfolio und Hebel"
            value={place}
            onChange={(e) => choose(e.target.value)}
          >
            {options.map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
          <select
            aria-label="Ausführung"
            value={key}
            onChange={(e) => select(e.target.value)}
          >
            {models.map((x) => (
              <option key={x.case}>{x.case}</option>
            ))}
          </select>
        </div>
      )}
      {(failed || d.error) && (
        <section className="down">
          {failed
            ? "Verbindung unterbrochen"
            : "Wiederholung nach Importfehler · " + d.error}
        </section>
      )}
      {tab !== "Forward-Test" && (
        <Metrics
          items={[
            ["Archiv · Tage", a.days + " / 365", Layers],
            ["Netto", pct(chosen.net), Wallet],
            ["Max. Rückgang", pct(chosen.minuteDD), TrendingDown],
            ["Monat effektiv", pct(chosen.monthly), Target],
          ]}
        />
      )}
      {tab === "Übersicht" && (
        <>
          <section>
            <h2>
              {place} · {key} · USD
            </h2>
            {a.days > 0 && (
              <Chart
                identity={place + key}
                lines={[
                  { points: line(chosen) },
                  { points: line(ref), color: "#e5ad68" },
                ]}
              />
            )}
            <Facts
              obj={{
                Gestrichelt: "Ausführung wie Phase 17",
                Stand: date(d.stamp),
                Fills: num(a.fills, 0),
                Wallets: a.people,
                "Minuten ohne Handel": num(a.gaps, 0),
                "Letzter Archivtag": a.seconds ? num(a.seconds, 0) + " s" : "—",
                Wiederholungen: d.retries || 0,
                Ziel: "6,18 % pro Monat · DD ≤ 25 %",
              }}
            />
            <progress max={365} value={a.days} />
          </section>
          {rank(place, models, (x) => x.case)}
        </>
      )}
      {tab === "Hebel" && (
        <>
          {rank(key, methods, label)}
          <section>
            <h2>Risikogewichte zum Tagesbeginn</h2>
            <Facts
              obj={{
                Synchron: pct(a.weights?.[0]),
                "24 h": pct(a.weights?.[1]),
                "7 Tage": pct(a.weights?.[2]),
              }}
            />
          </section>
        </>
      )}
      {tab === "Ausführung" && (
        <Grid
          key={place}
          title={place + " · geschlossene Trades"}
          labels="Szenario|Gebühren|Slippage|Funding|Stop-Abweichung|Ausfälle|Abgelehnt|Betrieb"
          rows={rowsOf(models, (x) => [
            x.case,
            cash(x.fees),
            cash(x.slip),
            cash(x.funding),
            cash(x.gap),
            x.failures,
            x.miss,
            cash(x.ops),
          ])}
          info={
            <Facts
              obj={{
                Abweichung:
                  "Positiv bei schlechterem Kurs als der Stop · vor Slippage",
                Ausfälle:
                  "Simulierte verworfene Einstiege und wiederholte Ausstiege",
                Abgelehnt: "Mindestgröße oder fehlende Liquidität",
              }}
            />
          }
        />
      )}
      {tab === "Stop-Journal" && (
        <Grid
          key={place + key}
          title="Letzte Stop-Ausführungen"
          labels="Signalminute|Coin|Richtung|Stop|Ausführung|Differenz|Netto¹"
          rows={rowsOf(chosen.latest, (p) => [
            date(p.trigger * 60000),
            p.coin,
            p.side > 0 ? "Long" : "Short",
            num(p.threshold, 6),
            num(p.exit, 6),
            cash((p.threshold - p.exit) * p.q, 4),
            cash(p.net),
          ])}
          info={
            <Facts
              obj={{ "¹ Netto": "Nach Handelskosten und Funding, vor Betrieb" }}
            />
          }
        />
      )}
      {tab === "Stop-Journal" && (
        <ReplayCheck title="Stopps im Tickvergleich" component={StopAudit} />
      )}
      {tab === "Risiko" &&
        (chosen.mc ? (
          <Grid
            title="10.000 Pfade · 5-Tage-Blöcke"
            labels="Modell|Verlust|DD > 25 %|Ziel erreicht|P05|Median|P95"
            rows={rowsOf(methods, (x) => [
              label(x),
              pct(x.mc.loss),
              pct(x.mc.dd25),
              pct(x.mc.goal),
              ...x.mc.q.map((v) => signed(v)),
            ])}
          />
        ) : (
          <section className="empty">Monte Carlo nach 365 Archiv-Tagen</section>
        ))}
      {tab === "Forward-Test" && (
        <>
          <section>
            <h2>
              {forward
                ? "Abgeschlossen"
                : f
                  ? "Ergebnisse gesperrt"
                  : "Start am UTC-Tageswechsel nach dem Archivlauf"}
            </h2>
            <Facts
              obj={{
                Modell: "Swing Copy · Einzel · 3× · 100 $",
                Stop: "5 % · Folgeminute · maximal 7 Tage",
                Zeitraum: utc(f?.start) + " bis " + utc(f?.end) + " UTC",
                Wallets: f?.wallets ?? "—",
                "Vollständige Tage": (f?.days || 0) + " / 30",
                Datenerfassung: "Alle 15 Minuten · Bewertung nach Tagesende",
                Festgeschrieben: f?.hash.slice(0, 16) || d.digest.slice(0, 16),
              }}
            />
            <progress value={f?.days || 0} max={30} />
          </section>
          {forward && rank("Neue Daten", [forward], label)}
        </>
      )}
      {tab === "Protokoll" && (
        <section>
          <h2>Hyperliquid · Swing Copy</h2>
          <Facts
            obj={{
              Versuche: "36 Archivvarianten · 1 separater Paper-Test",
              Kapital: "100 $ je Modell · 50 % × Hebel",
              Einzel: "7 Tage mit 5 % Trailing-Stop",
              Portfolio:
                "Synchron, 24 h, 7 Tage · Gewichte aus 30 abgeschlossenen Tagen",
              Signal: "Stop wird nach Kerzenschluss nachgezogen",
              Folgeminute: "Erster Handel der nächsten verfügbaren Minute",
              "Tick +1 s":
                "Erster Handel ab einer Sekunde nach dem auslösenden Tick",
              "Kosten ×2": "Doppelte Gebühren und Slippage · Folgeminute",
              "Ausfall 10 %":
                "Deterministischer Ausfall · erneuter Ausstieg in Folgeminute",
              Stresskurs:
                "Ungünstigster Kurs der Signalminute · Belastungstest",
              "Phase 17": "Stopkurs oder schlechterer Eröffnungskurs",
              Kosten:
                "4,5 bp Taker + 4 bp Slippage · Funding stündlich · 12 $ jährlich",
              Historie:
                "Bekannte Stichprobe · Hyperliquid Reservoir · aggregiert · CC BY 4.0",
              Protokoll: d.digest.slice(0, 16),
            }}
          />
          <a
            className="smart-link"
            href="https://hydromancer.xyz"
            rel="noreferrer"
            target="_blank"
          >
            Hydromancer
          </a>{" "}
          ·{" "}
          <a
            className="smart-link"
            href="https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir"
            rel="noreferrer"
            target="_blank"
          >
            Reservoir
          </a>{" "}
          ·{" "}
          <a
            className="smart-link"
            href="https://creativecommons.org/licenses/by/4.0/"
            target="_blank"
            rel="noreferrer"
          >
            CC BY 4.0
          </a>
        </section>
      )}
      {tab === "Risiko" && (
        <Validation view="brake" title="Positionsgröße bei Drawdown" />
      )}
    </>
  );
}

function SelectionLab() {
  const [d, show] = useState<any>(null),
    [tab, set] = useState("Vergleich"),
    [key, select] = useState("Folgeminute"),
    [failed, fail] = useState(false);
  useEffect(() => {
    let stopped = false,
      timer;
    async function poll() {
      try {
        const res = await fetch("/selection", { cache: "no-store" });
        if (res.redirected) {
          location.replace("/login");
          return;
        }
        if (!res.ok) throw Error();
        const payload = await res.json();
        if (!stopped) {
          show(payload);
          fail(false);
        }
      } catch {
        if (!stopped) fail(true);
      }
      if (!stopped) timer = setTimeout(poll, 30000);
    }
    poll();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, []);

  if (!d?.archive)
    return (
      <section className="empty">
        {failed ? "Dienst nicht erreichbar" : d?.error || "Analyse läuft"}
      </section>
    );
  const a = d.archive,
    f = d.forward,
    result = f?.result,
    tabs = [
      "Vergleich",
      "Kosten",
      "Zufall",
      "Ausfälle",
      "Forward-Test",
      "Protokoll",
    ],
    base = [
      "Referenz",
      "Volatilität",
      "Bestätigung",
      "Pause",
      "Positionsgröße",
    ],
    trials = a.rows.filter((x) => base.includes(x.rule) && x.case === key),
    reference = trials.find((x) => x.rule === "Referenz" && x.lev === 2),
    control = trials.find((x) => x.rule === "Referenz" && x.lev === 3),
    line = (x) =>
      points(
        x.series.map((v, i) => [d.start + i * 86400000, v]),
        (v) => v[1],
      ),
    label = (x) => x.rule + " · " + x.lev + "×",
    table = (title, rows) => (
      <Grid
        key={title}
        title={title}
        limit={16}
        labels="Regel|Trades|Offen|Brutto¹|Netto|Monat eff.|DD Minute|t|Beide Ziele"
        rows={rowsOf(rows, (x) => [
          label(x),
          x.trades,
          x.opened,
          cash(x.gross),
          signed(x.net),
          signed(x.monthly),
          pct(x.minuteDD),
          num(x.t),
          x.pass == null ? "—" : x.pass ? "Ja" : "Nein",
        ])}
        info={
          <Facts
            obj={{
              "¹ Brutto": "Geschlossene Trades vor Kosten",
              Netto: "Inklusive offener Positionen und Betrieb",
              Ziel: "Geometrisch ≥ 6,18 % pro Monat ab 30 Tagen · Drawdown < 20 % auf Minutenschlussbasis",
              t: "Tagesrenditen · deskriptiv bei Mehrfachtests",
            }}
          />
        }
      />
    ),
    random = (b) => (
      <Grid
        title="10 % der Einstiege zufällig auslassen"
        labels="Hebel|Läufe|Netto P5|Median|P95|DD Median|Besser als Referenz|Beide Ziele"
        rows={rowsOf(b.random, (x) => [
          x.lev + "×",
          x.n,
          signed(x.q[0]),
          signed(x.q[1]),
          signed(x.q[2]),
          pct(x.dd),
          x.better,
          x.hits ?? "—",
        ])}
        info={
          <Facts
            obj={{
              Spanne: "5., 50. und 95. Perzentil der Gesamtrendite",
              Vergleich: "Folgeminute mit gleichem Hebel",
              Zufall: "100 feste Folgen pro Hebel auf demselben Marktverlauf",
            }}
          />
        }
      />
    ),
    audit = (b) => (
      <>
        {table(
          "Ausfälle · Folgeminute",
          b.rows.filter(
            (x) =>
              !base.includes(x.rule) ||
              (x.rule === "Referenz" && x.case === "Folgeminute"),
          ),
        )}
        <Grid
          title="Ausgelassene Einstiege"
          labels="Zeit|Coin|Hebel|Modell|Referenz netto"
          rows={rowsOf([...b.omitted].reverse(), (x) => [
            date(x.m * 60000),
            x.coin,
            x.lev + "×",
            x.rule,
            cash(x.net),
          ])}
          info={
            <Facts
              obj={{
                Zuordnung:
                  "Selbe Minute, Wallet und Coin · abgeschlossener Referenztrade nach Handelskosten und Funding",
                Differenz:
                  "Abweichende Folgepositionen können den Gesamteffekt verändern",
              }}
            />
          }
        />
      </>
    );
  return (
    <>
      <div className="profit-head smart history">
        <Tabs items={tabs} value={tab} set={set} />
      </div>
      {(failed || d.error) && (
        <section className="down">
          {failed
            ? "Verbindung unterbrochen"
            : "Wiederholung nach Importfehler · " + d.error}
        </section>
      )}
      {["Vergleich", "Kosten"].includes(tab) && (
        <div className="mirror-controls">
          <select
            aria-label="Ausführung"
            value={key}
            onChange={(e) => select(e.target.value)}
          >
            {["Folgeminute", "Tick +1 s", "Kosten ×2"].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
        </div>
      )}
      {tab === "Vergleich" && (
        <>
          <Metrics
            items={[
              ["Archiv · Tage", a.days + " / 365", Layers],
              ["Testkonten", a.accounts, Wallet],
              [
                "Beide Ziele · " + key,
                a.days >= 30
                  ? trials.filter((x) => x.pass).length + " / 10"
                  : "—",
                Target,
              ],
              ["Fills", num(a.fills, 0), Activity],
            ]}
          />
          {table("Einstieg und Risiko · " + key, trials)}
          <section>
            <h2>Referenz · 2× und 3× · USD</h2>
            {a.days > 0 && (
              <Chart
                identity={"selection" + key}
                lines={[
                  { points: line(reference) },
                  { points: line(control), color: "#e5ad68" },
                ]}
              />
            )}
            <Facts
              obj={{
                Gestrichelt: "3×",
                Stand: date(d.stamp),
                Wallets: a.people,
                "Minuten ohne Handel": num(a.gaps, 0),
              }}
            />
            <progress max={365} value={a.days} />
          </section>
        </>
      )}
      {tab === "Vergleich" && (
        <ReplayCheck
          title="Referenz und Bestätigung nach Hebel"
          component={EntryComparison}
        />
      )}
      {tab === "Kosten" && (
        <Grid
          key={key}
          title={"Geschlossene Trades · " + key}
          labels="Regel|Stopps|Brutto|Handel inkl. Funding|Betrieb gesamt|Netto inkl. offen"
          rows={rowsOf(trials, (x) => [
            label(x),
            x.stops,
            cash(x.gross),
            cash(x.cost),
            cash(x.ops),
            signed(x.net),
          ])}
        />
      )}
      {tab === "Kosten" && (
        <ReplayCheck
          title="Kosten je Regel und Abschluss"
          component={CostBreakdown}
        />
      )}
      {tab === "Zufall" && random(a)}
      {tab === "Ausfälle" && audit(a)}
      {tab === "Ausfälle" && (
        <ReplayCheck
          title="Gemeinsame und blockierte Einstiege"
          component={SignalAudit}
        />
      )}
      {tab === "Forward-Test" && (
        <>
          <section>
            <h2>30 Tage · Paper</h2>
            <Facts
              obj={{
                Status: result
                  ? "Abgeschlossen"
                  : f
                    ? "Versiegelt"
                    : "Start nach Archivlauf",
                Tage: (f?.days || 0) + " / 30",
                Start: f ? date(f.start) : "—",
                Ende: f ? date(f.end) : "—",
                Ausführung: "Folgeminute · 216 Konten",
                Protokoll: f?.hash.slice(0, 16) || d.digest.slice(0, 16),
              }}
            />
            <progress max={30} value={f?.days || 0} />
          </section>
          {result && (
            <>
              {table(
                "Forward-Test",
                result.rows.filter((x) => base.includes(x.rule)),
              )}
              {random(result)}
              {audit(result)}
            </>
          )}
        </>
      )}
      {tab === "Protokoll" && (
        <section>
          <h2>Sechs Tests · Hyperliquid</h2>
          <Facts
            obj={{
              Referenz:
                "100 $ · 50 % Kapital · 2× und 3× · 7 Tage · 5 % Trailing",
              Zufall: "10 % Einstiege auslassen · je 100 Wiederholungen",
              Volatilität:
                "Hebel bis zum Limit · 60 % geteilt durch annualisierte Volatilität der letzten 24 Stundenrenditen · Start 1×",
              Bestätigung:
                "Nach 5 Minuten in Signalrichtung und weiterhin offene Quelle · Einstieg nächste Minute",
              Pause: "24 Stunden nach jedem Nettoverlust",
              Positionsgröße:
                "Ab 10 % Rückgang halber Einsatz · ab 15 % ein Viertel",
              Ausfälle:
                "10 % · Einstieg, Ausstieg und beide getrennt nachgespielt",
              Kosten:
                "0,045 % Gebühr und ab 0,04 % Slippage je Seite · Funding · 12 $ Betrieb pro Jahr",
              "Kosten ×2": "Doppelte Gebühren und Slippage · Folgeminute",
              "Tick +1 s":
                "Erster Handel mindestens eine Sekunde nach Stop · ohne Orderbuch",
              Archiv:
                "Bekannte Historie · feste Auswahl von acht Coins · mögliche Auswahlverzerrung",
              Validierung:
                "30 neue Tage mit festgeschriebenen Wallets · Ergebnisse erst nach Abschluss",
              Protokoll: d.digest.slice(0, 16),
            }}
          />
        </section>
      )}
      {tab === "Vergleich" && (
        <Validation view="flex" title="Flexibler Hebel im Vergleich" />
      )}
    </>
  );
}

function ReplayCheck({ title, component: Content, periods = true }) {
  const [data, show] = useState<any>(null);
  const [failed, fail] = useState(false);
  const [period, choose] = useState("archive");
  useEffect(() => {
    const controller = new AbortController();
    let timer;
    async function poll() {
      try {
        const res = await fetch("/p21/data", {
          cache: "no-store",
          signal: controller.signal,
        });
        if (res.redirected) return location.replace("/login");
        if (!res.ok) throw Error();
        show(await res.json());
        fail(false);
      } catch {
        if (!controller.signal.aborted) fail(true);
      }
      if (!controller.signal.aborted) timer = setTimeout(poll, 30000);
    }
    poll();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, []);

  if (!data)
    return (
      <section>
        {failed
          ? "Archivprüfung nicht erreichbar. Erneuter Abruf in 30 Sekunden."
          : "Lade Archivprüfung …"}
      </section>
    );
  const p = data.protocol.plan;
  const a = data[period];
  return (
    <>
      <section>
        <div className="head">
          <h2>{title} · Hyperliquid</h2>
          {periods && (
            <select
              aria-label="Zeitraum der Nachrechnung"
              value={period}
              onChange={(e) => choose(e.target.value)}
            >
              <option value="archive">
                Archivjahr · {data.days} / {p.days} Tage
              </option>
              <option value="extra">
                Zusatztest · {data.extra?.days ?? 0} / 27 Tage
              </option>
            </select>
          )}
        </div>
        {periods && (
          <Facts
            obj={{
              Ausführung: "Folgeminute · Paper",
              Stand: date(data.stamp),
              Bewertung: a?.decision ?? "Wartet auf Originaldaten",
            }}
          />
        )}
        {failed && (
          <p className="down">
            Verbindung unterbrochen. Der letzte Stand bleibt sichtbar.
          </p>
        )}
        {data.error && <p className="down">{data.error}</p>}
        {data.baselineError && (
          <p className="warn">
            Bestehende Vergleichskurven konnten nicht aktualisiert werden.
          </p>
        )}
      </section>
      {(!periods || a) && (
        <Content key={period} data={data} p={p} a={a} period={period} />
      )}
    </>
  );
}

const replayUtc = (ms) =>
  ms == null ? "—" : new Date(ms).toISOString().slice(0, 16).replace("T", " ");
const replayTable = (title, labels, rows, fn) =>
  rows?.length ? (
    <Grid title={title} labels={labels} rows={rowsOf(rows, fn)} limit={16} />
  ) : (
    <section className="empty">{title} · Noch keine Beobachtungen</section>
  );
const replayResults = (title, rows) =>
  replayTable(
    title,
    "Regel|Verlauf|Netto|Monat geom.|Max. DD|Abschlüsse|Bewertung",
    rows,
    (r) => [
      r.rule,
      <Spark values={r.series} />,
      pct(r.net),
      pct(r.monthly),
      pct(r.dd),
      r.trades,
      r.status ?? "—",
    ],
  );

function EntryComparison({ data, p, a, period }) {
  const [ref, conf] = p.primary;
  const b = data.baseline;
  const curve = (rows, start, id) => {
    const pair = [conf, ref].map((k) => rows?.find((x) => x.rule === k));
    if (!pair.every((x) => x?.series?.length > 1)) return null;
    return (
      <section>
        <h2>Bestätigung 2× und Referenz 2× · USD</h2>
        <Chart
          identity={"entry-check-" + id}
          lines={pair.map((x, i) => ({
            points: points(
              x.series.map((v, j) => [start + j * 86400000, v]),
              (v) => v[1],
            ),
            color: i ? "#e5ad68" : "#ccf657",
          }))}
        />
        <Facts
          obj={{
            Gestrichelt: ref,
            Startkapital: "100 USD je Konto",
            Ausführung: "Folgeminute",
          }}
        />
      </section>
    );
  };

  return (
    <>
      {replayResults(
        "Gemeinsame Signale · " + a.days + " ausgewertete Tage",
        a.rows,
      )}
      {curve(
        a.rows,
        p.start + (period === "extra" ? p.days : 0) * 86400000,
        period,
      )}
      {b && (
        <section>
          <details>
            <summary>
              Abgeschlossene Vergleichsläufe der bestehenden Strategien
            </summary>
            <p>
              Separate Auswertung. Bei Marktstrategien werden auch einzelne
              Transaktionen gezählt.
            </p>
            {period === "archive" ? (
              <>{replayResults("18.11.2025 – 17.11.2026 · 365 Tage", b.rows)}</>
            ) : (
              replayTable(
                "18.11. – 14.12.2026 · 27 Tage",
                "Regel|Hebel|Netto|Max. DD|Transaktionen",
                b.extra,
                (r) => [
                  r.name,
                  r.lev + "×",
                  pct(r.net, 4),
                  pct(r.ddMax),
                  r.trades,
                ],
              )
            )}
          </details>
        </section>
      )}
    </>
  );
}

function FillCoverage({ data, p, a }) {
  return (
    <>
      <section>
        <h2>Archivimport · {data.days} von {p.days} Tagen</h2>
        <progress max={p.days} value={data.days} />
        <Facts
          obj={{
            "Geprüfte Fill-Zeilen": num(data.fills, 0),
            "Letzter Archivtag (UTC)": data.days
              ? replayUtc(p.start + (data.days - 1) * 86400000).slice(0, 10)
              : "Ausstehend",
            Datenbasis: "Historische Fills und Funding",
          }}
        />
      </section>
      <section>
        <h2>Volumen und Ausführbarkeit</h2>
        <Facts
          obj={{
            "Liquiditätsprüfungen mit beiden Methoden": a.volume[0],
            "Abweichende Entscheidungen": a.volume[0] ? a.volume[1] : "Offen",
            "Betroffene Kontoereignisse": a.incidents,
            "Ungeklärte Stopps": a.unresolvedStops,
            Methode:
              "Fill-Umsatz gegen Eröffnungskurs × gehandelte Menge derselben Minute. Keine unabhängige Zweitquelle.",
          }}
        />
      </section>
      {replayTable(
        "Minuten ohne Kerze",
        "Coin|Minuten|Längste Serie|Offene Positionen¹|Einstiege|Fällige Ausstiege|Kursalter (min)",
        entries(a.gaps),
        (r) => [
          r.name,
          r.count,
          r.longest,
          r.exposed,
          r.entries,
          r.exit,
          r.age,
        ],
      )}
      <section>
        ¹ Summe der betroffenen Kontominuten. Eine fehlende Kerze kann auch eine
        Minute ohne Handel bedeuten. Lücken werden nicht aufgefüllt.
      </section>
    </>
  );
}

function SignalAudit({ a, p }) {
  const [ref, conf] = p.primary;
  return (
    <>
      <section>
        <h2>Signalabgleich</h2>
        <Facts
          obj={{
            Signale: a.signals,
            "Gemeinsame Einstiege 2×": a.paired,
            "Durch Position belegte Versuche": a.blocked,
            "Stopps mit Tickprüfung": a.stops,
          }}
        />
      </section>
      {replayTable(
        "Letzte Signale · UTC",
        "Minute|Coin|Richtung|Wallet|Referenz 2×|Bestätigung 2×",
        [...a.entries].reverse(),
        (r) => [
          replayUtc(r.minute * 60000),
          r.coin,
          r.side,
          r.wallet.slice(0, 8),
          r[ref] ?? "—",
          r[conf] ?? r.confirmation ?? "Ausstehend",
        ],
      )}
    </>
  );
}

function CostBreakdown({ a }) {
  return (
    <>
      {replayTable(
        "Kosten · USD inkl. offener Positionen",
        "Regel|Brutto|Gebühr|Slippage|Funding|Betrieb|Netto",
        a.rows,
        (r) => [
          r.rule,
          ...[r.gross, r.fees, r.slip, r.funding, r.ops, 100 * r.net].map((v) =>
            cash(v, 4),
          ),
        ],
      )}

      {replayTable(
        "Letzte Abschlüsse · vor Betrieb",
        "Regel|Coin|Ausstieg UTC|Grund|Brutto|Netto",
        [...a.recent].reverse(),
        (r) => [
          r.rule,
          r.coin,
          replayUtc(r.end * 60000),
          r.reason,
          cash(r.gross, 4),
          cash(r.net, 4),
        ],
      )}

      <section>
        Gebühren, Slippage und Ausführung der Paper-Konten sind Modellwerte.
        Vollständige Journale unter Marktphasen → Protokoll.
      </section>
    </>
  );
}

function StopAudit({ a }) {
  return (
    <>
      {replayTable(
        "Letzte Stopps · öffentlicher Handel",
        "Regel|Coin|UTC|Stop|Nächster Preis|Umsatz USD|Bis Folgekerze|Eröffnung",
        [...a.crossings].reverse(),
        (r) => [
          r.rule,
          r.coin,
          replayUtc(r.cross),
          cash(r.threshold, 5),
          cash(r.price, 5),
          cash(r.usd),
          r.delayMs + " ms",
          cash(r.nextOpen, 5),
        ],
      )}

      <section>
        Die Tickprüfung zeigt öffentliche Marktpreise. Sie belegt keine
        tatsächliche Ausführung eines Auftrags.
      </section>
    </>
  );
}

function TradeAttribution({ a }) {
  const [group, by] = useState("coin");
  return (
    <>
      <div className="profit-head">
        <select
          aria-label="Beiträge gruppieren"
          value={group}
          onChange={(e) => by(e.target.value)}
        >
          <option value="coin">Coin</option>
          <option value="side">Richtung</option>
          <option value="month">Monat</option>
          <option value="wallet">Wallet</option>
        </select>
      </div>
      {replayTable(
        "Bestätigung 2× · geschlossene Trades vor Betrieb",
        "Gruppe|Netto",
        Object.entries(a.contributions[group] || {}),
        (r) => [r[0], cash(r[1], 4)],
      )}
      {replayTable(
        "Replay ohne einzelne Wallet",
        "Ausgelassen|Netto|Max. DD|Abschlüsse",
        a.without,
        (r) => [r.wallet, pct(r.net), pct(r.dd), r.trades],
      )}
    </>
  );
}

function CashControls({ a }) {
  const mix = a.mix;
  if (!mix)
    return (
      <section>Für diesen Zeitraum liegen noch keine Teilkonten vor.</section>
    );
  return (
    <>
      {replayTable(
        "Getrennte Teilkonten · USD",
        "Anteil|Start|Stand|Kosten inkl. Funding|Beitrag an Copy-Verlusttagen",
        ["Copy", "BTC", "ETH"],
        (r, i) => [
          r,
          cash(i ? 25 : 50),
          cash(mix.parts[i]),
          cash(mix.costs[i]),
          mix.losses ? cash(mix.lossParts[i]) : "—",
        ],
      )}
      {replayTable(
        "Portfoliovergleich · " + mix.losses + " Copy-Verlusttage",
        "Portfolio|Netto|Max. DD",
        [{ name: "Copy + BTC + ETH", ...mix }, ...entries(mix.controls)],
        (r) => [r.name, pct(r.net), pct(r.dd)],
      )}
      <section>
        50 USD Copy, 25 USD BTC und 25 USD ETH. Die Kontrollen halten den
        ersetzten Anteil in Cash. Betriebskosten werden wie im bisherigen Mix
        einmal dem Copy-Konto belastet.
      </section>
    </>
  );
}

function WalletControls({ data }) {
  return (
    <>
      <section>
        <h2>Gleicher Stichtag, gleiche Signale innerhalb der Gruppe</h2>
        <p>
          Nach 30 Tagen Vorlauf folgen elf getrennte 30-Tage-Blöcke. Jede Regel
          startet mit 100 USD. Eine Gruppe hält die Wallets ab Blockbeginn fest,
          die andere aktualisiert die Auswahl täglich. Die letzten fünf Tage
          bleiben im Jahreslauf.
        </p>
      </section>
      {replayTable(
        "30-Tage-Blöcke",
        "Beginn UTC|Wallets fix|Regel|Täglich netto|Fix netto|DD täglich|DD fix|Datenvorfälle",
        (data.blocks || []).flatMap((x) =>
          x.daily.map((r, i) => [x, r, x.fixed[i]]),
        ),
        ([x, r, z]) => [
          replayUtc(x.start).slice(0, 10),
          x.wallets,
          r.rule,
          pct(r.net),
          pct(z.net),
          pct(r.dd),
          pct(z.dd),
          x.incidents.join(" / "),
        ],
      )}
    </>
  );
}

function ForwardStatus({ data }) {
  const f = data.forward,
    b = data.baseline;
  return (
    <>
      <section>
        <h2>Referenz und Bestätigung · unabhängige 30 Tage</h2>
        <Facts
          obj={{
            Status: f?.result
              ? f.result.decision
              : f
                ? "Versiegelt"
                : "Start nach vollständiger Archivprüfung",
            Beginn: date(f?.start),
            Ende: date(f?.end),
            Wallets: f?.wallets,
            Tage: f?.days,
            Protokoll: f?.hash?.slice(0, 16),
          }}
        />
        <progress value={f?.days || 0} max={30} />
      </section>
      {f?.result && replayResults("Freigegebene Konten", f.result.rows)}
      {replayTable(
        "Bestehende Tests · nur Status",
        "Dienst|Wallets|Tage|Start|Ende",
        entries(b?.tests),
        (r) => [r.name, r.wallets, r.days, date(r.start), date(r.end)],
      )}
    </>
  );
}

function SharedResults() {
  const [report, show] = useState<Comparison>();
  const [busy, setBusy] = useState(false);
  const [error, fail] = useState("");
  const previous = useRef<Comparison>(undefined);
  const pending = useRef<AbortController>(undefined);
  useEffect(() => () => pending.current?.abort(), []);

  async function refresh() {
    const controller = new AbortController();
    pending.current = controller;
    setBusy(true);
    fail("");
    try {
      const [left, right] = await Promise.all(["p21", "p22"].map(async id => {
        const response = await fetch("/" + id + "/export", {
          cache: "no-store", redirect: "error", signal: controller.signal,
        });
        if (!response.ok) throw new Error();
        return response.json();
      }));
      const next = await compareStudies(left, right);
      if (controller.signal.aborted) return;
      previous.current = report;
      show(next);
    } catch (e) {
      if (controller.signal.aborted) return;
      controller.abort();
      fail(e instanceof Error && e.constructor === Error && e.message
        ? e.message : "Exporte nicht verfügbar oder ungültig. Bitte Anmeldung und Dienste prüfen.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <section>
        <div className="head">
          <h2>Gemeinsamer Zeitraum · P21 und P22</h2>
          <Button className="qp-primary" onClick={refresh} disabled={busy}>
            {busy ? "Prüfe Exporte …" : report ? "Erneut prüfen" : "Exporte vergleichen"}
          </Button>
        </div>
        <p>Vergleicht Tagesquellen, Funding, Wallet-Gruppen, Fills und beide Kontrollkurven.
          Die Exporte bleiben nur während der Prüfung im Arbeitsspeicher.</p>
        {error && <p role="alert">Vergleich gesperrt. {error}</p>}
        {report && !error && !busy && (
          <Facts obj={{
            "Übereinstimmende UTC-Tage": report.count,
            "P21 · Stand UTC": replayUtc(report.stamps[0]),
            "P22 · Stand UTC": replayUtc(report.stamps[1]),
            "P22 · Regeln": report.rules,
            "Ausführung": "Folgeminute · 100 USD Startkapital pro Zeitraum",
            "Netto": "Offene Positionen, Gebühren, Slippage, Funding und Betrieb berücksichtigt",
            "Prüfgrenze": "Keine Rangfolge · Minuten-DD nur bei passender Periodenlänge",
          }} />
        )}
      </section>
      {report && !error && !busy && report.periods.map(p => {
        const old = previous.current?.periods.find(v => v.key === p.key);
        const change = !old ? "Erste Prüfung in dieser Ansicht"
          : old.dataHash !== p.dataHash ? "Zeitraum oder Quellen geändert · kein direkter Vergleich"
          : old.curveHash === p.curveHash ? "Kurven unverändert"
          : "Kurven bei gleichen Quellen geändert · Prüfung erforderlich";
        const title = p.key === "archive" ? "Archiv" : "Zusatztest · eigenes Kapital";
        return (
          <React.Fragment key={p.key}>
            {replayTable(
              title + " · " + replayUtc(p.start).slice(0, 10) + " bis " +
                replayUtc(p.end).slice(0, 10) + " UTC · " + p.days + " Tage",
              "Identische Kontrollen|Netto|Monat geom.|Max. Tagesend-DD|Max. Minuten-DD|P22-Vorfälle (" + p.rightDays + " Tage)",
              p.rows, r => [r.rule, pct(r.net), pct(r.monthly), pct(r.closeDD), pct(r.dd), r.gaps],
            )}
            <section>
              <Facts obj={{
                "P22 · DD-Bremse netto": pct(p.risk.net),
                "Gegenüber flexibel": num(p.risk.delta * 100, 2) + " Prozentpunkte",
                "DD-Bremse · Monat geom.": pct(p.risk.monthly),
                "DD-Bremse · max. Tagesend-DD": pct(p.risk.closeDD),
                "DD-Bremse · max. Minuten-DD": pct(p.risk.dd),
                "Reduzierte Einstiege": p.risk.scaled ?? "Für das gemeinsame Fenster unbekannt",
                "Seit letzter Prüfung": change,
                ["P21 · Vorfälle über " + p.leftDays + " Tage"]: p.incidents,
                "P21 · Varianten": p.variants,
                "Tagesdaten · SHA-256": p.dataHash.slice(0, 16),
                "P21 · Code / Protokoll": locks.p21.code.slice(0, 12) + " / " + locks.p21.sha.slice(0, 12),
                "P22 · Code / Protokoll": locks.p22.code.slice(0, 12) + " / " + locks.p22.sha.slice(0, 12),
              }} />
              <p>Vorfälle gelten für den jeweiligen Exportzeitraum. Unter 30 Tagen entfällt
                die Monatsrendite. Walk-forward und Forward-Tests sind separat ausgewiesen.</p>
            </section>
          </React.Fragment>
        );
      })}
    </>
  );
}

function StudyProtocol({ data, p }) {
  return (
    <section>
      <div className="head">
        <h2>Vorab festgelegte Auswertung</h2>
        <a className="smart-link" href="/p21/export" download="p21.json">
          Prüfdaten und Journale · JSON ↓
        </a>
      </div>
      <Facts
        obj={{
          Primärvergleich: p.primary.join(" gegen "),
          Regeln: p.rules.join(" · "),
          Zusatz: p.secondary.join(" · "),
          "Varianten inkl. Wallet-Ausschlüsse": data.archive?.variantCount,
          "Flexibler Hebel":
            "2× in BTC-Trendrichtung, sonst 1×. Signal aus abgeschlossenen Tagen.",
          Positionsgröße: "50 % Kapital × Hebel · 5 % Trailing · bis 7 Tage",
          Kostensätze:
            pct(p.fee, 3) +
            " Gebühr + " +
            pct(p.slip, 3) +
            " Basisslippage je Seite · Funding · " +
            cash(p.annualOps) +
            " pro Jahr",
          Ziel:
            pct(p.goal) +
            " geometrisch pro Monat, Drawdown unter " +
            pct(p.drawdown),
          Bewertung:
            "Keine Rangfolge bei ungeklärter Datenqualität. Unter 30 Tagen keine Monatswertung. Zielerreichung verlangt unabhängige Prüfung. Keine Handelsfreigabe.",
          Archiv: p.source.slice(0, 16),
          "Code und Parameter": data.protocol.sha.slice(0, 16),
          Prüfsummen:
            "Vollständige SHA-256-Werte und Tagesquellen im JSON-Export",
        }}
      />
    </section>
  );
}

function RegimeLab() {
  const [d, show] = useState<any>(null),
    [tab, set] = useState("Marktfilter"),
    [lev, choose] = useState(2),
    [key, select] = useState("Folgeminute"),
    [failed, fail] = useState(false);
  useEffect(() => {
    let stopped = false,
      timer;
    async function poll() {
      try {
        const res = await fetch("/regime", { cache: "no-store" });
        if (res.redirected) {
          location.replace("/login");
          return;
        }
        if (!res.ok) throw Error();
        const payload = await res.json();
        if (!stopped) {
          show(payload);
          fail(false);
        }
      } catch {
        if (!stopped) fail(true);
      }
      if (!stopped) timer = setTimeout(poll, 30000);
    }
    poll();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, []);

  if (!d?.archive)
    return (
      <section className="empty">
        {failed ? "Dienst nicht erreichbar" : d?.error || "Analyse läuft"}
      </section>
    );
  const a = d.archive,
    f = d.forward,
    tabs = [
      "Marktfilter",
      "Mix",
      "Streuung",
      "Historie",
      "Zusatztest",
      "Forward-Test",
      "Protokoll",
    ],
    base = ["Bestätigung", "Marktfilter"],
    label = (x) => x.name + (x.lev === 1 ? "" : " · " + x.lev + "×"),
    rows = (b) => b.rows.filter((x) => x.case === key),
    table = (title, list, hour = false) => (
      <Grid
        key={title + key}
        title={title}
        limit={14}
        labels={
          "Regel|Brutto|Handel inkl. Funding|Betrieb|Netto|Monat eff.|DD " +
          (hour ? "Stunde" : "Minute") +
          "|t|Beide Ziele"
        }
        rows={rowsOf(list, (x) => [
          label(x),
          cash(x.gross),
          cash(x.cost),
          cash(x.ops),
          signed(x.net),
          signed(x.monthly),
          pct(x.ddMax),
          num(x.t),
          x.hit == null ? "—" : x.hit ? "Ja" : "Nein",
        ])}
        info={
          <Facts
            obj={{
              Ziel: "Geometrisch ≥ 6,18 % netto pro Monat ab 30 Tagen · Drawdown < 20 %",
              Basis: "100 $ je Konto · offene Positionen zum Schlusskurs",
              t: "Tagesrenditen · deskriptiv bei Mehrfachtests",
            }}
          />
        }
      />
    ),
    corr = (b) => (
      <Grid
        key={key}
        title="Korrelation der täglichen Nettorenditen"
        labels="Strategie|Vergleich|Pearson ab 30 Tagen"
        rows={rowsOf(
          b.pairs.filter((x) => x.case === key),
          (x) => [
            x.left,
            x.right + (x.lev === 1 ? "" : " · " + x.lev + "×"),
            num(x.corr, 3),
          ],
        )}
      />
    ),
    compare = (name, other) => (
      <section>
        <h2>
          {name} und {other} · {lev}× · USD
        </h2>
        {a.days > 0 && (
          <Chart
            identity={"regime" + name + key + lev}
            lines={[name, other].map((n, i) => ({
              points: points(
                rows(a)
                  .find((x) => x.lev === lev && x.name === n)
                  .series.map((v, j) => [d.start + j * 86400000, v]),
                (v) => v[1],
              ),
              ...(i ? { color: "#e5ad68" } : {}),
            }))}
          />
        )}
        <Facts
          obj={{
            Gestrichelt: other,
            Stand: date(d.stamp),
            Wallets: a.people,
            Fills: num(a.fills, 0),
            "Minuten ohne Handel": num(a.gaps, 0),
          }}
        />
        <progress max={365} value={a.days} />
      </section>
    );
  return (
    <>
      <div className="profit-head smart history">
        <Tabs items={tabs} value={tab} set={set} />
      </div>
      {(failed || d.error) && (
        <section className="down">
          {failed
            ? "Verbindung unterbrochen"
            : "Wiederholung nach Importfehler · " + d.error}
        </section>
      )}
      {tab !== "Protokoll" && (
        <div className="mirror-controls">
          <select
            aria-label="Kostenmodell"
            value={key}
            onChange={(e) => select(e.target.value)}
          >
            <option value="Folgeminute">Standard</option>
            <option>Kosten ×2</option>
          </select>
          {["Marktfilter", "Mix"].includes(tab) && (
            <select
              aria-label="Hebel im Chart"
              value={lev}
              onChange={(e) => choose(Number(e.target.value))}
            >
              <option value={2}>2×</option>
              <option value={3}>3×</option>
            </select>
          )}
        </div>
      )}
      {tab === "Marktfilter" && (
        <>
          <Metrics
            items={[
              ["Archiv · Tage", a.days + " / 365", Layers],
              ["Long", a.regimes.Long, Activity],
              ["Short", a.regimes.Short, TrendingDown],
              ["Pause", a.regimes.Pause, ShieldCheck],
            ]}
          />
          {table(
            "Hyperliquid · bestätigte Einstiege",
            rows(a).filter((x) => base.includes(x.name)),
          )}
          {compare("Marktfilter", "Bestätigung")}
          <Facts
            obj={{
              "Blockierte Signale · 2×": rows(a).find(
                (x) => x.name === "Marktfilter" && x.lev === 2,
              ).blocked,
              "Blockierte Signale · 3×": rows(a).find(
                (x) => x.name === "Marktfilter" && x.lev === 3,
              ).blocked,
            }}
          />
        </>
      )}
      {tab === "Mix" && (
        <>
          {table("Kapitalaufteilung · 50 / 25 / 25", rows(a))}
          {compare("Mix mit Filter", "Mix")}
        </>
      )}
      {tab === "Mix" && (
        <ReplayCheck
          title="Teilkonten und Cash-Vergleich"
          component={CashControls}
        />
      )}
      {tab === "Streuung" && (
        <>
          {corr(a)}
          {table(
            "Einzelstrategien und Marktpaar",
            rows(a).filter((x) => x.lev === 1),
          )}
        </>
      )}
      {tab === "Historie" && (
        <>
          {d.older ? (
            <>
              {table(
                "Bybit Linear · 18.11.2022 – 17.11.2025",
                rows(d.older),
                true,
              )}
              {corr(d.older)}
              <section>
                <Facts
                  obj={{
                    Daten:
                      "1.096 Tage · Stundenkurse und Funding · ohne Wallets",
                    Modell:
                      "0,25 % Gebühr pro Seite als Kostenannahme · 0,04 % Slippage · keine Aussage zur Verfügbarkeit bei Bybit EU",
                  }}
                />
              </section>
            </>
          ) : (
            <section>
              {d.olderError
                ? "Datenabruf wird wiederholt · " + d.olderError
                : "Stundenkurse und Funding werden geprüft"}
            </section>
          )}
        </>
      )}
      {tab === "Zusatztest" && (
        <>
          <section>
            <h2>Hyperliquid · 18.11.2026 – 14.12.2026</h2>
            <Facts
              obj={{
                Tage: (d.extraDays || 0) + " / 27",
                Status: d.extra ? "Abgeschlossen" : "Versiegelt",
                Start: "Neue Konten mit historischen Kursen und Wallet-Rängen",
                Auswertung:
                  "27 Tage · Gesamtrendite und Drawdown ohne Monatshochrechnung",
              }}
            />
            <progress max={27} value={d.extraDays || 0} />
          </section>
          {d.extra && table("Zusätzliche Wallet-Daten", rows(d.extra))}
        </>
      )}
      {tab === "Forward-Test" && (
        <>
          <section>
            <h2>30 Tage · Paper</h2>
            <Facts
              obj={{
                Status: f?.result
                  ? "Abgeschlossen"
                  : f
                    ? "Versiegelt"
                    : "Start nach Zusatztest",
                Tage: (f?.days || 0) + " / 30",
                Start: f ? date(f.start) : "—",
                Ende: f ? date(f.end) : "—",
                Wallets: f?.wallets ?? "—",
                Protokoll: f?.hash.slice(0, 16) || d.digest.slice(0, 16),
              }}
            />
            <progress max={30} value={f?.days || 0} />
          </section>
          {f?.result && table("Forward-Test", rows(f.result))}
        </>
      )}
      {tab === "Forward-Test" && (
        <ReplayCheck
          title="Unabhängiger Kontrolltest"
          component={ForwardStatus}
          periods={false}
        />
      )}
      {tab === "Protokoll" && (
        <section>
          <h2>Marktphase und Streuung</h2>
          <Facts
            obj={{
              Konten:
                "24 auf Hyperliquid · 8 im älteren Kursvergleich · je zur Hälfte mit doppelten Handelskosten",
              Bestätigung:
                "5 Minuten · 50 % Kapital mit 2× oder 3× · 5 % Trailing · maximal 7 Tage",
              Marktfilter:
                "BTC-Richtung über 7 Tage · ab 5 % Tagesbewegung oder bei Gleichstand pausieren neue Copy-Einstiege",
              Mix: "50 $ Copy · 25 $ BTC · 25 $ ETH · getrennte Teilkonten",
              Trend: "BTC folgt der 20-Tage-Richtung",
              Gegenbewegung: "ETH handelt gegen Tagesbewegungen ab 2 %",
              Marktpaar: "Je 50 $ · bei aktivem Filter nur in BTC-Richtung",
              Ausführung:
                "Copy in der Folgeminute · Marktsignale nach UTC-Tagesschluss ab nächster Kerze",
              Kosten:
                "Hyperliquid 0,045 % je Seite · ab 0,04 % Slippage · Funding · 12 $ Betrieb pro Jahr",
              Stress: "Doppelte Gebühren und Basisslippage",
              Grenzen:
                "Bekanntes Archivjahr · feste Coin-Auswahl · mögliche Auswahlverzerrung · Korrelation belegt keine Unabhängigkeit",
              Protokoll: d.digest.slice(0, 16),
            }}
          />
        </section>
      )}
      {tab === "Protokoll" && <SharedResults />}
      {tab === "Protokoll" && (
        <ReplayCheck
          title="Prüfplan und Datenexport"
          component={StudyProtocol}
          periods={false}
        />
      )}
      {tab === "Marktfilter" && (
        <Validation
          view="phase"
          title="Ergebnis nach Marktphase und Richtung"
        />
      )}
      {tab === "Streuung" && (
        <Validation view="coin" title="Einzelne Märkte ausschließen" />
      )}
      {tab === "Mix" && (
        <Validation view="cash" title="Cash-Reserve mit flexiblem Hebel" />
      )}
      {tab === "Forward-Test" && (
        <Validation
          view="forward"
          title="Flexibler Hebel · neuer Wallet-Test"
        />
      )}
      {tab === "Protokoll" && (
        <Validation view="plan" title="Prüfplan für flexible Positionsgrößen" />
      )}
    </>
  );
}
