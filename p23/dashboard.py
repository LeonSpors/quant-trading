"""Only publish aggregate figures after the raw-data controls pass."""

import hashlib
import json
from .data import publish, require, sha, SPLIT
from . import stream
from pathlib import Path
from .verify import verify
from .paper import PaperBook
from p21 import digest

FIELDS = (
    "series",
    "minuteDD",
    "gross",
    "fees",
    "slip",
    "funding",
    "operations",
    "exposedMinutes",
    "missed",
    "scaled",
    "closed",
    "open",
)


def summary(result):
    segment = result["segments"][0]
    require(
        len(result["segments"]) == 1
        and segment["kind"] == "archive"
        and segment["days"] == result["verifiedDays"] == len(result["sources"]),
        "Only verified archive days can be published",
    )
    return dict(
        schema="p23.archive.v1",
        version=result["version"],
        inputHash=result["inputHash"],
        days=segment["days"],
        start=segment["firstUTCms"],
        signals=segment["signals"],
        confirmed=segment["confirmed"],
        missing=segment["missing"],
        fills=sum(r["fills"] for r in result["sources"]),
        accounts={
            rule: {k: a[k] for k in FIELDS} for rule, a in segment["accounts"].items()
        },
    )


def dashboard(root, days):
    require(1 <= days <= SPLIT, "Dashboard supports the 365-day archive only")
    book = PaperBook()
    runner = stream.PaperStream()
    result = verify(root, days, paper=book, stream=runner)
    require(runner.minutes == days * 1440, "Stream duration mismatch")
    report = summary(result)
    scenarios = book.report(result)
    require(scenarios["inputHash"] == report["inputHash"], "Input mismatch")
    fields = ("day", "sha", "funding", "cohort", "wallets", "fills")
    report["paper"] = dict(
        stream=dict(
            mode="paper",
            verifiedMinutes=runner.minutes,
            version=sha(Path(stream.__file__)),
        ),
        sourceHash=digest([[s[k] for k in fields] for s in result["sources"]]),
        version=scenarios["version"],
        usdPerEUR=scenarios["usdPerEUR"],
        rows=[
            {
                k: r[k]
                for k in (
                    "eur",
                    "rule",
                    "net",
                    "gross",
                    "fees",
                    "slip",
                    "funding",
                    "extension",
                    "continuation",
                    "after120",
                    "diagnostics",
                    "dailyDD",
                    "closed",
                    "open",
                    "scaled",
                    "exposedMinutes",
                )
                if k in r
            }
            for r in scenarios["rows"]
        ],
    )
    payload = json.dumps(report, sort_keys=True, allow_nan=False, separators=(",", ":"))
    checksum = hashlib.sha256(payload.encode()).hexdigest()
    directory = root / "reports"
    directory.mkdir(exist_ok=True)
    require(
        not directory.is_symlink() and directory.resolve().parent == root.resolve(),
        "Invalid report directory",
    )
    publish(
        directory / "dashboard.json",
        lambda p: p.write_text(
            json.dumps(dict(payload=payload, sha256=checksum)), encoding="utf-8"
        ),
    )
    return report
