"""Private, restartable experiment runner with two bounded archive lanes."""

import shutil
from concurrent.futures import ThreadPoolExecutor
import importlib
import json
import sys
import time
from contextlib import closing
from pathlib import Path

from .backfill import END
from .development_sources import atomic
from .history import reader
from .intraday import pack
from .study_storage import maintain, inventory, validate
from .workload import deployment

ROOT = Path("/data")
ARCHIVE = Path("/archive/public.sqlite")
MODULES = ("study_warmup","study_trend","study_carry","study_wallet")


def jobs(root, cache):
    with closing(reader(cache)) as db:
        rows = db.execute("""select stream,day,name from files where day>=? and day<?
                           order by day,stream""",(19506,END)).fetchall()
    yield from pending(root, rows)


def pending(root, rows):
    paired = min(d for s,d,_ in rows if s.endswith("/spot"))
    for s,d,n in rows:
        path = root/(str(d)+"-"+n.split("_")[1]+".json")
        if not path.exists():
            yield ("paired" if d>=paired else "trend"), (s,d,n)


def schedule(pool, active, retry, queue, now, free):
    for lane,(job,future) in list(active.items()):
        if future.done():
            del active[lane]
            if future.exception() is not None:
                retry[job] = now+21600
            else:
                retry.pop(job,None)
    if free < 17*1024**3:
        return
    for lane,job in queue:
        if lane not in active and retry.get(job,0)<=now:
            active[lane] = (job,pool.submit(pack,ROOT,*job))


def summary(root):
    files = sorted(root.glob("[0-9]*-*.json"))
    rows = []
    for path in files:
        try:
            item = json.loads(path.read_bytes())
            if not isinstance(item,dict) or not all(type(item.get(k)) is int for k in ("slots","triggers")):
                raise ValueError("metadata")
            rows.append(item)
        except (ValueError, FileNotFoundError):
            if path.exists():
                path.rename(path.with_suffix(".invalid-"+str(time.time_ns())))
    return dict(files=len(rows), slots=sum(r["slots"] for r in rows),
                triggers=sum(r["triggers"] for r in rows),
                complete=sum(r["slots"]>=8554 for r in rows))


def download_loop():
    retry, active = {}, {}
    cursor = repaired = 0
    pool = ThreadPoolExecutor(max_workers=2)
    while True:
        try:
            tapes = sorted(ROOT.glob("[0-9]*-*.json"))
            for _ in range(min(8,len(tapes))):
                repaired += int(not validate(tapes[cursor%len(tapes)]))
                cursor += 1
            stats = summary(ROOT)
            stats.update(repairs=repaired,inventory=inventory(ARCHIVE))
            queue = list(jobs(ROOT,ARCHIVE))
            free = shutil.disk_usage(ROOT).free
            now = time.time()
            schedule(pool,active,retry,queue,now,free)
            times = sorted(p.stat().st_mtime for p in ROOT.glob("[0-9]*-*.json"))[-31:]
            rate = (len(times)-1)*3600/max(1,times[-1]-times[0]) if len(times)>5 else 0
            stats.update(stamp=int(now*1000),retry=len(retry),pending=len(queue),
                         workers=len(active),free_gib=free//1024**3,files_hour=round(rate,1),
                         eta=int(1000*(now+3600*len(queue)/rate)) if rate and active and not retry else None)
            atomic(ROOT/"status.json",stats)
            time.sleep(5 if queue else 30)
        except Exception as exc:
            print("download unavailable",type(exc).__name__,flush=True)
            time.sleep(30)


def run():
    from threading import Thread
    from .study_wallet import sample
    Thread(target=sample,args=(ROOT,),daemon=True).start()
    Thread(target=maintain,args=(ROOT,),daemon=True).start()
    Thread(target=download_loop,daemon=True).start()
    while True:
        try:
            for module in MODULES:
                try:
                    importlib.import_module("quantcore."+module).run(ROOT)
                except Exception as exc:
                    print(module,"unavailable",type(exc).__name__,flush=True)
            Path("/tmp/heartbeat").touch()
            time.sleep(5)
        except Exception as exc:
            print("study unavailable",type(exc).__name__,flush=True)
            time.sleep(30)


if __name__ == "__main__":
    if len(sys.argv)==3:
        obj = deployment("study-lab","quantcore.study_lab",*sys.argv[1:],[
            ("archive","/srv/quant/live/market-archive","/archive",True),
            ("development","/srv/quant/live/development","/development",True),
            ("history","/srv/quant/live/paper-history","/history",True),
            ("research","/srv/quant/live/paper-rules","/research",True),
            ("legacy","/srv/quant/live/p36","/legacy",True),
            ("watch","/srv/quant/live/p28-watch/watch.json","/watch.json",True),
            ("cache","/srv/quant/live/study-lab","/data",False)])
        pod = obj["spec"]["template"]["spec"]
        next(x for x in pod["volumes"] if x["name"]=="watch")["hostPath"]["type"] = "File"
        pod["terminationGracePeriodSeconds"] = 4
        worker = pod["containers"][0]
        worker["resources"]["limits"] = dict(cpu="700m",memory="1Gi")
        worker["readinessProbe"]["exec"]["command"][-1] = (
            "import os,time; assert time.time()-os.stat('/tmp/heartbeat').st_mtime<1200")
        print(json.dumps(obj))
    else:
        run()
