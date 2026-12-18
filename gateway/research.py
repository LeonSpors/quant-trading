"""Read released metrics only. Historical ranks use completed UTC days."""

import json
import math
import os
import statistics
import time
from threading import Thread
from urllib.error import HTTPError
from pathlib import Path
from urllib.request import urlopen
from p27.accounts import read, INFO
from p28.feeds import DAY, COINS


if __package__:
    from . import readiness as rd
else:
    import readiness as rd


def wallet(person, cut):
    address = person["address"]
    data = dict(rd.limited(20, read, INFO, dict(type="portfolio", user=address)))
    points = data["perpMonth"]["pnlHistory"]
    normalized = rd.returns(data["perpAllTime"], cut)
    end = {}
    for t, value in sorted(points):
        if t < cut and math.isfinite(float(value)):
            end[t // DAY] = float(value)
    daily = {day: v - end[day - 1] for day, v in end.items() if day - 1 in end}
    wins = [v for v in daily.values() if v > 0]
    sample = dict(
        alias=person["alias"],
        windows=rd.windows(normalized, cut),
        eligible=person["eligible"],
        days=len(daily),
        pnl=sum(daily.values()),
        winDays=len(wins),
        concentration=max(wins) / sum(wins) if wins else None,
    )
    sample["score"] = (
        (sample["pnl"] - max(wins, default=0))
        if len(daily) >= 14 and cut // DAY - 1 in daily
        else None
    )
    try:
        time.sleep(12)
        state = rd.limited(
            2, read, INFO, dict(type="clearinghouseState", user=address)
        )["marginSummary"]
        equity = float(state["accountValue"])
        if equity > 0:
            sample["leverage"] = float(state["totalNtlPos"]) / equity
        time.sleep(12)
        fills = rd.limited(
            60,
            read,
            INFO,
            dict(
                type="userFillsByTime",
                user=address,
                startTime=cut - 7 * DAY,
                endTime=cut - 1,
            ),
        )
        if len(fills) < 2000:
            sample["actions"] = rd.activity(fills)
            for side in ("Long", "Short"):
                sample[side] = sum(
                    float(f["closedPnl"]) - float(f["fee"])
                    for f in fills
                    if f["coin"] in COINS
                    and f["dir"] == "Close " + side
                    and f["feeToken"] == "USDC"
                )
    except HTTPError as exc:
        if exc.code == 429:
            raise
    except Exception:
        pass
    return sample, normalized


def board(progress=None):
    cut = int(time.time() * 1000) // DAY * DAY
    people = json.loads(Path(os.environ["PUBLIC_WATCH"]).read_text())["people"]
    rows = []
    for i, person in enumerate(people):
        if i:
            time.sleep(75)
        try:
            rows.append(wallet(person, cut))
        except HTTPError as exc:
            if exc.code == 429:
                raise
            rows.append((dict(alias=person["alias"], days=0, score=None), {}))
        except Exception:
            rows.append((dict(alias=person["alias"], days=0, score=None), {}))
        if progress:
            progress(
                dict(
                    processed=i + 1,
                    total=len(people),
                    cut=cut,
                    rows=[x for x, _ in rows],
                )
            )
    rd.rank(rows)
    for a, x in rows:
        pairs = []
        for b, y in rows:
            keys = sorted(x.keys() & y.keys())
            if a is b or len(keys) < 14:
                continue
            try:
                pairs.append(
                    (
                        statistics.correlation(
                            [x[k] for k in keys], [y[k] for k in keys]
                        ),
                        b["alias"],
                    )
                )
            except statistics.StatisticsError:
                continue
        if pairs:
            a["correlation"] = max(pairs)
    return dict(
        cut=cut,
        published=int(time.time() * 1000),
        rows=sorted(
            [a for a, _ in rows],
            key=lambda a: (a["selected"], a.get("quality", -1)),
            reverse=True,
        ),
    )


def studies(routes):
    result = []
    for path in (
        "/p21/data",
        "/p22/data",
        "/regime",
        "/selection",
        "/trailing",
        "/risklab",
        "/mirror",
        "/backtest",
        "/mission",
        "/profit",
        "/smart",
        "/discovery",
        "/alpha",
        "/single/state",
        "/state",
        "/intelligence",
    ):
        host, port, url = routes[path]
        try:
            with urlopen(f"http://{host}:{port}{url}", timeout=4) as response:
                r = json.load(response)
            row = dict(
                name=host,
                issue=bool(
                    r.get("error") or r.get("gap") or r.get("connected") is False
                ),
                status="Versiegelt"
                if r.get("sealed")
                else r.get("stage") or r.get("phase") or r.get("status") or "Aktiv",
            )
            if host in (
                "p21",
                "p22",
                "selection",
                "trailing",
                "regime",
                "risklab",
                "mirror",
                "backtest",
            ) and not r.get("sealed"):
                archive = (
                    r.get("archive")
                    or r.get("replay")
                    or r.get("history")
                    or r.get("results")
                    or {}
                )
                rows = [x.get("full", x) for x in archive.get("rows", [])]
                row.update(
                    n=len(rows),
                    days=archive.get("days"),
                    hits=sum(
                        1
                        for x in rows
                        if (x.get("monthly") or 0) >= 0.0618
                        and x.get("dd") is not None
                        and max((x.get(k) or 0) for k in ("dd", "ddMax", "minuteDD"))
                        < 0.2
                    ),
                )
                if host == "p22":
                    row["rules"] = [
                        {k: x[k] for k in ("rule", "monthly", "dd", "trades", "gaps")}
                        for x in rows
                    ]
            result.append(row)
        except Exception:
            result.append(dict(name=host, issue=True, status="Nicht verfügbar"))
    return result


def refresh_watch(engine):
    # Avoid competing with the live collectors. Leave the last complete report
    # available while refreshing, including on throttling and restarts.
    while True:
        time.sleep(120)
        try:
            report = board(
                lambda scan: engine.publish(dict(scan=json.loads(json.dumps(scan))))
            )
            engine.publish(dict(wallets=report, scan=None))
        except Exception:
            print("Wallet report deferred", flush=True)
        time.sleep(3600)


def monitor(engine, routes):
    if __package__:
        from .following import watch
    else:
        from following import watch
    if os.getenv("PUBLIC_WATCH"):
        Thread(target=watch, args=(engine,), daemon=True).start()
        if __package__:
            from .realtime import run
        else:
            from realtime import run
        Thread(target=run,args=(engine,),daemon=True).start()
    Thread(target=refresh_watch, args=(engine,), daemon=True).start()
    while True:
        try:
            summary = studies(routes)
            check = False
            probes = {}
            start = time.monotonic()
            try:
                book = read(
                    "https://api.hyperliquid-testnet.xyz/info",
                    dict(type="l2Book", coin="BTC"),
                )
                check = (
                    book["coin"] == "BTC"
                    and all(book["levels"])
                    and 0
                    < float(book["levels"][0][0]["px"])
                    < float(book["levels"][1][0]["px"])
                    and abs(time.time() * 1000 - book["time"]) < 60000
                )
            except Exception:
                pass
            probes["Hyperliquid"] = dict(
                ok=bool(check), ms=round(1000 * (time.monotonic() - start))
            )
            start = time.monotonic()
            ok = False
            try:
                response = read(
                    "https://api-testnet.bybit.com/v5/market/orderbook?category=linear&symbol=BTCPERP&limit=1"
                )
                b = response["result"]
                ok = (
                    response["retCode"] == 0
                    and b["s"] == "BTCPERP"
                    and 0 < float(b["b"][0][0]) < float(b["a"][0][0])
                    and abs(time.time() * 1000 - int(b["ts"])) < 60000
                )
            except Exception:
                pass
            probes["Bybit"] = dict(ok=ok, ms=round(1000 * (time.monotonic() - start)))
            engine.publish(
                dict(
                    studies=summary,
                    testnet=check,
                    probes=probes,
                    checked=int(time.time() * 1000),
                )
            )
        except Exception:
            print("Research refresh unavailable", flush=True)
        time.sleep(900)
