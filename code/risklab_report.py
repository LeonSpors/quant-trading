"""Report results separately for daily scenarios and minute execution."""

import datetime as dt
from collections import defaultdict

import numpy as np
from history_wallet import FIRST
from risklab_engine import MIX, OPS, allocation, exposure


def metrics(series):
    a = np.asarray(series)
    n = len(series) - 1
    ret = np.diff(a) / np.maximum(0.00001, a[:-1])
    monthly = {}
    first = dt.datetime.fromtimestamp(FIRST / 1000, dt.UTC).date()
    for i, r in enumerate(ret):
        month = (first + dt.timedelta(days=i)).isoformat()[:7]
        monthly[month] = (1 + monthly.get(month, 0)) * (1 + r) - 1
    return {
        "series": [round(float(v), 5) for v in a],
        "net": a[-1] / 100 - 1,
        "dd": float(max(1 - a / np.maximum.accumulate(a))),
        "monthly": ((a[-1] / 100) ** (365 / (12 * n)) - 1 if n >= 30 else None),
        "months": monthly,
        "goal": sum(1 for v in list(monthly.values())[1:-1] if v >= 0.0618),
        "t": float(ret.mean() / ret.std() * np.sqrt(n))
        if n > 1 and ret.std() > 1e-10
        else None,
    }


def bootstrap(series):
    if len(series) < 91:
        return None
    a = np.asarray(series)
    r = np.diff(a) / np.maximum(a[:-1], 0.00001)
    blocks = np.lib.stride_tricks.sliding_window_view(r, 5)
    picks = np.random.default_rng(1701).integers(len(blocks), size=(10000, 73))
    end = []
    dd = []
    for group in np.array_split(picks, 20):
        eq = np.c_[
            np.ones(len(group)), (1 + blocks[group].reshape(-1, 365)).cumprod(axis=1)
        ]
        end.extend(eq[:, -1] - 1)
        dd.extend((1 - eq / np.maximum.accumulate(eq, axis=1)).max(axis=1))
    return {
        "loss": float(np.mean(np.array(end) < 0)),
        "dd25": float(np.mean(np.array(dd) > 0.25)),
        "tail": float(np.quantile(dd, 0.95)),
        "goal": float(np.mean(np.array(end) >= 1.0618**12 - 1)),
        "q": np.quantile(end, [0.05, 0.5, 0.95]).tolist(),
    }


def walk(rows):
    # At each boundary only preceding 90 days are visible.
    out = []
    for i in range(90, len(rows[0]["series"]) - 1, 90):

        def gain(x, i=i):
            return x["series"][i] / max(0.001, x["series"][i - 90]) - 1

        best = max(rows, key=gain)
        s = best["series"]
        j = min(i + 90, len(s) - 1)
        out.append(
            {
                "name": best["mode"],
                "start": i,
                "end": j,
                "prior": gain(best),
                "next": s[j] / max(0.001, s[i]) - 1,
            }
        )
    return out


def daily(history):
    if history["days"] != 365:
        raise ValueError("archive")
    legs = {
        (a["lev"], a["hold"]): a["curve"]
        for a in history["rows"]
        if a["rule"] == "Swing Copy" and a["venue"] == "Hyperliquid"
    }
    results = []
    for lev in [1, 2, 3]:
        curves = [legs[lev, t] for t in (0, 1440, 10080)]
        returns = np.diff(curves, axis=1) / np.maximum(
            0.001, np.asarray(curves)[:, :-1]
        )
        for mode, weights in {"7 Tage": [0, 0, 1], **MIX}.items():
            results.append(
                {
                    "mode": mode + " · " + str(lev) + "×",
                    **metrics(np.dot(weights, curves)),
                }
            )
        if lev == 3:
            for mode in ("Risikogewichtet", "Adaptiv"):
                s = [100.0]
                prev = np.zeros(3)
                for i in range(365):
                    past = [c[: max(1, i)] for c in curves]
                    w = np.array(allocation(past)) * (
                        exposure(past[2]) if mode == "Adaptiv" else 1
                    )
                    r = returns[:, i] + OPS / np.maximum(0.01, np.array(curves)[:, i])
                    charge = abs(w - prev).sum() * 1.5 * 0.00085
                    s.append(max(0.0, s[-1] * (1 + w @ r - charge) - OPS))
                    prev = w * (1 + r) / max(0.01, 1 + w @ r)
                results.append({"mode": mode + " · 3×", **metrics(s)})
    for r in results:
        r["mc"] = bootstrap(r["series"])
    return {
        "rows": results,
        "corr": np.corrcoef(returns).tolist(),
        "walk": walk(results),
    }, [legs[3, t] for t in (0, 1440, 10080)]


def report(state):
    rows = []
    for a in state["accounts"]:
        journal = a["journal"]
        users = defaultdict(list)
        for t in journal:
            users[t["uid"]].append(t["net"])
        top = sorted(
            [[u, len(v), sum(v)] for u, v in users.items()], key=lambda x: -x[2]
        )
        pnl = sorted((t["net"] for t in journal), reverse=True)
        gross = sum(t["gross"] for t in journal)
        net = sum(pnl) - a["ops"]
        costs = sum(t["fees"] + t["slip"] + t["funding"] for t in journal)
        rows.append(
            {
                "mode": a["mode"],
                **metrics(a["series"]),
                "gross": gross,
                "cost": costs,
                "minuteDD": a["dd"],
                "ops": a["ops"],
                "closed": len(journal),
                "open": len(a["positions"]),
                "miss": a["miss"],
                "traders": top,
                "withoutTrades": net - sum(pnl[:3]) if len(pnl) > 3 else None,
                "withoutTraders": net - sum(x[2] for x in top[:3])
                if len(top) > 3
                else None,
                "mc": bootstrap(a["series"]) if state["days"] == 365 else None,
                "long": sum(t["net"] for t in journal if t["side"] == 1),
                "short": sum(t["net"] for t in journal if t["side"] == -1),
                "latest": [
                    {k: v for k, v in x.items() if k != "changes"}
                    for x in journal[-20:][::-1]
                ],
            }
        )
    return {
        "rows": rows,
        "walk": walk(rows),
        **{
            k: state.get(k)
            for k in ("days", "fills", "gaps", "scale", "weights", "wallets", "seconds")
        },
    }
