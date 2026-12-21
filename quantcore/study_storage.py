"""Checked market-only snapshots and bounded public tape repair."""

import gzip
import hashlib
import json
import shutil
import time
import zlib
from collections import Counter
from contextlib import closing
from pathlib import Path

from .backfill import END, WALLET, HOUR
from .development_sources import atomic
from .history import DAY, reader


def checksum(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def validate(meta):
    try:
        obj = json.loads(meta.read_bytes())
        if obj["sha"] != checksum(meta.with_suffix(".gz")):
            raise ValueError("checksum")
        return True
    except (ValueError, KeyError, TypeError, FileNotFoundError):
        # Remove only the completion marker from discovery. Preserve evidence.
        if meta.exists():
            meta.rename(meta.with_suffix(".invalid-"+str(time.time_ns())))
        return False


def inventory(cache):
    with closing(reader(cache)) as db:
        series = [{d for d, in db.execute("select day from files where stream=? and day<?",
                    ("Bybit/"+coin+suffix,END))} for suffix in ("","/spot") for coin in ("BTC","ETH")]
    common = series[0]&series[1]
    return dict(orderbook_only=sum(d<19506 for d in common),
                trend=sum(d>=19506 for d in common),paired=len(set.intersection(*series)))


def export(path, hour, sources):
    lo,hi = hour*HOUR,(hour+1)*HOUR
    if lo<WALLET*DAY or hi>time.time_ns()//1000000-300000:
        raise ValueError("unreleased hour")
    counts = Counter()
    tmp = path.with_suffix(".part")
    with gzip.open(tmp,"wt",compresslevel=2) as out:
        def write(row):
            out.write(json.dumps(row,separators=(",",":"),allow_nan=False)+"\n")
        for source in sources:
            with closing(reader(source)) as db:
                for s,t,p in db.execute("select stream,known,parameters from rules where known>=? and known<?",
                                        (lo-900000,hi)):
                    write(["rules",s,t,json.loads(p)])
                for row in db.execute("select stream,due,known,rate from payments where known>=? and known<?",(lo,hi)):
                    write(["funding",*row])
                for s,t,u,raw in db.execute("""select stream,quoted,received,depth from books indexed by expiry
                        where slot>=? and slot<? order by slot""",(lo//10000,hi//10000)):
                    if lo<=u<hi and 0<=u-t<4000:
                        write(["book",s,t,u,json.loads(zlib.decompress(raw))])
                        counts[s]+=1
    if not counts:
        tmp.unlink()
        return None
    tmp.replace(path)
    return dict(sha=checksum(path),streams=len(counts),slots=sum(counts.values()),
                complete=len(counts)==18 and min(counts.values())>=357)


def preserve(root, sources, now):
    folder = root/"observed"
    folder.mkdir(exist_ok=True)
    index = folder/"index.json"
    entries = json.loads(index.read_bytes()) if index.exists() else {}
    stop = (now-300000)//HOUR
    starts = []
    for source in sources:
        with closing(reader(source)) as db:
            starts.append(db.execute("select min(slot) from books").fetchone()[0])
    slot = min((x for x in starts if x is not None),default=None)
    if slot is None:
        return
    first = max(WALLET*24,slot//360)
    if entries:
        audit = sorted(entries)[(now//60000)%len(entries)]
        item = entries[audit]
        old = folder/(audit+".gz")
        if not old.exists() or checksum(old)!=item["sha"]:
            item["damaged"] = True
            atomic(index,entries)
    for h in range(first,stop):
        key = str(h)
        if key in entries and not entries[key].get("damaged"):
            continue
        if shutil.disk_usage(folder).free < 20*1024**3:
            return
        data = export(folder/(key+".gz"),h,sources)
        if data:
            entries[key] = data
            atomic(index,entries)
            return


def maintain(root):
    sources = ("/history/history.sqlite","/research/research.sqlite")
    while True:
        try:
            preserve(root,sources,time.time_ns()//1000000)
        except Exception as exc:
            print("observation archive unavailable",type(exc).__name__,flush=True)
        time.sleep(60)
