"""Audit an actual authenticated export offline. No write or trading access."""

import hashlib
import json
import math
import sys
from pathlib import Path

DAY = 86400000


def check(ok, label):
    if not ok:
        raise ValueError(label)


def equal(x, y):
    return math.isclose(x, y, abs_tol=1e-7)


def verify_book(book, rules):
    rows = book["rows"]
    check([x["rule"] for x in rows] == rules, "account list")
    for x in rows:
        series = x["series"]
        trades = [t for t in book["trades"] if t["rule"] == x["rule"]]
        check(len(series) == book["days"] + 1 and series[0] == 100, "series length")
        check(equal(series[-1] / 100 - 1, x["net"]), "net")
        check(len(trades) == x["trades"], "trade count")
        check((x["monthly"] is None) == (book["days"] < 30), "monthly horizon")
        previous = -1
        for t in trades:
            check(previous <= t["start"] <= t["end"], "time order")
            check(
                equal(t["net"], t["gross"] - t["fees"] - t["slip"] - t["funding"]),
                "costs",
            )
            if x["rule"].startswith("Ohne "):
                check(x["rule"] != "Ohne " + t["coin"], "coin exclusion")
            if x["rule"].startswith("Nur "):
                check(x["rule"] == "Nur " + t["side"], "direction")
            previous = t["end"]
        if not x["open"]:
            check(
                equal(sum(t["net"] for t in trades) - x["ops"], x["net"] * 100),
                "ledger",
            )
        if x["rule"] in book["analysis"]:
            a = book["analysis"][x["rule"]]
            wins = sorted([t["net"] for t in trades if t["net"] > 0], reverse=True)
            check(equal(sum(wins[:2]), a["top"]), "top two")
            for groups in a["groups"].values():
                check(equal(sum(r["net"] for r in groups), a["net"]), "attribution")


def audit(data):
    check(not data["error"], "worker error")
    protocol = data["protocol"]
    plan = protocol["plan"]
    raw = json.dumps(
        [plan, protocol["code"]], sort_keys=True, separators=(",", ":")
    ).encode()
    check(
        hashlib.sha256(raw).hexdigest() == protocol["sha"] == data["hash"], "protocol"
    )
    check(
        len(data["sources"]) == data["days"]
        and sum(x["fills"] for x in data["sources"]) == data["fills"],
        "sources",
    )
    for i, src in enumerate(data["sources"]):
        check(src["day"] == plan["start"] + i * DAY and src["fills"] > 0, "UTC day")
        check(
            all(len(src[k]) == 64 for k in ("sha", "funding", "cohort")), "fingerprints"
        )
    for k, n in [
        ("archive", min(data["days"], 365)),
        ("extra", max(data["days"] - 365, 0)),
    ]:
        if n:
            check(data[k]["days"] == n, "period length")
            verify_book(data[k], plan["rules"])
    check(len(data["blocks"]) == min(11, max(0, data["days"] // 30 - 1)), "block count")
    for i, b in enumerate(data["blocks"]):
        check(b["start"] == plan["start"] + (i + 1) * 30 * DAY, "block time")
        if i < 2:
            check(b["train"] is None, "warmup")
            continue
        train = b["train"]
        check(train["start"] + 60 * DAY == b["start"], "train/test overlap")
        scores = {}
        for rule in plan["forwardRules"]:
            rows = [
                next(x for x in block["daily"] if x["rule"] == rule)
                for block in data["blocks"][i - 2 : i]
            ]
            if all(not r["open"] for r in rows) and sum(r["trades"] for r in rows):
                scores[rule] = (
                    (1 + rows[0]["net"]) * (1 + rows[1]["net"])
                    - 1
                    - max(r["dd"] for r in rows)
                )
        check(
            scores == train["scores"]
            and train["rule"] == (max(scores, key=scores.get) if scores else None),
            "frozen selection",
        )
    f = data.get("forward")
    if f:
        check(
            data["days"] == 392 and f["end"] - f["start"] == 30 * DAY, "forward horizon"
        )
        if f["days"] < 30 or data["stamp"] < f["end"]:
            check(
                set(f) == {"pool", "fixed", "hash", "start", "end", "days"},
                "sealed results",
            )
        else:
            check(len(f["sources"]) == 30, "live sources")
            verify_book(f["result"], plan["forwardRules"])
            verify_book(f["control"], [plan["control"], plan["primary"]])
    matched = data.get("comparison")
    if matched:
        check(
            not matched["different"]
            and not any(r["different"] for r in matched["checks"]),
            "baseline mismatch",
        )
    print(
        "OK",
        data["days"],
        "days",
        data["fills"],
        "fills",
        len(plan["rules"]),
        "rules",
        len(data["blocks"]),
        "blocks",
    )


if __name__ == "__main__":
    audit(
        json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        if len(sys.argv) > 1
        else json.load(sys.stdin)
    )
