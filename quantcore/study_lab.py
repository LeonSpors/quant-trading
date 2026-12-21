"""Private, restartable experiment runner with a single bounded archive reader."""

import importlib
import json
import sys
import time
from contextlib import closing
from pathlib import Path

from .backfill import END
from .development_sources import atomic
from .history import reader
from .intraday import CRASH, pack, read_pack
from .workload import deployment

ROOT = Path("/data")
ARCHIVE = Path("/archive/public.sqlite")
MODULES = ("study_trend","study_carry","study_wallet")


def jobs(root, cache):
    with closing(reader(cache)) as db:
        rows = db.execute("""select stream,day,name from files where day>=? and day<?
                           order by day,stream""",(19506,END)).fetchall()
    # Stress date, then the joint spot window, then earlier trend dates.
    paired = min(d for s,d,_ in rows if s.endswith("/spot"))
    for s,d,n in sorted(rows,key=lambda x:(0 if x[1]==CRASH else 1 if x[1]>=paired else 2,x[1],x[0])):
        path = root/(str(d)+"-"+n.split("_")[1]+".json")
        if not path.exists():
            yield s,d,n


def summary(root):
    files = sorted(root.glob("[0-9]*-*.json"))
    rows = [json.loads(p.read_bytes()) for p in files]
    return dict(files=len(rows), slots=sum(r["slots"] for r in rows),
                triggers=sum(r["triggers"] for r in rows),
                complete=sum(r["slots"]>=8554 for r in rows))


def run():
    from threading import Thread
    from .study_wallet import sample
    Thread(target=sample,args=(ROOT,),daemon=True).start()
    retry = {}
    while True:
        try:
            stats = summary(ROOT)
            stats.update(stamp=int(time.time()*1000), retry=len(retry))
            atomic(ROOT/"status.json",stats)
            for module in MODULES:
                try:
                    importlib.import_module("quantcore."+module).run(ROOT)
                except Exception as exc:
                    print(module,"unavailable",type(exc).__name__,flush=True)
            Path("/tmp/heartbeat").touch()
            job = next((x for x in jobs(ROOT,ARCHIVE) if retry.get(x,0)<=time.time()),None)
            if job:
                try:
                    pack(ROOT,*job)
                    retry.pop(job,None)
                except Exception as exc:
                    retry[job] = time.time()+21600
                    print("archive unavailable",type(exc).__name__,flush=True)
            time.sleep(3 if job else 30)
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
