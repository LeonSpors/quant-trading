"""Observe published fills and account marks without access to trading storage."""

from collections import defaultdict
from statistics import mean

from lab_signals import DAY


def blank():
    return {
        "cursor": {},
        "open": {},
        "after": [],
        "closed": [],
        "incomplete": 0,
        "updated": {},
        "recent": {},
    }


def advance_leg(leg, rows, until):
    for t, px, _ in rows:
        if not leg["last"] < t <= until:
            continue
        if t - leg["last"] > 3500:
            leg["gap"] = True
        move = leg["side"] * (px / leg["entry"] - 1)
        if move > leg["mfe"]:
            leg.update(mfe=move, peak=(t - leg["t"]) / 1000)
        leg["mae"] = min(leg["mae"], move)
        leg["last"] = t


def observe_fill(obs, key, event, prices):
    t, s, q, px = event["t"], event["symbol"], event["qty"], event["price"]
    ident = key + "|" + s
    leg = obs["open"].get(ident)
    if not leg:
        if event.get("closing"):
            obs["incomplete"] += 1
            return
        obs["open"][ident] = {
            "account": key,
            "symbol": s,
            "t": t,
            "last": t,
            "entry": px,
            "qty": abs(q),
            "side": 1 if q > 0 else -1,
            "mae": 0.0,
            "mfe": 0.0,
            "peak": 0.0,
            "gap": False,
        }
        return
    advance_leg(leg, prices.get(s, []), t)
    if leg["side"] * q > 0:
        leg["entry"] = (leg["entry"] * leg["qty"] + px * abs(q)) / (leg["qty"] + abs(q))
        leg["qty"] += abs(q)
        leg["gap"] = True
        return
    leg["qty"] -= abs(q)
    if leg["qty"] > 1e-9:
        leg["gap"] = True
        return
    obs["open"].pop(ident)
    if leg["gap"] or t - leg["last"] > 3500 or leg["last"] == leg["t"]:
        obs["incomplete"] += 1
        return
    leg.update(exit=t, actual=leg["side"] * (px / leg["entry"] - 1), exit_px=px)
    obs["after"].append(leg)


def update(obs, source, payload, prices):
    market = source == "market"
    state = payload["state"] if market else payload
    t = state["updated"]
    if t <= obs["updated"].get(source, 0):
        return
    prefix = "7/" if market else "6/"
    active = {}
    accounts = {}
    for a in state["accounts"]:
        key = prefix + (a["name"] if market else a["id"])
        accounts[key] = a["net"]
        active[key] = (
            set(a["legs"]) if market else ({a["symbol"]} if a["qty"] else set())
        )
    events = state["events"] if market else list(reversed(state["events"]))
    if source in obs["cursor"]:
        old = obs["cursor"][source]
        # The ring may contain several executions in the same millisecond.
        match = next(
            (i for i in range(len(events) - 1, -1, -1) if events[i] == old), None
        )
        if old is not None and match is None:
            obs["incomplete"] += 1
            for key in list(obs["open"]):
                if key.startswith(prefix):
                    del obs["open"][key]
        else:
            for e in events[0 if match is None else match + 1 :]:
                if market:
                    if e.get("label") not in ("Maker", "Taker"):
                        continue
                    account = state["accounts"][e["account"]]
                    key = prefix + account["name"]
                    # A close for a position already open at the first snapshot is unobserved.
                    if key + "|" + e["symbol"] in obs.get("ignored", []):
                        obs["ignored"].remove(key + "|" + e["symbol"])
                        continue
                    fill = {
                        "t": e["t"],
                        "symbol": e["symbol"],
                        "qty": e["q"],
                        "price": e["px"],
                    }
                else:
                    if not e.get("qty") or "fee" not in e:
                        continue
                    key = prefix + e["id"]
                    fill = {
                        **e,
                        "closing": e["reason"] not in ("Maker-Fill", "Taker-Fill"),
                    }
                observe_fill(obs, key, fill, prices)
    obs["ignored"] = (
        [
            key + "|" + s
            for key, syms in active.items()
            for s in syms
            if key + "|" + s not in obs["open"]
        ]
        if market
        else obs.get("ignored", [])
    )
    for ident, leg in list(obs["open"].items()):
        if not ident.startswith(prefix):
            continue
        if leg["symbol"] not in active[leg["account"]]:
            obs["incomplete"] += 1
            del obs["open"][ident]
        else:
            advance_leg(leg, prices.get(leg["symbol"], []), t)
    obs["cursor"][source] = events[-1] if events else None
    obs["updated"][source] = t
    obs["recent"].update(accounts)


def after_exit(obs, t, prices):
    for leg in list(obs["after"]):
        age = t - leg["exit"]
        if age < 300000:
            continue
        px = next(
            (
                p
                for stamp, p, _ in prices.get(leg["symbol"], [])
                if 300000 <= stamp - leg["exit"] <= 303000
            ),
            None,
        )
        if px:
            leg["after"] = leg["side"] * (px / leg["exit_px"] - 1)
        elif age <= 303000:
            continue
        else:
            leg["after"] = None
        obs["closed"].append(leg)
        obs["after"].remove(leg)
    del obs["closed"][:-2000]


def audit(obs):
    groups = defaultdict(list)
    for x in obs["closed"] + obs["after"]:
        groups[x["account"]].append(x)
    result = []
    for name, rows in sorted(groups.items()):
        r = {"name": name, "n": len(rows)}
        for k in ("mfe", "mae", "peak", "actual", "after"):
            values = [x[k] for x in rows if x.get(k) is not None]
            r[k] = mean(values) if values else None
        result.append(r)
    return result


def monthly(db, obs, t):
    result = []
    cutoff = t - 30 * DAY
    for name, value in sorted(obs["recent"].items()):
        source = "market" if name.startswith("7/") else "lab"
        if t - obs["updated"].get(source, 0) > 20000:
            continue
        db.execute(
            "INSERT OR REPLACE INTO marks VALUES(?,?,?)", (name, t // 60000, value)
        )
        old = db.execute(
            "SELECT net FROM marks WHERE account=? AND minute=?",
            (name, cutoff // 60000),
        ).fetchone()
        result.append(
            {
                "name": name,
                "net": value,
                "return": value / old[0] - 1 if old and old[0] > 0 else None,
            }
        )
    db.execute("DELETE FROM marks WHERE minute<?", (cutoff // 60000 - 1440,))
    return result
