"""Isolated historical and sealed prospective copy research, with atomic daily commits."""

import gzip
import hashlib
import json
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import history_wallet as wallet
from history import ROOT, space
from mirror_data import (
    bybit,
    cohort,
    collect,
    collect_live,
    events,
    funding,
    future,
    save_day,
    schema,
)
from mirror_engine import HOLDS, RULES, VENUES, initial, run_day, settings
from smart_rules import DAY

MIN = 60000
N = 365
SPLIT = 273
BLIND = 30
status = {}
mutex = threading.Lock()


def publish(**values):
    with mutex:
        status.update(values, stamp=int(time.time() * 1000))


def protocol(config):
    files = [
        "mirror.py",
        "mirror_data.py",
        "mirror_engine.py",
        "history_wallet.py",
        "smart_rules.py",
        "history.py",
    ]
    plan = {
        "fees": config,
        "rules": RULES,
        "holds": HOLDS,
        "archive": wallet.REV,
        "split": SPLIT,
        "blind": BLIND,
        "files": {
            f: hashlib.sha256(Path(__file__).with_name(f).read_bytes()).hexdigest()
            for f in files
        },
    }
    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()


def store(db, kind, data):
    db.execute(
        "insert or replace into checkpoint values (?,?)",
        [kind, gzip.compress(json.dumps(data, allow_nan=False).encode(), 1)],
    )


def load(db, kind):
    row = db.execute("select payload from checkpoint where kind=?", [kind]).fetchone()
    return json.loads(gzip.decompress(row[0])) if row else None


def summary(a):
    rows = a["curve"]
    equity = [100] + [r[0] for r in rows]
    rolling = [
        equity[j] / equity[j - 30] - 1
        for j in range(30, len(equity))
        if equity[j - 30] > 0
    ]
    return {
        **{k: v for k, v in a.items() if k not in ("position", "curve")},
        "open": bool(a["position"]),
        "net": a["balance"] - 100,
        "cost": a["fees"] + a["slip"] + a["funding"] + a["gas"] + a["ops"],
        "monthly": sum(rolling) / len(rolling) if rolling else None,
        "goal": sum(v >= 0.0618 for v in rolling) / len(rolling) if rolling else None,
        "curve": [round(v, 5) for v in equity],
    }


def snapshot(state):
    book = state["book"]
    rows = [summary(a) for a in book["accounts"]]
    for a, b in zip(rows, state["free"]["accounts"]):
        a["free"] = b["balance"] - 100
    if state["days"] == N and "holdout" in state:
        for a, b in zip(rows, state["holdout"]["accounts"]):
            a["holdout"] = summary(b)
    return {
        "days": state["days"],
        "fills": state["fills"],
        "ranked": state["ranked"],
        "events": book["events"],
        "gaps": book["gaps"],
        "rows": rows,
        "latest": book["latest"],
        "seconds": state.get("seconds"),
    }


def fresh():
    return {"free": initial(), "book": initial(), "days": 0, "fills": 0, "ranked": 0}


def baseline(db, state, day, people, markets, final):
    book = state["free"]
    run_day(
        book,
        day // MIN,
        events(db, book, people),
        people,
        markets,
        {
            c: dict.fromkeys(range(day // MIN, day // MIN + 1440, 60), 0.0)
            for c in wallet.COINS
        },
        {"annual": 0, "gas": 0, "free": True},
        final,
    )


def archive(db, state, config):
    publish(history=snapshot(state))
    if state["days"] == N:
        return
    file = ROOT / "source.parquet"
    for row in wallet.manifest()[state["days"] :]:
        started = time.monotonic()
        index = state["days"]
        day = wallet.FIRST + index * DAY
        file.unlink(missing_ok=True)
        space()
        publish(stage="Funding", day=day)
        rates = funding(day)
        eu = bybit(day)
        people = cohort(db, day)
        publish(stage="Download")
        wallet.download(row, file, space)
        publish(stage="Positionen")
        bars, n = collect(db, file, day)
        book = state["book"]
        batch = events(db, book, people)
        markets = dict(zip(VENUES, [eu, bars]))
        book["gaps"] += sum(1440 - len(b) for b in bars.values())
        publish(stage="Replay")
        run_day(book, day // MIN, batch, people, markets, rates, config, index == N - 1)
        baseline(db, state, day, people, markets, index == N - 1)
        if index >= SPLIT:
            if index == SPLIT:
                state["holdout"] = initial()
            test = state["holdout"]
            run_day(
                test,
                day // MIN,
                events(db, test, people),
                people,
                markets,
                rates,
                config,
                index == N - 1,
            )
        db.execute("begin")
        save_day(db, day, file)
        state.update(
            days=index + 1,
            fills=state["fills"] + n,
            ranked=len(people),
            seconds=round(time.monotonic() - started),
        )
        store(db, "history", state)
        db.execute("commit")
        file.unlink()
        publish(history=snapshot(state), stage="Gespeichert")
        time.sleep(2)


def forward(db, config):
    state = load(db, "forward")
    if not state:
        state = fresh()
        people = cohort(db, wallet.FIRST + N * DAY)
        if not people:
            raise ValueError("empty cohort")
        start = (int(time.time() * 1000) // DAY + 1) * DAY
        state.update(start=start, people=people, ranked=len(people))
        store(db, "forward", state)
    while True:
        day = state["start"] + state["days"] * DAY
        publish(
            stage="Blindtest" if state["days"] < BLIND else "Fertig",
            forward={
                "start": state["start"],
                "days": state["days"],
                "ranked": state["ranked"],
                "end": state["start"] + BLIND * DAY,
                "result": snapshot(state) if state["days"] == BLIND else None,
            },
        )
        if state["days"] >= BLIND:
            time.sleep(86400)
            continue
        cursor = db.execute("select max(start_ms) from windows").fetchone()[0]
        at = day if cursor is None else cursor + 15 * MIN
        if at < day + DAY and int(time.time() * 1000) >= at + 20 * MIN:
            collect_live(db, at, state["people"])
            continue
        if at < day + DAY:
            time.sleep(300)
            continue
        space()
        markets, n = future(db, day)
        book = state["book"]
        book["gaps"] += sum(1440 - len(b) for b in markets[VENUES[1]].values())
        run_day(
            book,
            day // MIN,
            events(db, book, state["people"]),
            state["people"],
            markets,
            funding(day),
            config,
            state["days"] == BLIND - 1,
        )
        baseline(db, state, day, state["people"], markets, state["days"] == BLIND - 1)
        state.update(days=state["days"] + 1, fills=state["fills"] + n)
        db.execute("begin")
        db.execute("delete from live")
        store(db, "forward", state)
        db.execute("commit")


def worker():
    config = settings()
    digest = protocol(config)
    publish(config=config, digest=digest, start=wallet.FIRST)
    while True:
        try:
            with wallet.connect(ROOT) as db:
                schema(db)
                if load(db, "plan") not in (None, digest):
                    raise ValueError("protocol changed")
                store(db, "plan", digest)
                publish(error=None, stage="Archiv")
                archive(db, load(db, "history") or fresh(), config)
                db.execute("drop table if exists fills")
                forward(db, config)
        except Exception as exc:  # noqa: BLE001 - retry from the last committed day
            traceback.print_exc()
            publish(error=type(exc).__name__)
            time.sleep(180)


class Handler(BaseHTTPRequestHandler):
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True

    def do_GET(self):
        if self.path == "/health":
            raw = b'{"ok":true}'
        elif self.path == "/mirror":
            with mutex:
                data = status.copy()
            raw = json.dumps(data, allow_nan=False, separators=(",", ":")).encode()
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    threading.Thread(target=worker, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", 8775), Handler).serve_forever()
