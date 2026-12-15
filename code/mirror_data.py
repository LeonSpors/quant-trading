"""Read public fills only. Historical ranks are computed before processing a new day."""

import time
from collections import defaultdict
from pathlib import Path

import history
import requests
from history_wallet import MIN, rank, save_scores
from mirror_engine import VENUES
from smart_rules import COINS, DAY

SESSION = requests.Session()


def info(**body):
    time.sleep(0.25)
    r = SESSION.post("https://api.hyperliquid.xyz/info", json=body, timeout=35)
    r.raise_for_status()
    return r.json()


def funding(day):
    result = {}
    for c in COINS:
        rows = info(type="fundingHistory", coin=c, startTime=day, endTime=day + DAY - 1)
        rates = {x["time"] // 3600000 * 60: float(x["fundingRate"]) for x in rows}
        if set(rates) != set(range(day // MIN, (day + DAY) // MIN, 60)):
            raise ValueError("funding " + c)
        result[c] = rates
    return result


def bybit(day, archive=Path("/archive")):
    result = {}
    for c in COINS:
        path = archive / "Minute" / f"{c}-{day}-{day + DAY}.gz"
        rows = (
            history.read(path)
            if path.exists()
            else history.cached("Minute", c, day, day + DAY)
        )
        result[c] = {t // MIN: [o, h, l, x, v] for t, o, h, l, x, v in rows}
        if len(result[c]) != 1440:
            raise ValueError("minute coverage " + c)
    return result


def schema(db):
    db.execute(
        "create table if not exists live(t bigint,uid ubigint,c varchar,pos double,b boolean,qty double,usd double,pnl double,tid ubigint)"
    )
    db.execute("create table if not exists windows(start_ms bigint primary key)")
    db.execute(
        "create table if not exists sizes(day bigint,uid ubigint,address varchar,typical double)"
    )
    db.execute(
        "create table if not exists checkpoint(kind varchar primary key, payload blob)"
    )


def cohort(db, day):
    ids, profiles = rank(db, day)
    lookup = db.execute(
        """select uid,arg_max(address,day),median(typical) from sizes
      where day>=? and day<? and uid in (select unnest(?::ubigint[])) group by uid""",
        [day - 30 * DAY, day, ids],
    ).fetchall()
    return {
        str(uid): [address, usd, profiles[uid]["hold"]] for uid, address, usd in lookup
    }


def collect(db, path, day):
    db.execute(
        """create or replace temp table fills as select epoch_ms(timestamp) t,
        hash(address) uid,coin c,price::double px,price::double*size::double usd,
        side='buy' b,start_position::double pos,size::double qty,
        realized_pnl::double-fee::double pnl,trade_id tid
        from read_parquet(?) where coin in (select unnest(?))""",
        [str(path), COINS],
    )
    first, last, n = db.execute("select min(t),max(t),count(*) from fills").fetchone()
    if not n or first < day or last >= day + DAY or last - first < DAY - 10 * MIN:
        raise ValueError("day range")
    bars = {c: {} for c in COINS}
    for c, m, o, h, l, x, v in db.execute("""select c,t//60000,
        arg_min(px,(t,tid)),max(px),min(px),arg_max(px,(t,tid)),sum(usd)/2
        from fills group by 1,2""").fetchall():
        bars[c][m] = [o, h, l, x, v]
    if not all(bars.values()):
        raise ValueError("empty market")
    return bars, n


def save_day(db, day, path):
    save_scores(db, day)
    db.execute(
        """insert into sizes select ?,hash(address),address,approx_quantile(price::double*size::double,0.5)
      from read_parquet(?) where coin in (select unnest(?)) group by address""",
        [day, str(path), COINS],
    )
    db.execute("delete from sizes where day<=?", [day - 30 * DAY])


def events(db, book, people):
    tracked = set(people)
    tracked.update(a["position"]["uid"] for a in book["accounts"] if a["position"])
    tracked.update(e[0] for e, _ in book["pending"])
    out = defaultdict(list)
    if not tracked:
        return out
    # Preserve a close and reopen even if the minute ends on the original side.
    query = """with changes as (select *,round(pos+if(b,qty,-qty),10) as finish
      from fills where uid in (select unnest(?::ubigint[])))
      select t//60000 m,uid,c,arg_min(pos,(t,tid)),arg_max(finish,(t,tid)),sum(usd),sum(pnl),
      bool_or(pos*finish<=0),min(t) as stamp from changes group by 1,2,3 order by m,stamp,uid,c"""
    for m, u, c, b, a, d, p, reset, _ in db.execute(
        query, [[int(u) for u in tracked]]
    ).fetchall():
        _, median, hours = people.get(str(u), [None, 0, 0])
        out[m].append([str(u), c, b, a, d, p, median, hours, reset])
    return out


def live_rows(address, start, end):
    fills = info(type="userFillsByTime", user=address, startTime=start, endTime=end - 1)
    if len(fills) >= 2000:
        if end - start <= 1:
            raise ValueError("truncated fills")
        mid = (start + end) // 2
        return live_rows(address, start, mid) + live_rows(address, mid, end)
    return [
        [
            int(f["time"]),
            f["coin"],
            float(f["startPosition"]),
            f["side"] == "B",
            float(f["sz"]),
            float(f["sz"]) * float(f["px"]),
            float(f["closedPnl"]) - float(f["fee"]),
            int(f["tid"]),
        ]
        for f in fills
        if f["coin"] in COINS and start <= int(f["time"]) < end
    ]


def collect_live(db, start, people):
    # Commit each 15-minute window once. Never expose pending forward results.
    rows = []
    for uid, (address, _, _) in people.items():
        for t, *items in live_rows(address, start, start + 15 * MIN):
            rows.append([t, int(uid), *items])
    db.execute("begin")
    if rows:
        db.executemany("insert into live values (?,?,?,?,?,?,?,?,?)", rows)
    db.execute("insert into windows values (?)", [start])
    db.execute("commit")


def future(db, day):
    db.execute("create or replace temp view fills as select * from live")
    n = db.execute("select count(*) from live").fetchone()[0]
    bars = {}
    for c in COINS:
        data = info(
            type="candleSnapshot",
            req={
                "coin": c,
                "interval": "1m",
                "startTime": day,
                "endTime": day + DAY - 1,
            },
        )
        bars[c] = {
            x["t"] // MIN: [float(x[k]) for k in ("o", "h", "l", "c")]
            + [float(x["o"]) * float(x["v"])]
            for x in data
            if day <= x["t"] < day + DAY
        }
        if not bars[c]:
            raise ValueError("missing candles")
    return dict(zip(VENUES, [bybit(day), bars])), n
