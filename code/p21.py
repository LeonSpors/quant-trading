"""Private P21 worker. Only public exchange reads and an isolated daily checkpoint."""

import hashlib
import json
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import history_wallet as wallet
import regime
from history import ROOT, read, space, write
from history_wallet import DAY, FIRST, MIN, connect, download
from mirror import load, store
from mirror_data import (
    COINS,
    cohort,
    collect,
    collect_live,
    events,
    funding,
    save_day,
    schema,
)
from p21_engine import ADAPTIVE, BASE, CONF, RULES, alias, fresh, measure, run
from trail import candles
from trail_engine import tick_lookup

TOTAL = 392
REPORT = ROOT / "report.gz"
MANIFEST = ROOT / "manifest.gz"
PLAN = {
    "source": regime.REVISION,
    "start": FIRST,
    "days": TOTAL,
    "split": 365,
    "manifest": "2c019fdd7d675dc315dbd32d0e06e94a8fc84b510d24be5877906c4789692f40",
    "secondary": [ADAPTIVE, "Mix", "Copy + Cash", "Copy + BTC + Cash"],
    "block": 30,
    "warmup": 30,
    "primary": [BASE, CONF],
    "rules": RULES,
    "holdHours": 4,
    "waitMinutes": 5,
    "exitDays": 7,
    "stop": 0.05,
    "fee": 0.00045,
    "slip": 0.0004,
    "annualOps": 12,
    "goal": 0.0618,
    "drawdown": 0.20,
    "coins": COINS,
    "execution": "Folgeminute",
    "forwardDays": 30,
}


def digest(x):
    return hashlib.sha256(
        json.dumps(x, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def protocol():
    src = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(Path(__file__).parent.glob("*.py"))
        if p.name != "p21_test.py"
    }
    return {"plan": PLAN, "code": src, "sha": digest([PLAN, src])}


def eligible(group):
    return {k: v for k, v in group.items() if v[2] >= 4}


def tick_reader(db):
    ticks = tick_lookup(db)

    def after(c, when, tid):
        result = db.execute(
            "select t,px,usd from fills where c=? and (t>? or (t=? and tid>?)) order by t,tid limit 1",
            [c, when, when, tid],
        ).fetchone()
        return result or (None, None, None)

    ticks.after = after
    return ticks


def extract(db, path, day):
    bars, n = collect(db, path, day)
    proxy = {c: {} for c in COINS}
    for c, m, q in db.execute(
        "select c,t//60000,sum(qty)/2 from fills group by 1,2"
    ).fetchall():
        proxy[c][m] = bars[c][m][0] * q
    return bars, n, proxy


def group_events(db, people):
    return events(db, {"accounts": [], "pending": []}, people)


def active_people(groups, people):
    # Keep monitoring queued openings even when a wallet leaves tomorrow's ranking.
    tracked = dict(people)
    for s in groups:
        for sig in s["pending"]:
            tracked.setdefault(sig["e"][0], [None, 0, 0])
    return tracked


def restore(s):
    for item in s["pending"]:
        item["audit"] = s["signals"][item["audit"]["id"]]
    return s


def stats(s, done):
    rows = []
    for rule, a in s["accounts"].items():
        metrics = measure(a["series"], a["dd"], done)
        if done and (s["incidents"] or a["positions"] or not a["closed"]):
            metrics["status"] = "Keine Rangfolge"
        positions = list(a["positions"].values())
        costs = {
            k: v + sum(p[k] for p in positions)
            for k, v in a["costs"].items()
            if k != "gross"
        }
        gross = a["costs"]["gross"] + sum(
            (p["mark"] - p["px"]) * p["q"] for p in positions
        )
        if (
            abs(a["series"][-1] - (100 + gross - sum(costs.values()) - a["ops"])) > 1e-6
            and a["series"][-1] > 0
        ):
            raise ValueError("unreconciled account")
        rows.append(
            dict(
                rule=rule,
                **metrics,
                open=len(positions),
                trades=a["closed"],
                ops=a["ops"],
                gross=gross,
                **costs,
                series=a["series"],
            )
        )
    return rows


def summary(s, done):
    result = {
        "days": s["day"],
        "rows": stats(s, done),
        "gaps": s["gaps"],
        "incidents": s["incidents"],
        "volume": s["volume"],
        "signals": len(s["signals"]),
        "blocked": s["blocked"],
        "stops": len(s["stops"]),
    }
    result["without"] = [
        dict(wallet=alias(k), **measure(a["series"], a["dd"], done), trades=a["closed"])
        for k, a in s["exclusions"].items()
    ]
    contributions = {}
    for trade in s["trades"]:
        if trade["rule"] != CONF:
            continue
        for field in ("coin", "side", "month", "wallet"):
            values = contributions.setdefault(field, {})
            key = trade[field]
            values[key] = values.get(key, 0) + trade["net"]
    result["contributions"] = contributions
    result["paired"] = sum(
        x.get(BASE) == x.get(CONF) == "Einstieg" for x in s["signals"].values()
    )
    result["variantCount"] = (
        len(s["accounts"]) + len(s["exclusions"]) + (3 if s["mix"] else 0)
    )
    result["unresolvedStops"] = sum(
        x["next"] is None or x["nextOpen"] is None for x in s["stops"]
    )
    result["decision"] = (
        "Keine Rangfolge"
        if s["incidents"] or result["unresolvedStops"]
        else "In Arbeit"
        if not done
        else "Unter 30 Tagen"
        if s["day"] < 30
        else "Zu wenig Daten"
        if not result["paired"]
        else next(r["status"] for r in result["rows"] if r["rule"] == CONF)
    )
    mix = s["mix"]
    if mix:
        parts = mix["parts"]
        delta = [
            tuple(v - u for u, v in zip(a, b))
            for a, b in zip([[50, 25, 25]] + parts, parts)
        ]
        down = [d for d in delta if d[0] < 0]
        result["mix"] = dict(
            **measure(mix["series"], mix["dd"], done),
            parts=parts[-1],
            controls={
                k: measure(v["series"], v["dd"], done)
                for k, v in mix["controls"].items()
            },
            losses=len(down),
            lossParts=[sum(d[i] for d in down) for i in range(3)],
            costs=[
                sum(mix["copy"]["costs"][k] for k in ("fees", "slip", "funding"))
                + mix["copy"]["ops"]
            ]
            + [p["cost"] for p in mix["legs"]],
        )
    return result


def detail(s):
    return {
        "signals": list(s["signals"].values()),
        "trades": s["trades"],
        "stops": s["stops"],
        "parts": s["mix"]["parts"] if s["mix"] else [],
    }


def source_file(i, row):
    path = ROOT / f"{i}.parquet"
    if not path.exists():
        wallet.REV = regime.REVISION
        download(row, path.with_suffix(".part"), space)
        path.with_suffix(".part").replace(path)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != row["lfs"]["oid"]:
            path.unlink()
            raise ValueError("archive checksum")
    return path


def replay_day(db, state, rows):
    i = state["days"]
    day = FIRST + DAY * i
    path = source_file(i, rows[i])
    rates = funding(day)
    bars, n, proxy = extract(db, path, day)
    people = eligible(cohort(db, day))
    key = "archive" if i < 365 else "extra"
    s = restore(load(db, key) or fresh(True))
    history = state["history"]
    paired = 30 <= i < 360
    if paired:
        if i % 30 == 0:
            state["fixed"] = people
            pair = [fresh(), fresh()]
        else:
            pair = [restore(a) for a in load(db, "pair")]
    pool = {**(state["fixed"] if paired else {}), **people}
    batch = group_events(db, active_people([s] + (pair if paired else []), pool))
    ticks = tick_reader(db)

    def apply(book, group, last, omit):
        # A frozen cohort retains its original hold metric even after a rank change.
        feed = {
            m: [e[:7] + [group.get(e[0], [None, 0, 0])[2], e[8]] for e in events_at_m]
            for m, events_at_m in batch.items()
        }
        run(
            book,
            day // MIN,
            feed,
            group,
            bars,
            rates,
            history,
            ticks,
            last,
            omit,
            proxy,
        )

    done = i in (364, 391)
    apply(s, people, done, True)
    if paired:
        for book, group in zip(pair, [people, state["fixed"]]):
            apply(book, group, i % 30 == 29, False)
        if i % 30 == 29:
            state["blocks"].append(
                {
                    "start": day - DAY * 29,
                    "wallets": len(state["fixed"]),
                    "daily": stats(pair[0], True),
                    "fixed": stats(pair[1], True),
                    "incidents": [x["incidents"] for x in pair],
                }
            )
    for c, h in history.items():
        history[c] = (h + [bars[c][max(bars[c])][3]])[-21:]
    state["sources"].append(
        {
            "day": day,
            "path": rows[i]["path"],
            "sha": rows[i]["lfs"]["oid"],
            "funding": digest(rates),
            "wallets": len(people),
            "cohort": digest(sorted(people)),
            "fills": n,
        }
    )
    state["days"] += 1
    state["fills"] += n
    state[key] = summary(s, done)
    db.execute("begin")
    save_day(db, day, path)
    if paired:
        store(db, "pair", pair)
    store(db, key, s)
    store(db, "p21", state)
    db.execute("commit")
    path.unlink()


def release(db, state):
    report = {k: v for k, v in state.items() if k not in ("fixed", "history")}
    report["protocol"] = protocol()
    report["stamp"] = int(time.time() * 1000)
    for key in ("archive", "extra"):
        if key in state:
            report[key]["details"] = detail(load(db, key))
    write(REPORT, report)


def lock(db, state, now):
    f = load(db, "sealed21")
    if f:
        return f
    people = eligible(cohort(db, FIRST + TOTAL * DAY))
    if not people:
        raise ValueError("empty forward cohort")
    start = (now // DAY + 1) * DAY
    f = {
        "start": start,
        "end": start + 30 * DAY,
        "people": people,
        "book": fresh(),
        "hash": digest([state["hash"], start, people]),
    }
    store(db, "sealed21", f)
    return f


def forward(db, state, now):
    f = lock(db, state, now)
    if f["hash"] != digest([state["hash"], f["start"], f["people"]]):
        raise ValueError("forward protocol mismatch")
    s = restore(f["book"])
    day = f["start"] + s["day"] * DAY
    state["forward"] = {
        "start": f["start"],
        "end": f["end"],
        "days": s["day"],
        "wallets": len(f["people"]),
        "hash": f["hash"],
    }
    if day == f["end"] and now >= f["end"]:
        state["forward"]["result"] = summary(s, True)
        state["forward"]["result"]["details"] = detail(s)
        state["forward"]["sources"] = f["sources"]
        return "complete"
    if day >= f["end"]:
        return "waiting"
    last = db.execute("select max(start_ms) from windows").fetchone()[0]
    at = day if last is None else last + 15 * MIN
    if at < day + DAY:
        if now < at + 25 * MIN:
            return "waiting"
        collect_live(db, at, f["people"])
        return "collect"
    db.execute("create or replace temp view fills as select * from live")
    batch = group_events(db, f["people"])
    bars = candles(day)
    rates = funding(day)
    run(s, day // MIN, batch, f["people"], bars, rates, {}, final=s["day"] == 29)
    f.setdefault("sources", []).append(digest([bars, batch, rates]))
    db.execute("begin")
    store(db, "sealed21", f)
    db.execute("delete from live")
    db.execute("commit")
    return "advance"


def process():
    space()
    with connect(ROOT) as db:
        schema(db)
        db.execute("set enable_progress_bar=false")
        state = load(db, "p21") or {
            "days": 0,
            "fills": 0,
            "history": {"BTC": [], "ETH": []},
            "blocks": [],
            "sources": [],
            "hash": protocol()["sha"],
        }
        if state["hash"] != protocol()["sha"]:
            raise ValueError("protocol changed")
        if state["days"] < TOTAL:
            if not MANIFEST.exists():
                write(MANIFEST, regime.sources())
            rows = read(MANIFEST)
            if (
                digest([(r["path"], r["size"], r["lfs"]["oid"]) for r in rows])
                != PLAN["manifest"]
            ):
                raise ValueError("unexpected source manifest")
            replay_day(db, state, rows)
            phase = "archive"
        else:
            phase = forward(db, state, int(time.time() * 1000))
        if phase != "collect":
            release(db, state)
        return phase


def baseline():
    """Public research summaries only. Never read a sealed test database."""
    data = {}
    for service, port in (("regime", 8779), ("selection", 8778), ("trailing", 8777)):
        with urllib.request.urlopen(
            f"http://{service}:{port}/{service}", timeout=6
        ) as res:
            data[service] = json.load(res)
    if any(v["archive"]["days"] != 365 for v in data.values()):
        raise ValueError("archive incomplete")
    rows = []
    for service, report in data.items():
        for r in report["archive"]["rows"]:
            if r["case"] != "Folgeminute":
                continue
            if service == "trailing" and (r["lev"] != 1 or r["mix"]):
                continue
            if service == "selection" and (
                r["lev"] != 2 or r["rule"] not in ("Referenz", "Bestätigung")
            ):
                continue
            name = r.get("name", r.get("rule", "Trailing")) + " " + str(r["lev"]) + "×"
            if service == "selection" and name == CONF:
                if r["series"] != next(x["series"] for x in rows if x["rule"] == CONF):
                    raise ValueError("paired archive mismatch")
                continue
            rows.append(
                {
                    "rule": name,
                    "series": r["series"],
                    "net": r["net"],
                    "monthly": r["monthly"],
                    "dd": r.get("ddMax", r.get("minuteDD")),
                    "trades": r.get("trades", r.get("closed")),
                    "source": service,
                }
            )
    extra = data["regime"].get("extra")
    return {
        "rows": rows,
        "stamp": int(time.time() * 1000),
        "extra": [
            {k: r[k] for k in ("name", "lev", "net", "ddMax", "trades")}
            for r in (extra or {}).get("rows", [])
            if r["case"] == "Folgeminute"
        ],
        "tests": {
            n: {
                k: r["forward"][k]
                for k in ("days", "wallets", "start", "end", "hash")
                if k in r["forward"]
            }
            for n, r in data.items()
            if r.get("forward")
        },
    }


def supervise():
    while True:
        try:
            subprocess.run(
                [sys.executable, "-B", "-u", __file__, "day"], timeout=2400, check=True
            )
            mode = (ROOT / "phase").read_text()
            status.update(mode=mode, error=None)
            if mode == "complete":
                return
            if mode == "waiting":
                time.sleep(120)
        except (OSError, subprocess.SubprocessError):
            traceback.print_exc()
            status.update(error="Import pausiert · automatischer Neuversuch")
            time.sleep(180)


def refresh():
    while True:
        try:
            status.update(baseline=baseline(), baselineError=False)
        except (OSError, ValueError, KeyError, TypeError, StopIteration):
            status.update(baselineError=True)
        time.sleep(180)


status = {"mode": "archive", "error": None}


class API(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            payload = {"ok": True}
        elif self.path in ("/p21/data", "/p21/export"):
            payload = (
                read(REPORT) if REPORT.exists() else {"days": 0, "protocol": protocol()}
            )
            payload.update(status)
            if self.path == "/p21/data":
                payload.pop("sources", None)
                for key in ("archive", "extra"):
                    section = payload.get(key, {})
                    if "details" in section:
                        details = section.pop("details")
                        section["recent"] = details["trades"][-15:]
                        section["entries"] = details["signals"][-25:]
                        section["crossings"] = details["stops"][-15:]
        else:
            return self.send_error(404)
        raw = json.dumps(payload, allow_nan=False, separators=(",", ":")).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "private, no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    if sys.argv[1:] == ["day"]:
        phase = process()
        (ROOT / "phase").write_text(phase)
    else:
        threading.Thread(target=refresh, daemon=True).start()
        threading.Thread(target=supervise, daemon=True).start()
        ThreadingHTTPServer(("0.0.0.0", 8780), API).serve_forever()
