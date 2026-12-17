"""Private validation service with its own DuckDB, immutable trials and no order API."""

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

import regime
from history import ROOT, read, space, write
from history_wallet import DAY, FIRST, MIN, connect, rank, save_scores
from mirror import load, store
from mirror_data import (
    COINS,
    cohort,
    collect,
    collect_live,
    funding,
    info,
    save_day,
    schema,
)
from p21 import PLAN as ARCHIVE
from p21 import digest, eligible, source_file
from p22_engine import (
    BASE,
    CORE,
    FLEX,
    RULES,
    book,
    choose,
    concentration,
    replay,
    report,
)
from trail import candles

REPORT = ROOT / "validation.gz"
MANIFEST = ROOT / "sources.gz"
PLAN = {
    "source": ARCHIVE["source"],
    "manifest": ARCHIVE["manifest"],
    "start": FIRST,
    "days": 392,
    "split": 365,
    "coins": COINS,
    "rules": RULES,
    "train": 60,
    "test": 30,
    "warmup": 30,
    "walletWindow": 30,
    "repeatScale": 0.5,
    "ddSteps": [[0.10, 0.50], [0.15, 0.25]],
    "forwardDays": 30,
    "poolLimit": 24,
    "forwardRules": CORE,
    "primary": FLEX,
    "control": BASE,
    "score": "compounded return minus worst block drawdown",
    "execution": "Folgeminute",
    "confirmation": 5,
    "goal": 0.0618,
    "drawdown": 0.20,
}


def protocol():
    code = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in Path(__file__).parent.glob("*.py")
    }
    return {"plan": PLAN, "code": code, "sha": digest([PLAN, code])}


def coverage(bars, day, market=None):
    rows = {}
    for c in COINS:
        other = silent = zero = 0
        for m in range(day // MIN, (day + DAY) // MIN):
            if m in bars[c]:
                zero += int(not bars[c][m][4])
            elif market is not None and m in market:
                other += 1
            else:
                silent += 1
        rows[c] = {"other": other, "silent": silent, "zero": zero}
    return rows


def compact(s):
    return [{k: v for k, v in x.items() if k != "series"} for x in report(s)["rows"]]


def history_day(db, state):
    i = state["days"]
    day = FIRST + DAY * i
    if not MANIFEST.exists():
        write(MANIFEST, regime.sources())
    rows = read(MANIFEST)
    if (
        digest([(r["path"], r["size"], r["lfs"]["oid"]) for r in rows])
        != PLAN["manifest"]
    ):
        raise ValueError("unexpected archive manifest")
    row = rows[i]
    path = source_file(i, row)
    rates = funding(day)
    bars, count = collect(db, path, day)
    # Use the entire pinned file, including markets outside the watchlist.
    market = {
        r[0]
        for r in db.execute(
            "select distinct epoch_ms(timestamp)//60000 from read_parquet(?)",
            [str(path)],
        ).fetchall()
    }
    gaps = coverage(bars, day, market)
    people = eligible(cohort(db, day))
    key = "archive" if i < 365 else "extra"
    s = load(db, key) or book(RULES)
    if s["days"] != i - (365 if key == "extra" else 0):
        raise ValueError("non-consecutive archive")
    runs = [(s, people, i in (364, 391))]
    block = None
    if 30 <= i < 360:
        if i % 30 == 0:
            block = {
                "start": day,
                "people": people,
                "daily": book(CORE),
                "fixed": book([BASE, FLEX]),
                "train": choose(state["blocks"]),
            }
        else:
            block = load(db, "block")
        runs.extend(
            [
                (block["daily"], people, i % 30 == 29),
                (block["fixed"], block["people"], i % 30 == 29),
            ]
        )
    replay(db, runs, day, bars, rates, state["btc"])
    state["btc"] = (state["btc"] + [bars["BTC"][max(bars["BTC"])][3]])[-8:]
    if block and i % 30 == 29:
        state["blocks"].append(
            {
                "start": block["start"],
                "wallets": len(block["people"]),
                "daily": compact(block["daily"]),
                "fixed": compact(block["fixed"]),
                "train": block["train"],
            }
        )
    state["sources"].append(
        {
            "day": day,
            "path": row["path"],
            "sha": row["lfs"]["oid"],
            "funding": digest(rates),
            "wallets": len(people),
            "cohort": digest(sorted(people)),
            "fills": count,
            "gaps": gaps,
        }
    )
    state["days"] += 1
    state["fills"] += count
    state[key] = report(s, True)
    db.execute("begin")
    save_day(db, day, path)
    if block:
        store(db, "block", block)
    store(db, key, s)
    store(db, "study", state)
    db.execute("commit")
    path.unlink()


def lock(db, state, now):
    f = load(db, "sealed")
    if f:
        return f
    last = FIRST + 392 * DAY
    ranked = cohort(db, last)
    ids, _ = rank(db, last)
    pool = {}
    for group in (eligible(ranked), ranked):
        for uid in map(str, ids):
            if uid in group and len(pool) < PLAN["poolLimit"]:
                pool.setdefault(uid, group[uid])
    fixed = eligible(pool)
    if not fixed:
        raise ValueError("empty fixed control")
    start = (now // DAY + 1) * DAY
    f = {
        "start": start,
        "end": start + 30 * DAY,
        "pool": pool,
        "fixed": fixed,
        "days": 0,
        "daily": book(CORE),
        "control": book([BASE, FLEX]),
        "sources": [],
        "btc": [],
        "hash": digest([state["hash"], start, pool, fixed]),
    }
    store(db, "sealed", f)
    return f


def forward(db, state, now):
    f = lock(db, state, now)
    if f["hash"] != digest([state["hash"], f["start"], f["pool"], f["fixed"]]):
        raise ValueError("forward seal")
    day = f["start"] + f["days"] * DAY
    public = state["forward"] = {
        "start": f["start"],
        "end": f["end"],
        "days": f["days"],
        "pool": len(f["pool"]),
        "fixed": len(f["fixed"]),
        "hash": f["hash"],
    }
    if day >= f["end"]:
        if now < f["end"]:
            return "waiting"
        public.update(
            result=report(f["daily"], True),
            control=report(f["control"], True),
            sources=f["sources"],
        )
        return "complete"
    if now < day:
        return "waiting"
    last = db.execute("select max(start_ms) from windows").fetchone()[0]
    at = day if last is None else last + 15 * MIN
    if at < day + DAY:
        if now < at + 25 * MIN:
            return "waiting"
        collect_live(db, at, f["pool"])
        return "collect"
    if (
        at != day + DAY
        or db.execute(
            "select count(*) from windows where start_ms>=? and start_ms<?",
            [day, day + DAY],
        ).fetchone()[0]
        != 96
    ):
        raise ValueError("incomplete windows")
    if not f["btc"]:
        raw = info(
            type="candleSnapshot",
            req={
                "coin": "BTC",
                "interval": "1d",
                "startTime": day - 8 * DAY,
                "endTime": day - 1,
            },
        )
        closes = {x["t"]: float(x["c"]) for x in raw if x["t"] < day}
        f["btc"] = [closes[t] for t in range(day - 8 * DAY, day, DAY)]
    # Only observations strictly before this day in the frozen pool may affect rank.
    records = db.execute(
        """select uid,sum(pnl)/sqrt(sum(n)) score,median(hold)
        from scores where day>=? and day<? and uid in (select unnest(?::ubigint[]))
        group by uid having count(*)>=5 and sum(n)>=20 order by score desc,uid""",
        [day - 30 * DAY, day, [int(k) for k in f["pool"]]],
    ).fetchall()
    people = {
        str(uid): f["pool"][str(uid)]
        for uid, score, h in records
        if score > 0 and (h or 0) >= 4
    }
    db.execute("create or replace temp view fills as select * from live")
    bars = candles(day)
    rates = funding(day)
    done = f["days"] == 29
    replay(
        db,
        [(f["daily"], people, done), (f["control"], f["fixed"], done)],
        day,
        bars,
        rates,
        f["btc"],
    )
    fills = db.execute("select * from live order by t,tid,uid,c").fetchall()
    f["sources"].append(
        {
            "day": day,
            "sha": digest([bars, rates, fills, f["btc"]]),
            "wallets": len(people),
            "cohort": digest(sorted(people)),
            "fills": len(fills),
            "gaps": coverage(bars, day),
        }
    )
    f["btc"] = f["btc"][1:] + [bars["BTC"][max(bars["BTC"])][3]]
    f["days"] += 1
    db.execute("begin")
    save_scores(db, day)
    store(db, "sealed", f)
    db.execute("delete from live")
    db.execute("commit")
    return "advance"


def process():
    space()
    with connect(ROOT) as db:
        schema(db)
        db.execute("set enable_progress_bar=false")
        protocol_data = protocol()
        state = load(db, "study") or {
            "days": 0,
            "fills": 0,
            "btc": [],
            "blocks": [],
            "sources": [],
            "hash": protocol_data["sha"],
        }
        if state["hash"] != protocol_data["sha"]:
            raise ValueError("protocol changed")
        if state["days"] < 392:
            history_day(db, state)
            mode = "archive" if state["days"] <= 365 else "extra"
        else:
            mode = forward(db, state, int(time.time() * 1000))
        if mode != "collect":
            data = {k: v for k, v in state.items() if k != "btc"}
            write(
                REPORT,
                dict(
                    **data,
                    protocol=protocol_data,
                    mode=mode,
                    stamp=int(time.time() * 1000),
                ),
            )
        return mode


def compare(d, reference):
    shared = list(zip(d["sources"], reference["sources"]))
    mismatches = sum(
        any(x[k] != y[k] for k in ("day", "sha", "funding", "cohort", "fills"))
        for x, y in shared
    )
    matches = []
    for period in ("archive", "extra"):
        if period not in d or period not in reference:
            continue
        for rule, label in [(BASE, BASE), (FLEX, "Bestätigung flexibel")]:
            x = next(r for r in d[period]["rows"] if r["rule"] == rule)
            y = next(r for r in reference[period]["rows"] if r["rule"] == label)
            pairs = list(zip(x["series"][1:], y["series"][1:]))
            matches.append(
                {
                    "period": period,
                    "rule": rule,
                    "days": len(pairs),
                    "different": sum(abs(a - b) > 1e-6 for a, b in pairs),
                }
            )
    trades = reference["archive"]["details"]["trades"]
    return {
        "days": len(shared),
        "different": mismatches,
        "checks": matches,
        "hash": reference["hash"],
        "archiveDays": reference["archive"]["days"],
        "stamp": reference["stamp"],
        "analysis": concentration([t for t in trades if t["rule"] == BASE]),
    }


def refresh():
    global comparison
    while True:
        try:
            if REPORT.exists():
                with urllib.request.urlopen(
                    "http://p21:8780/p21/export", timeout=8
                ) as response:
                    comparison = compare(read(REPORT), json.load(response))
        except (OSError, ValueError, KeyError, StopIteration):
            comparison = None
        time.sleep(45 if comparison else 10)


def supervise():
    global failed
    while True:
        try:
            subprocess.run(
                [sys.executable, "-B", "-u", __file__, "day"], timeout=2400, check=True
            )
            failed = False
            mode = (ROOT / "phase").read_text()
            if mode == "complete":
                return
            if mode == "waiting":
                time.sleep(120)
        except (OSError, subprocess.SubprocessError):
            traceback.print_exc()
            failed = True
            time.sleep(180)


def dashboard(full):
    d = (
        read(REPORT)
        if REPORT.exists()
        else {
            "days": 0,
            "mode": "archive",
            "protocol": protocol(),
            "sources": [],
            "blocks": [],
        }
    )
    d.update(
        error="Import pausiert · automatischer Neuversuch" if failed else None,
        comparison=comparison,
    )
    d["coverage"] = {
        c: {
            k: sum(day["gaps"][c][k] for day in d["sources"])
            for k in ("silent", "other", "zero")
        }
        for c in COINS
    }
    if not full:
        d.pop("sources")
        for period in ("archive", "extra"):
            if period in d:
                d[period].pop("trades")
        if d.get("forward", {}).get("result"):
            for name in ("result", "control"):
                d["forward"][name].pop("trades")
    return d


failed = False
comparison = None


class API(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            payload = {"ok": True, "importError": failed}
        elif self.path in ("/p22/data", "/p22/export"):
            payload = dashboard(self.path.endswith("export"))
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
        (ROOT / "phase").write_text(process())
    else:
        threading.Thread(target=supervise, daemon=True).start()
        threading.Thread(target=refresh, daemon=True).start()
        ThreadingHTTPServer(("0.0.0.0", 8781), API).serve_forever()
