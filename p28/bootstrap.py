"""Reconstruct the watchlist from historical input features only."""

import json
import re
import hashlib
import duckdb

DAY = 86400000
END = 1797292800000  # exclusive 2026-12-15 00:00 UTC


def build(path):
    with duckdb.connect(
        path, read_only=True, config={"enable_external_access": False, "threads": 1}
    ) as db:
        for table in ("scores", "sizes"):
            dates = [
                x[0]
                for x in db.execute(
                    f"select distinct day from {table} where day>=? and day<? order by day",
                    [END - 30 * DAY, END],
                ).fetchall()
            ]
            if dates != list(range(END - 30 * DAY, END, DAY)):
                raise ValueError("Incomplete history")
        rows = db.execute(
            """with ranks as (
          select uid,sum(pnl)/sqrt(sum(n)) score,median(hold) duration_h
          from scores where day>=? and day<? group by uid
          having count(*)>=5 and sum(n)>=20 and sum(pnl)>0
          order by score desc,uid limit 50
        ), names as (
          select uid,arg_max(address,day) addr from sizes where day>=? and day<? group by uid
        )
        select uid,addr,coalesce(duration_h,0)>=4 as eligible from ranks join names using(uid)
        order by eligible desc,score desc,uid limit 24""",
            [END - 30 * DAY, END] * 2,
        ).fetchall()
    if len(set(r[1] for r in rows)) != 24 or not all(
        re.fullmatch("0x[0-9a-fA-F]{40}", r[1]) for r in rows
    ):
        raise ValueError("Invalid cohort")
    return dict(
        cutoff=END,
        people=[
            dict(
                alias=hashlib.sha256(str(uid).encode()).hexdigest()[:12],
                address=addr,
                eligible=ok,
            )
            for uid, addr, ok in rows
        ],
    )


if __name__ == "__main__":
    d = build("/data/wallet-v2.db")
    print(len(d["people"]), sum(r["eligible"] for r in d["people"]))
    with open("/out/watch.json", "x") as f:
        json.dump(d, f, sort_keys=True)
