"""Audit an actual authenticated P21 export. No database or broker access."""

import hashlib
import json
import math
import sys
from pathlib import Path


def check(ok, label):
    if not ok:
        raise ValueError(label)


def verify_period(data, plan):
    detail = data["details"]
    signals = {x["id"]: x for x in detail["signals"]}
    check(len(signals) == data["signals"] == len(detail["signals"]), "signal IDs")
    check(data["stops"] == len(detail["stops"]), "stop count")
    for x in detail["stops"]:
        check(x["signal"] in signals, "stop source")
        check(x["next"] is None or x["next"] >= x["cross"], "tick order")
    for x in detail["trades"]:
        sig = signals[x["signal"]]
        lag = plan["waitMinutes"] + 1 if x["rule"].startswith("Best") else 1
        check(
            x["start"] == sig["minute"] + lag == sig[x["rule"] + " UTC"], "entry time"
        )
        check(x["start"] <= x["end"], "exit time")
        check(x["wallet"] == sig["wallet"] and x["coin"] == sig["coin"], "trade source")
        check(
            math.isclose(
                x["gross"] - x["fees"] - x["slip"] - x["funding"],
                x["net"],
                abs_tol=1e-8,
            ),
            "trade costs",
        )
    for r in data["rows"]:
        check(len(r["series"]) == data["days"] + 1, "curve length")
        check(
            r["trades"] == sum(t["rule"] == r["rule"] for t in detail["trades"]),
            "ledger count",
        )
        check(
            math.isclose(
                r["net"] * 100,
                r["gross"] - r["fees"] - r["slip"] - r["funding"] - r["ops"],
                abs_tol=1e-6,
            ),
            "account reconciliation",
        )
        if data["days"] < 30:
            check(r["monthly"] is None, "monthly extrapolation")
    if data["incidents"] or data["unresolvedStops"]:
        check(data["decision"] == "Keine Rangfolge", "quality gate")
    if data.get("mix"):
        check(
            math.isclose(
                sum(data["mix"]["parts"]), 100 * (1 + data["mix"]["net"]), abs_tol=1e-6
            ),
            "mix",
        )


def audit(data):
    check(not data.get("error"), "worker error")
    protocol = data["protocol"]
    plan = protocol["plan"]
    sha = hashlib.sha256(
        json.dumps(
            [plan, protocol["code"]], sort_keys=True, separators=(",", ":")
        ).encode()
    ).hexdigest()
    check(sha == data["hash"] == protocol["sha"], "protocol")
    check("fixed" not in data and "history" not in data, "private cohort")
    check(len(data["sources"]) == data["days"], "archive length")
    check(sum(x["fills"] for x in data["sources"]) == data["fills"], "fill count")
    for i, x in enumerate(data["sources"]):
        check(
            x["day"] == plan["start"] + i * 86400000 and len(x["sha"]) == 64,
            "archive source",
        )
    for name in ("archive", "extra"):
        if name in data:
            verify_period(data[name], plan)
    if "forward" in data:
        f = data["forward"]
        if f["days"] < plan["forwardDays"] or data["stamp"] < f["end"]:
            check(
                set(f) == {"start", "end", "days", "wallets", "hash"}, "sealed results"
            )
        else:
            verify_period(f["result"], plan)
    for i, block in enumerate(data["blocks"]):
        check(
            block["start"]
            == plan["start"] + (plan["warmup"] + i * plan["block"]) * 86400000,
            "block date",
        )
        for group in ("fixed", "daily"):
            check([x["rule"] for x in block[group]] == plan["rules"], "controls")
            check(
                all(len(x["series"]) == plan["block"] + 1 for x in block[group]),
                "block length",
            )
    # Published baselines are rounded to five decimals by risklab_report.
    baseline = {x["rule"]: x for x in data["baseline"]["rows"]}
    for row in data["archive"]["rows"][:3]:
        label = "Trailing 1×" if row["rule"] == "Referenz 1×" else row["rule"]
        reference = baseline[label]["series"]
        matched = sum(
            abs(a - b) <= 0.0000051
            for a, b in zip(row["series"], reference, strict=False)
        )
        print(label, matched, "/", len(row["series"]), "matching marks")
        check(
            all(
                abs(a - b) <= 0.0000051
                for a, b in zip(row["series"][:10], reference[:10], strict=False)
            ),
            "published prefix " + label,
        )
    print(
        "OK",
        data["days"],
        "days",
        data["fills"],
        "fills",
        data["archive"]["stops"],
        "stop checks",
    )


if __name__ == "__main__":
    audit(
        json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        if len(sys.argv) > 1
        else json.load(sys.stdin)
    )
