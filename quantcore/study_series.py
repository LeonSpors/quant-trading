"""Fixed experiments. Persist each chronological step and its parent identity."""

import json
import copy
import time
from pathlib import Path
from .history import DAY, digest
from .intraday import read_pack, END
from .development_sources import atomic, inputs, CACHE
from .study_execution import historical_book
from .execution import ACCOUNTS

ASSETS = ("BTC", "ETH")


def register(root, rule, variants, files):
    method = digest(rule,variants,*[Path(__file__).with_name(f).read_text(encoding="utf-8")
                    for f in (*files,"study_series.py","study_execution.py","execution.py","primary.py")])
    path = root/(rule+"-"+method+".json")
    if not path.exists():
        atomic(path,dict(method=method, registered=time.time_ns()//1000000, variants=variants))
    return json.loads(path.read_bytes())


def catalog(root, paired):
    result = {}
    for path in root.glob("[0-9]*-*.json"):
        item = json.loads(path.read_bytes())
        if item["day"] >= END or item["stream"].endswith("/spot") and not paired:
            continue
        result.setdefault(item["day"],{})[item["stream"]] = (item["sha"],path)
    return {d:parts for d,parts in result.items() if len(parts)==(4 if paired else 2)}


def events(parts, day, markets):
    ticks = []
    coverage = 1
    for s,(_,path) in parts.items():
        books, trades = read_pack(path)
        coverage = min(coverage,len(books)/8640)
        ticks.extend((t,2,s,levels) for t,levels in books)
        if not s.endswith("/spot"):
            ticks.extend((t,1,s,p) for t,p in trades)
            payments = markets[s][1].get(day,[])
            if not payments:
                coverage = 0
            ticks.extend((day*DAY+i*DAY//len(payments),0,s,r) for i,r in enumerate(payments))
    return sorted(ticks,key=lambda x:x[:3]), coverage


def begin(engine, day=None):
    if day is not None and engine.data.get("utc")==day:
        return engine.data["opening"]
    s = engine.s
    engine.data.update(closed=[],gaps=0,fills=0,rejected={})
    opening = dict(equity=float(s["equity"]),fees=float(s["fees"]),funding=float(s["funding"]),
                   spread=float(s["spread"]),active=bool(engine.positions),worst=0)
    engine.data.update(utc=day,opening=opening)
    return opening


def finish(e, start):
    s = e.s
    equity = float(s["equity"])
    fee = float(s["fees"])-start["fees"]
    funding = float(s["funding"])-start["funding"]
    spread = float(s["spread"])-start["spread"]
    gain = equity-start["equity"]
    return dict(net=gain/start["equity"],gross=(gain+fee-funding+spread)/start["equity"],
                fees=fee, funding=funding, spread=spread, closed=e.data["closed"],
                worst=start["worst"], fills=e.data["fills"], gaps=e.data["gaps"],
                active=start["active"] or bool(e.data["fills"]), halted=e.status()["halted"],
                flat=not e.positions and not e.data["pending"], rejected=e.data["rejected"])


def process(root, rule, variants, module, replay):
    spec = register(root,rule,variants,[module])
    path = root/(rule+"-series.json")
    series = json.loads(path.read_bytes()) if path.exists() else {}
    if series.get("method") != spec["method"]:
        series = dict(spec,days={})
    days = series["days"]
    files = catalog(root,rule=="C")
    markets = None
    changed = 0
    for d,parts in sorted(files.items()):
        prior = days.get(str(d-1))
        if prior and prior["coverage"] < .99:
            prior = None
        identity = digest(spec["method"],prior["id"] if prior else None,d,
                          sorted((s,v[0]) for s,v in parts.items()))
        if days.get(str(d),{}).get("id")==identity:
            continue
        if markets is None:
            markets = inputs(Path("/development"), CACHE)
        ticks,coverage = events(parts,d,markets)
        result = {}
        for account in ACCOUNTS:
            if not account.startswith("Bybit/"):
                continue
            states = copy.deepcopy(prior["accounts"][account]["states"]) if prior else {}
            result[account] = replay(account,d,markets,ticks,states)
        days[str(d)] = dict(id=identity, coverage=coverage, accounts=result,
                            parent=prior["id"] if prior else None)
        changed += 1
        if changed >= 2:
            break
    if changed or not path.exists() or series.get("method") != spec["method"]:
        series["stamp"] = time.time_ns()//1000000
        atomic(path,series)
    return series
