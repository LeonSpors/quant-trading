"""Private prospective study evaluator. No trading connections or live stage."""

import json
from datetime import date, timedelta
import sys
import time
from collections import Counter
from contextlib import closing
from pathlib import Path

from p28.feeds import HOUR
from .development_sources import atomic
from .execution import ACCOUNTS
from .handoff import approved, VERSION
from .study_warmup import seed
from .intraday import CRASH
from .history import DAY, digest, reader
from .lifecycle import GATES
from .study_observed import PRIMARY, VARIANTS, STRESS, streams, events, consume
from .validation_stats import SCENARIOS, evaluate, metrics, sharpe
from .validator import trial_population
from .workload import deployment

ROOT, LAB = Path("/data"), Path("/lab")
SCOPES = [(a,r) for a in ACCOUNTS for r in PRIMARY]
METHOD = digest(VERSION, PRIMARY, VARIANTS, *[Path(__file__).with_name(f+".py").read_text(encoding="utf-8")
    for f in ("study_warmup","study_observed","study_review","study_series","study_execution","study_trend",
              "study_wallet","study_carry","validation_stats")])
TARGET = next(c.limit for c in GATES["BACKTEST"] if c.key=="days")
CAP = TARGET*7//10
INDEPENDENT = TARGET-CAP
FORWARD = next(c.limit for c in GATES["FORWARD_VALIDATION"] if c.key=="paper_days")


def load(path):
    return json.loads(path.read_bytes())


def extract(rule,row):
    names = (PRIMARY[rule],*STRESS)
    results = row["results"]
    selected = [results[n] for n in names]
    return dict(day=row["day"],causal=True, verified=bool(row["verified"] and all(
        x["ready"] and not x["gaps"] for x in selected)),**dict(zip(SCENARIOS,selected)))


def historical(lab):
    result = {}
    for rule in ("A","C"):
        data = load(lab/(rule+"-series.json"))
        for account in ACCOUNTS:
            if not account.startswith("Bybit/"):
                continue
            rows = []
            for d,item in sorted(data["days"].items(),key=lambda x:int(x[0])):
                values = item["accounts"][account]["results"]
                rows.append(dict(day=int(d),results=values,verified=item["coverage"]>=.99,
                                 coverage=item["coverage"],parent=item["parent"],id=item["id"]))
            result[account,rule] = rows
    return result


def eligible(rule,stats):
    evidence = stats["evidence"]
    historical = stats.get("development",0)
    unseen = stats.get("prospective",0)
    return (0<=historical<=CAP and unseen>=INDEPENDENT
            and historical+unseen==evidence.get("days")
            and stats["stage_reached"]=="PAPER" and approved(evidence,rule)
            and stats["validation"].get("net",0)>0 and stats["validation"]["trades"]>0)


def assess(history,observed):
    # Exposed, discontinuous archive segments are independent development comparisons.
    # Only a complete, flat chronological prefix may precede the prospective account.
    samples,history_size,comparisons,issues = {},{},{},{}
    trials = trial_population({})
    for account,rule in SCOPES:
        key = account,rule
        archive = history.get(key,[])
        current = observed.get(key,[])
        comparisons[key] = {}
        for v in VARIANTS[rule]:
            path = [r["results"][v] for r in archive+current if r["results"][v]["ready"]]
            trials.append(sharpe([x["net"] for x in path]) or 0)
            comparisons[key][v] = dict(metrics(path),active=sum(x["active"] for x in path),
                                        halted=sum(x["halted"] for x in path))
        prefix = []
        last_flat = 0
        previous = None
        reasons = issues[key] = Counter()
        for i,row in enumerate(archive):
            if len(prefix)>=CAP:
                reasons["surplus"] = len(archive)-i
                break
            if not previous:
                if not row["verified"]:
                    reasons["start"] += 1
                    continue
                if row["day"] == CRASH and (i+1 == len(archive) or archive[i+1]["day"] != CRASH+1):
                    reasons["stress"] += 1
                    continue
            elif row["day"] != previous["day"]+1:
                reasons["missing"] += row["day"]-previous["day"]-1
                break
            if row["parent"] != (previous["id"] if previous else None):
                reasons["chain"] += 1
                break
            item = extract(rule,row)
            if not item["verified"]:
                reasons["quality"] += 1
                break
            previous = row
            prefix.append(item)
            if all(item[v]["flat"] for v in SCENARIOS):
                last_flat = len(prefix)
        reasons["open"] = len(prefix)-last_flat
        prefix = prefix[:last_flat]
        history_size[key] = len(prefix)
        start = next((i for i,r in enumerate(current) if all(
            r["results"][v]["ready"] for v in (PRIMARY[rule],*STRESS))),len(current))
        unseen = [extract(rule,r) for r in current[start:]]
        for a,b in zip(unseen,unseen[1:]):
            if b["day"]!=a["day"]+1:
                b["verified"] = False
                reasons["interruption"] += 1
        samples[key] = prefix+unseen
        if any(a["day"]>=b["day"] for a,b in zip(samples[key],samples[key][1:])):
            raise ValueError("duplicate or overlapping study days")
    reports = {}
    for account,rule in SCOPES:
        key = account,rule
        stats = evaluate(rule,samples[key],trials,history_size[key])
        selected = [item["base"] for item in samples[key]]
        historical_rows = history.get(key,[])
        stats.update(exclusions=dict(issues[key]),primary=PRIMARY[rule],development=history_size[key],
                     archive_days=len(historical_rows),bad_days=sum(not x["verified"] for x in historical_rows),
                     prospective=len(samples[key])-history_size[key], comparisons=comparisons[key],
                     active=sum(x["active"] for x in selected), halted=sum(x["halted"] for x in selected),
                     planned=sum(len(v) for v in VARIANTS.values())*len(ACCOUNTS))
        stats["granted"] = eligible(rule,stats) and not stats["halted"] and stats["prospective"]>0
        reports[account+"/"+rule] = stats
    return reports


def markets(state,bootstrap,day):
    out = {}
    for venue in ("Bybit","Hyperliquid"):
        for coin in ("BTC","ETH"):
            s = venue+"/"+coin
            rates = {}
            interval = 8*HOUR if venue=="Bybit" else HOUR
            saved = state.get("seed",{})
            def prior(kind):
                return [(int(t),v) for t,(known,v) in saved.get(kind,{}).get(s,{}).items()
                        if known<=day*DAY]
            for source in (prior("rates"),bootstrap["rates"].get(s,[]) if bootstrap["stamp"]<=day*DAY else [],
                           state["payments"].get(s,{}).items()):
                for t,r in source:
                    t = int(t)
                    if day-10<=t//DAY<day:
                        rates.setdefault(t//DAY,{})[t] = float(r)
            complete = {d:[row[t] for t in sorted(row)] for d,row in rates.items()
                        if set(row)==set(range(d*DAY,(d+1)*DAY,interval))}
            bars = {int(d):[0,0,0,c,1] for d,c in state["closes"].get(s,{}).items() if int(d)<day}
            for d,c in prior("bars"):
                if d<day:
                    bars.setdefault(d,[0,0,0,c,1])
            out[s] = (bars,complete)
    return out


def enroll(state,report,day):
    for account,rule in SCOPES:
        k = account+"/"+rule
        grant = report.get(k,{})
        granted = (grant.get("granted") and eligible(rule,grant) and grant.get("primary")==PRIMARY[rule]
                   and not grant.get("halted") and grant.get("prospective",0)>0)
        if granted and k not in state["paper"]:
            state["paper"][k] = dict(first=day,states={},days=[],enabled=True)
        if k in state["paper"] and not granted:
            paper = state["paper"][k]
            paper["enabled"] = False
            for data in paper["states"].values():
                data["pending"].clear()
                data["ledger"]["halted"] = True
                for pos in data["ledger"]["positions"].values():
                    pos.setdefault("stop",day*DAY)


def step(state,day,hi,ticks,screen,prices):
    count = state["counts"]
    for t,kind,s,x in ticks:
        if kind==2:
            count[s] = count.get(s,0)+1
            if s in prices and (day+1)*DAY-t<=30000:
                state["closes"].setdefault(s,{})[str(day)] = sum(float(a[0][0]) for a in x["levels"])/2
        if kind==1:
            due,known,rate = x
            state["payments"].setdefault(s,{})[str(due)] = rate
    for account,rule in SCOPES:
        key = account+"/"+rule
        for paper in (False,True):
            if paper and key not in state["paper"]:
                continue
            obj = state["paper"][key] if paper else state["scopes"].setdefault(key,dict(states={}))
            item = consume(account,rule,day,prices,ticks,obj["states"],screen,paper)
            obj.update(item)
            if hi==(day+1)*DAY:
                required = streams(account,rule)
                coverage = min(count.get(s,0)/8640 for s in required)
                valid = coverage>=.99 and state["continuous"] and not any(
                    any(x[1]<day*DAY for x in v.get("due",[])) for v in item["states"].values())
                valid = valid and all(len([t for t in state["payments"].get(s,{})
                      if day*DAY<=int(t)<hi])==(3 if s.startswith("Bybit/") else 24)
                      for s in required if not s.endswith("/spot"))
                if paper:
                    x = item["results"][PRIMARY[rule]]
                    if obj["enabled"] and valid and x["ready"] and not x["gaps"] and not x["halted"]:
                        obj["days"].append(dict(day=day,**x))
                else:
                    state["days"].setdefault(key,[]).append(dict(day=day,coverage=coverage,
                        verified=valid,results=item["results"]))
    state["cursor"] = hi
    if hi==(day+1)*DAY:
        state.update(counts={},continuous=True)
        for data,limit,scale in ((state["closes"],190,1),(state["payments"],12,DAY)):
            for values in data.values():
                for k in list(values):
                    if int(k)//scale<day-limit:
                        del values[k]


def initialize(now):
    return dict(method=METHOD, registered=now, cursor=now, counts={},continuous=False,
                scopes={},paper={},days={},payments={},closes={},reports={})


def utc(day):
    return (date(1970,1,1)+timedelta(days=day)).strftime("%d.%m.%Y")


def schedule(item,today,first):
    counted = item["evidence"]["days"]
    independent = counted-item["development"]
    need = max(0,TARGET-counted,INDEPENDENT-independent)
    blocked = item["prospective"]!=independent or bool(item["halted"])
    earliest = None
    if not blocked and first is not None:
        earliest = utc(max(today+1,first+need))
    return dict(target=TARGET,cap=CAP,minimum=INDEPENDENT,verified=counted,
                unseen=independent,remaining=need,earliest=earliest,blocked=blocked)


def earliest_input(state,venue,rule,today,bootstrap,screen,account):
    if rule=="B":
        from .study_wallet import edge
        return today+1 if edge(screen,account,"consensus",60,today+1) is not None else None
    # Conditional on every future close and settlement arriving on time.
    width = 182 if rule=="A" else 8
    first = today+1
    for s,pair in markets(state,bootstrap,today+1).items():
        if s.split("/")[0]!=venue:
            continue
        days = pair[int(rule=="C")]
        for d in range(today-1,today-width-1,-1):
            if d not in days:
                first = max(first,d+width+1)
                break
    return first


def progress(now):
    try:
        info = load(LAB/"status.json")
        if not 0<=now-info["stamp"]<120000:
            return {}
        return dict(files=info["files"],sources=info["inventory"],pending=info["pending"],rate=info["files_hour"],
                    retry=info["retry"],eta=utc(info["eta"]//DAY) if info["eta"] else None)
    except (OSError,ValueError,TypeError,KeyError):
        return {}


def publish(state,now,screen,bootstrap):
    display = {}
    archive = progress(now)
    for k,item in state["reports"].items():
        p = state["paper"].get(k,{})
        days = p.get("days",[])
        wallet = {}
        if k.endswith("/B"):
            for name in VARIANTS["B"][:-len(STRESS)]:
                key = k[:-1]+name
                rows = [r["outcomes"][key] for r in screen["days"].values() if key in r["outcomes"]]
                n = sum(r["n"] for r in rows)
                details = Counter()
                for r in screen["days"].values():
                    details.update(r.get("checks",{}).get(key,{}))
                wallet[name] = dict(checks=dict(details),n=n,net=sum(r["net"] for r in rows)/n if n else None)
        inputs = [x for s,x in state.get("warmup",{}).items() if s.split("/")[0]==k.split("/")[0]]
        idx = int(k.endswith("/C"))
        warm = {} if k.endswith("/B") else dict(available=min((x[idx] for x in inputs),default=0),
                                                required=8 if idx else 182)
        today = now//DAY
        account,rule = k.rsplit("/",1)
        first = earliest_input(state,account.split("/")[0],rule,today,bootstrap,screen["days"],account)
        if state["continuous"] and first==today+1 and all(
                state["scopes"].get(k,{}).get("results",{}).get(v,{}).get("ready")
                for v in (PRIMARY[rule],*STRESS)):
            first = today
        plan = schedule(item,today,first)
        if archive and account.startswith("Bybit/") and rule in ("A","C") and not plan["blocked"]:
            days_max = archive["sources"]["trend" if rule=="A" else "paired"]
            best = min(CAP,days_max-item["exclusions"].get("start",0))
            if best>item["development"]:
                plan["ceiling"] = best
                plan["optimistic"] = utc(max(today+1,first+TARGET-best-plan["unseen"]))
        display[k] = dict(item,plan=plan,download=archive,warmup=warm,paper=metrics(days),forward_required=FORWARD,
                          wallet=wallet,enabled=p.get("enabled",False))
    counts = Counter()
    for data in screen["days"].values():
        counts.update(data["counts"])
    transitions = LAB/"public-transitions.json"
    if transitions.exists():
        observed = load(transitions)
        counts["public_sources"] = len(observed)
        counts["transitions"] = sum(sum(v["counts"].get(name,0) for name in
            ("entry","exit","flip","increase","reduce")) for v in observed.values())
    (ROOT/"display").mkdir(exist_ok=True)
    atomic(ROOT/"display"/"summary.json",dict(stamp=now,method=METHOD,accounts=display,signals=dict(counts),
                                    registered=state["registered"], cut=state["cursor"]))


def run():
    path = ROOT/(METHOD+".json")
    while True:
        try:
            now = time.time_ns()//1000000
            if not path.exists():
                atomic(path,initialize(now))
            state = load(path)
            screen = load(LAB/"B-screen.json")
            bootstrap = load(LAB/"funding.json")
            lo = state["cursor"]
            day = lo//DAY
            hi = min(now-2500,(day+1)*DAY,lo+300000)
            if hi>lo:
                if now-lo>30000:
                    state["continuous"] = False
                if lo%DAY==0:
                    enroll(state,state["reports"],day)
                with closing(reader("/history/history.sqlite")) as h, closing(reader("/research/research.sqlite")) as r:
                    ticks = events(h,r,lo,hi,LAB)
                path_seed = LAB/"warmup.json"
                seed(state,load(path_seed) if path_seed.exists() else dict(stamp=0,bars={}),bootstrap)
                prices = markets(state,bootstrap,day)
                state["warmup"] = {s:[sum(i in bars for i in range(day-182,day)),
                                      sum(i in rates for i in range(day-8,day))]
                                   for s,(bars,rates) in prices.items()}
                step(state,day,hi,ticks,screen["days"],prices)
            versions = [(LAB/(rule+"-series.json")).stat().st_mtime_ns for rule in ("A","C")]
            if (not state["reports"] or state.get("evaluated")!=state["cursor"]//DAY
                    or (state.get("versions")!=versions and not state["paper"])):
                observed = {(a,r):state["days"].get(a+"/"+r,[]) for a,r in SCOPES}
                state["reports"] = assess(historical(LAB),observed)
                state["evaluated"] = state["cursor"]//DAY
                state["versions"] = versions
            atomic(path,state)
            publish(state,now,screen,bootstrap)
            Path("/tmp/heartbeat").touch()
        except Exception as exc:
            print("review unavailable",type(exc).__name__,flush=True)
        time.sleep(3)


if __name__=="__main__":
    if len(sys.argv)==3:
        manifest = deployment("study-review","quantcore.study_review",*sys.argv[1:],[
            ("lab","/srv/quant/live/study-lab","/lab",True),
            ("history","/srv/quant/live/paper-history","/history",True),
            ("research","/srv/quant/live/paper-rules","/research",True),
            ("state","/srv/quant/live/study-review","/data",False)])
        manifest["spec"]["template"]["spec"]["terminationGracePeriodSeconds"] = 5
        print(json.dumps(manifest))
    else:
        run()
