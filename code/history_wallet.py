"""One chronological day per transaction. Only past days enter the rank."""

import hashlib
import time
from collections import defaultdict

import duckdb
import requests
from history_stats import balances, report
from smart_rules import COINS, DAY, DELAYS, NAMES, choose, consensus, control

FIRST = 1763424000000
MIN = 60000
ROOT = "https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir"
REV = "6b40203b4363771c26d4b1ecfda7dca92263e3d4"


def manifest():
    r = requests.get(
        ROOT.replace("/datasets/", "/api/datasets/")
        + "/tree/"
        + REV
        + "/fills_perp/hyperliquid",
        timeout=30,
    )
    r.raise_for_status()
    rows = sorted(r.json(), key=lambda x: x["path"])
    if len(rows) != 365:
        raise ValueError("manifest")
    return rows


def download(row, path, check):
    digest = hashlib.sha256()
    if row["size"] > 1800000000:
        raise ValueError("file size")
    with (
        requests.get(
            ROOT + "/resolve/" + REV + "/" + row["path"], stream=True, timeout=60
        ) as r,
        path.open("wb") as f,
    ):
        r.raise_for_status()
        for block in r.iter_content(2**20):
            if f.tell() % (32 * 2**20) == 0:
                check()
            if f.tell() + len(block) > row["size"]:
                raise ValueError("overflow")
            f.write(block)
            digest.update(block)
    if digest.hexdigest() != row["lfs"]["oid"]:
        raise ValueError("checksum")


def confirmation(day):
    s = requests.Session()
    markets = s.get("https://arbitrum-api.gmxinfra.io/markets", timeout=15).json()[
        "markets"
    ]
    coins = {m["marketToken"].lower(): m["name"].split("/")[0] for m in markets}
    result = defaultdict(list)
    for offset in range(0, 100000, 1000):
        q = (
            """{TradeAction(where:{chainId:{_eq:42161},eventName:{_eq:"OrderExecuted"},orderType:{_in:[2,3]},timestamp:{_gte:%d,_lt:%d}},order_by:[{timestamp:asc},{id:asc}],limit:1000,offset:%d){timestamp isLong sizeDeltaUsd marketAddress}}"""  # noqa: UP031 - GraphQL braces
            % (day // 1000, (day + DAY) // 1000, offset)
        )
        r = s.post(
            "https://gmx-io-628c7d7.dedicated.hyperindex.xyz/v1/graphql",
            json={"query": q},
            timeout=30,
        )
        r.raise_for_status()
        rows = r.json()["data"]["TradeAction"]
        for x in rows:
            c = coins.get(x["marketAddress"].lower())
            if c in COINS:
                result[c].append(
                    (
                        int(x["timestamp"]) * 1000,
                        float(x["sizeDeltaUsd"]) * (1 if x["isLong"] else -1),
                    )
                )
        if len(rows) < 1000:
            return result
        time.sleep(0.25)
    raise ValueError("GMX pagination")


def connect(root):
    db = duckdb.connect(
        str(root / "wallet-v2.db"),
        config={
            "threads": 1,
            "memory_limit": "224MB",
            "temp_directory": str(root / "scratch"),
            "max_temp_directory_size": "1000MB",
            "preserve_insertion_order": False,
        },
    )
    db.execute(
        "create table if not exists scores(day bigint,uid ubigint,pnl double,n bigint,hold double)"
    )
    db.execute(
        "create table if not exists replay(day bigint primary key, payload varchar)"
    )
    return db


def rank(db, day):
    scores = db.execute(
        """select uid,sum(pnl)/sqrt(sum(n)) score,median(hold)
      from scores where day>=? and day<? group by uid having count(*)>=5 and sum(n)>=20
      order by score desc,uid""",
        [day - 30 * DAY, day],
    ).fetchall()
    ids = [u for u, p, h in scores if p > 0][:50]
    return ids, {
        u: {"grade": "Minus" if p < 0 else "Plus", "hold": h or 0} for u, p, h in scores
    }


def prepare(db, path, day, ids, profiles):
    db.execute(
        """create or replace temp table fills as select epoch_ms(timestamp) t,
        hash(address) uid,coin c,price::double*size::double usd,side='buy' b,
        direction='Open Long' lng,direction='Open Short' sh,
        start_position::double pos,size::double qty,realized_pnl::double-fee::double pnl,
        crossed,is_liquidation liq,trade_id tid
        from read_parquet(?) where coin in (select unnest(?))""",
        [str(path), COINS],
    )
    first, last, n = db.execute("select min(t),max(t),count(*) from fills").fetchone()
    if not n or first < day or last >= day + DAY or last - first < DAY - MIN * 10:
        raise ValueError("day range")
    db.execute(
        "create or replace temp table watch as select unnest(?::ubigint[]) uid", [ids]
    )
    db.execute(
        "create or replace temp table losers as select unnest(?::ubigint[]) uid",
        [[u for u, p in profiles.items() if p["grade"] == "Minus"]],
    )
    # Minute aggregates become available only at the end of the minute.
    context = {
        (c, m + 1): (flow, liq)
        for c, m, flow, liq in db.execute("""
        select c,t//60000,sum(if(b,usd,-usd))/greatest(sum(usd),1),
        sum(if(liq and not b,usd,0)) from fills where crossed group by 1,2""").fetchall()
    }
    db.execute(
        """create or replace temp table whales as select distinct uid from fills where lng and usd>=50000"""
    )
    # Include every relevant sell, even before a large buy. Membership never qualifies a signal.
    db.execute("""create or replace temp table events as
        select t,uid,c,usd,b,lng,sh,pos,qty,tid,false as pool from fills
        where uid in (select uid from watch) or (lng and usd>=50000)
        or (not b and uid in (select uid from whales))
        or (sh and pos=0 and uid in (select uid from losers))
        union all
        select min(t),uid,arg_min(c,t),0,true,true,false,0,0,0,true from fills
        where lng group by uid,t//60000""")
    return context, n


def save_scores(db, day):
    # Within-day completed position durations only. Open positions have no realized mark.
    db.execute(
        """insert into scores
      with periods as (select uid,c,t,if(pos=0,t,null) opened,
        abs(pos+if(b,qty,-qty))<1e-9 closed from fills
        where pos=0 or abs(pos+if(b,qty,-qty))<1e-9),
      durations as (select uid,closed,t-lag(opened) over(partition by uid,c order by t,closed) span from periods),
      holds as (select uid,median(span)/3600000 h from durations where closed group by uid),
      daily as (select uid,sum(pnl) p,count(*) n from fills group by uid)
      select ?,uid,p,n,h from daily left join holds using(uid)""",
        [day],
    )
    db.execute("delete from scores where day<=?", [day - 30 * DAY])


def price_pair(bars, c, t, delay):
    minute = (t + delay * 1000) // MIN + 1
    entry = bars[c].get(minute)
    exit_ = bars[c].get(minute + 60)
    prior = sum(bars[c].get(m, (0, 0))[1] for m in range(minute - 5, minute))
    if not entry or not exit_ or entry[1] <= 0 or prior < 500:
        return None
    if not exit_[1]:
        exit_ = next(
            (
                bars[c][m]
                for m in range(minute + 61, minute + 64)
                if bars[c].get(m, (0, 0))[1] > 0
            ),
            None,
        )
        if not exit_:
            return None
        thin = True
    else:
        thin = (
            sum(bars[c].get(m, (0, 0))[1] for m in range(minute + 55, minute + 60))
            < 500
        )

    ratio = exit_[0] / entry[0]
    return 0.5 * (ratio - 1), 0.5 * (
        ratio - 1 - 0.0014 * (1 + ratio) - (0.002 * ratio if thin else 0)
    )


def replay(db, day, context, ids, profiles, bars, gmx):
    states, sells, pool = {}, {}, {}
    next_at = [day] * len(NAMES)
    totals = [[[0.0, 0.0, 0.0, 0, 0] for _ in DELAYS] for _ in NAMES]
    samples = []
    cursor = db.execute("select * from events order by t,tid,uid,c")
    prune = 0
    while batch := cursor.fetchmany(8192):
        for t, u, c, usd, b, lng, sh, pos, qty, tid, random_buyer in batch:
            if random_buyer:
                if t >= prune:
                    pool = {k: v for k, v in pool.items() if t - v["seen"] <= MIN}
                    prune = t + MIN
                pool[u] = {"seen": t, "coin": c}
                continue
            if u in ids:
                states.setdefault(u, {})[c] = (t, pos + (qty if b else -qty))
            if not b:
                sells[u] = (t, c)
            if not (lng or (sh and not pos)):
                continue
            if t >= day + DAY - 70 * MIN:
                continue
            if u not in ids and (not lng or usd < 50000) and (not sh or t < next_at[6]):
                continue
            if u in ids and all(t < at for at in next_at[:6] + next_at[7:]):
                continue
            m = t // MIN
            flow, liq = context.get((c, m), (0, 0))
            before = bars[c].get(m - 60)
            trend = before and bars[c].get(m, (0,))[0] > before[0]
            prev, asset = sells.get(u, (0, None))
            votes = (
                consensus(
                    ids,
                    {k: (v[c][0], {c: v[c][1]}) for k, v in states.items() if c in v},
                    t,
                    c,
                )
                if u in ids
                else [0] * 3
            )
            f = {
                "id": u,
                "usd": usd,
                "action": ("Mehr Long" if pos else "Long") if lng else "Short",
            }
            confirmed = (
                u in ids
                and sum(v for a, v in gmx.get(c, []) if 0 < t - a <= 300000) > 0
            )
            flags = choose(
                f,
                ids,
                profiles.get(u, {}),
                votes,
                {"flow": flow, "liq": liq, "trend": trend},
                asset != c and t - prev <= 900000,
                confirmed,
            )
            for i, yes in enumerate(flags):
                if not yes or t < next_at[i]:
                    continue
                next_at[i] = t + 70 * MIN
                pair = control(pool, i, t, u)
                for delay, row in zip(DELAYS, totals[i]):
                    x = price_pair(bars, c, t, delay)
                    y = price_pair(bars, pair["coin"], t, delay) if pair else None
                    if not x or not y:
                        row[4] += 1
                        continue
                    row[0] += (1 + row[1]) * x[0]
                    row[1] += (1 + row[1]) * x[1]
                    row[2] += (1 + row[2]) * y[1]
                    row[3] += 1
                    if delay == 1:
                        samples.append([t, NAMES[i], c, pair["coin"], x[1], y[1]])
    return {
        "totals": totals,
        "samples": samples[-20:],
        "ranked": len(ids),
        "profiles": len(profiles),
    }


def summarize(days):
    rows = []
    for i, name in enumerate(NAMES):
        for j, delay in enumerate(DELAYS):
            g, n, k, c, miss = zip(*(d["totals"][i][j] for d in days))
            equity = [1.0, *balances(n)]
            r = {
                "name": name,
                "delay": delay,
                "gross": sum(a * b for a, b in zip(g, equity[:-1])),
                "net": equity[-1] - 1,
                "control": list(balances(k))[-1] - 1,
                "trades": sum(t for t, v in zip(c, equity[:-1]) if v > 0),
                "miss": sum(miss),
            }
            if len(days) == 365:
                stats = report(FIRST, g, n, c, j == 0)
                r.update(hold=stats["hold"], mc=stats["mc"])
            rows.append(r)
    return rows
