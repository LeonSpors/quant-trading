"""Pre-registered forward windows and release policy."""

import hashlib
from pathlib import Path

import numpy as np
from profit_engine import books, earned, plan, tick
from profit_rules import (
    BTC,
    DAY,
    HOUR,
    MIN,
    OPERATING,
    TARGET,
    TRIALS,
    WINDOW,
    candidates,
    features,
    registry,
)
from profit_tape import minute

PHASES = ["Beobachtung", "Blindtest", "Replikation"]
DEFS = registry()


def fingerprint():
    root = Path(__file__).parent
    files = sorted(root.glob("profit*.py")) + [
        root / x
        for x in (
            "lab_book.py",
            "lab_signals.py",
            "mission_feed.py",
            "PROFITABILITY.md",
        )
    ]
    return hashlib.sha256(
        b"".join(p.read_bytes().replace(b"\r\n", b"\n") for p in files)
    ).hexdigest()


def window():
    return {
        "accounts": books(),
        "history": [],
        "scores": [],
        "days": [],
        "gaps": 0,
        "invalid": 0,
        "samples": 0,
        "signals": {},
        "opportunities": 0,
    }


def initial(t, sha):
    return {"start": t, "updated": t, "sha": sha, "completed": [], "current": window()}


def summary(a, c):
    gross = a["gross"] + a.get("floating", 0)
    net = earned(a) + a.get("floating", 0) - a["ops"]
    return {
        **{k: v for k, v in a.items() if k not in ("active", "shadow")},
        "gross": gross,
        "net": net,
        "balance": c + net,
        "return": net / c,
        "realized": earned(a) - a["ops"],
        "remaining": max(0, TARGET * c - net),
        "progress": net / (TARGET * c),
        "open": bool(a["active"]),
        "mfe": a["mfe"] / a["closed"] if a["closed"] else None,
        "mae": a["mae"] / a["closed"] if a["closed"] else None,
    }


def report(w):
    return [
        {**v, **summary(a, v["capital"]), "stress": summary(b, v["capital"])}
        for v in DEFS
        for a, b in [w["accounts"][v["id"]]]
    ]


def block_test(r):
    # Simultaneous positions are aggregated before applying the same sign to two adjacent days.
    blocks = r.reshape(15, 2, -1).sum(axis=1)
    signs = 1 - 2 * ((np.arange(32768)[:, None] >> np.arange(15)) & 1)
    return np.minimum(
        1, TRIALS * np.mean(signs @ blocks >= blocks.sum(axis=0) - 1e-12, axis=0)
    )


def evaluate(w):
    rows = report(w)
    good = (
        len(w["days"]) == 30
        and not w["invalid"]
        and w["samples"] >= 30 * 24 * 60 * 0.99
    )
    if not good:
        for row in rows:
            row.update(verdict="Datenlücke", adjusted=None, beta=None, correlation=None)
        return rows
    series = np.array(w["days"])
    daily = np.diff(series[:, 1:], axis=0, prepend=np.zeros((1, len(rows))))
    btc = series[:, 0]
    refs = {x["id"]: j for j, x in enumerate(rows)}
    paired = daily.copy()
    for j, v in enumerate(rows):
        group, idx = v["id"].split(".")
        if group in ("0", "1", "3") and idx != "0":
            paired[:, j] -= daily[:, refs[group + ".0"]]
    adjusted = np.maximum(block_test(daily), block_test(paired))
    for j, x in enumerate(rows):
        r = daily[:, j]
        cov = float(np.mean((r - r.mean()) * (btc - btc.mean())))
        beta = cov / float(btc.var()) if btc.var() > 1e-12 else None
        correlation = (
            cov / float(r.std() * btc.std()) if btc.std() * r.std() > 1e-12 else None
        )
        verdict = "Verworfen"
        if (
            x["open"]
            or x["stress"]["open"]
            or x["closed"] < 20
            or x["stress"]["closed"] < 20
        ):
            verdict = "Unzureichend"
        elif (
            x["net"] > 0
            and x["stress"]["net"] > 0
            and adjusted[j] < 0.05
            and min(r[:15].sum(), r[15:].sum()) > 0
        ):
            verdict = "Positiv"
        x.update(
            adjusted=float(adjusted[j]),
            verdict=verdict,
            beta=beta,
            correlation=correlation,
        )
    return rows


def release(d, t):
    while (
        len(d["completed"]) < 3 and t >= d["start"] + (len(d["completed"]) + 1) * WINDOW
    ):
        w = d["current"]
        if t - d["updated"] > MIN:
            w["invalid"] += 1
        for pair in w["accounts"].values():
            for a in pair:
                a["ops"] = OPERATING
        if len(w["days"]) == 29 and not w["invalid"]:
            close_day(w, w.get("lastBTC"))
        rows = evaluate(w)
        index = len(d["completed"])
        d["completed"].append(
            {
                "name": PHASES[index],
                "rows": rows,
                "gaps": w["gaps"],
                "invalid": w["invalid"],
                "samples": w["samples"],
            }
        )
        d["current"] = window() if index < 2 else None


def close_day(w, price):
    if not price or not w.get("baseBTC"):
        w["invalid"] += 1
        return
    w["days"].append([price / w["baseBTC"] - 1] + [x["return"] for x in report(w)])
    w["baseBTC"] = price


def advance(d, t, q):
    if t < d["updated"]:
        raise ValueError("Clock moved backwards")
    release(d, t)
    w = d["current"]
    if w is None:
        d["updated"] = t
        return None
    elapsed = t - d["start"] - len(d["completed"]) * WINDOW
    if t - d["updated"] > MIN:
        w["invalid"] += 1
        w["history"] = []
    valid = True
    for v in DEFS:
        for a in w["accounts"][v["id"]]:
            if not tick(a, q, t, elapsed, v["capital"], w["signals"]):
                valid = False
    d["updated"] = t
    if BTC in q:
        w["lastBTC"] = q[BTC]["mid"]
        if not w.get("baseBTC"):
            w["baseBTC"] = w["lastBTC"]
    if elapsed // DAY > len(w["days"]) and len(w["days"]) < 29:
        if elapsed % DAY > MIN:
            w["invalid"] += 1
        close_day(w, w.get("lastBTC"))
    if not valid:
        w["degraded"] = True
    if elapsed // MIN == w.get("minute"):
        return None
    w["minute"] = elapsed // MIN
    h = minute(t, q)
    w["history"] = (w["history"] + [h])[-16:]
    if w.pop("degraded", False) or len(h) < 9 or sum(k.startswith("@") for k in q) < 8:
        w["gaps"] += 1
    else:
        w["samples"] += 1
    w["signals"] = features(w["history"])
    p = candidates(w["signals"], w["scores"])
    if not p:
        return None
    w["scores"] = (w["scores"] + [p["score"]])[-1440:]
    if w["minute"] % 60 != 30 or elapsed >= WINDOW - HOUR:
        return None
    w["opportunities"] += 1
    for v in DEFS:
        for j, a in enumerate(w["accounts"][v["id"]]):
            plan(v["id"], a, p, q, t, v["capital"], bool(j))
    return p


def public(d, status):
    completed = d["completed"]
    k = len(completed)
    w = d["current"]
    live = report(w) if k == 0 else None
    rows = live or completed[-1]["rows"]
    registry_rows = []
    for j, v in enumerate(DEFS):
        outcomes = [stage["rows"][j] for stage in completed]
        verdicts = [x["verdict"] for x in outcomes]
        if k == 3:
            state = (
                "Manuell prüfen"
                if all(x == "Positiv" for x in verdicts)
                else ("Verworfen" if "Verworfen" in verdicts else "Unzureichend")
            )
        else:
            state = "Aktiv" if k == 0 else "Versiegelt"
        registry_rows.append(dict(**v, status=state, results=verdicts))
    return dict(
        **status,
        start=d["start"],
        updated=d["updated"],
        sha=d["sha"],
        phase=PHASES[k] if k < 3 else "Abgeschlossen",
        sealed=k in (1, 2),
        release=d["start"] + (k + 1) * WINDOW if k < 3 else None,
        goal=TARGET,
        trials=TRIALS,
        registry=registry_rows,
        periods=completed
        + (
            [
                {
                    "name": "Beobachtung",
                    "rows": rows,
                    "gaps": w["gaps"],
                    "invalid": w["invalid"],
                    "samples": w["samples"],
                }
            ]
            if not k
            else []
        ),
    )
