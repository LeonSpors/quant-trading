"""Read the two approved exports in memory. Publish one small, verified batch."""

import hashlib
import json
import os
import signal
import sys
import time
from http.client import HTTPConnection
from pathlib import Path
from tempfile import NamedTemporaryFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gateway"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))
import p21_audit
import p22_audit
from reports import (
    RULES,
    START,
    DAY,
    MAX_REPORT,
    check,
    pack,
    read_json,
    unpack,
    validated,
)
from app import valid_archive

ROOT = Path(__file__).resolve().parents[1]


def export(name, port):
    connection = HTTPConnection(name, port, timeout=25)
    try:
        connection.request("GET", f"/{name}/export")
        response = connection.getresponse()
        check(response.status == 200, "export status")
        limit = 32 * 1024 * 1024
        raw = response.read(limit + 1)
        check(len(raw) <= limit, "export size")
        return json.loads(raw)
    finally:
        connection.close()


def account(period, rule):
    matches = [r for r in period["rows"] if r["rule"] == rule]
    check(len(matches) == 1, "account")
    return matches[0]


def match(a, b):
    check(
        len(a) == len(b) and all(abs(x - y) <= 1e-6 for x, y in zip(a, b)),
        "control mismatch",
    )


def summarize(period):
    result = {}
    for rule in RULES:
        row = account(period, rule)
        peak = 100
        dd = 0
        for equity in row["series"]:
            check(equity >= 0, "negative balance")
            peak = max(peak, equity)
            dd = max(dd, 1 - equity / peak)
        result[rule] = dict(
            net=row["net"],
            closeDD=dd,
            trades=row["trades"],
            gaps=row["gaps"],
            scaled=row["scaled"],
        )
    return result


def process(a, b, envelope):
    locks = read_json(ROOT / "gateway/ui/protocols.json")
    paper = unpack(envelope)
    check(
        valid_archive(paper) and paper["start"] == START and "paper" in paper,
        "paper schema",
    )
    forward = []
    for name, d, audit in (("p21", a, p21_audit.audit), ("p22", b, p22_audit.audit)):
        check(
            d["hash"] == locks[name]["sha"] and d["days"] == 392,
            "unrecognized protocol or period",
        )
        audit(d)
        f = d["forward"]
        forward.append({k: f[k] for k in ("start", "end", "days")})
    keys = ("day", "sha", "funding", "cohort", "wallets", "fills")
    sources = [[s[k] for k in keys] for s in a["sources"]]
    check(sources == [[s[k] for k in keys] for s in b["sources"]], "source mismatch")
    check(all(s[0] == START + i * DAY for i, s in enumerate(sources)), "time order")
    for period in ("archive", "extra"):
        for left, right in (
            ("Bestätigung 2×", "Bestätigung 2×"),
            ("Bestätigung flexibel", "Flexibel"),
        ):
            match(
                account(a[period], left)["series"], account(b[period], right)["series"]
            )
    n = paper["days"]
    if "stream" in paper["paper"]:
        code = (ROOT / "p23/stream.py").read_bytes()
        check(
            hashlib.sha256(code).hexdigest() == paper["paper"]["stream"]["version"],
            "paper stream version",
        )
    if "sourceHash" in paper["paper"]:
        actual = hashlib.sha256(
            json.dumps(sources[:n], separators=(",", ":")).encode()
        ).hexdigest()
        check(actual == paper["paper"]["sourceHash"], "paper sources")
    check(paper["fills"] == sum(s[-1] for s in sources[:n]), "fill count")
    for rule, r in paper["accounts"].items():
        match(r["series"], account(b["archive"], rule)["series"][: n + 1])
        check(
            abs(
                100
                + r["gross"]
                - r["fees"]
                - r["slip"]
                - r["funding"]
                - r["operations"]
                - r["series"][-1]
            )
            < 1e-6,
            "paper ledger",
        )
    summary = dict(
        checked=time.time_ns() // 1000000,
        start=START,
        days=len(sources),
        fills=b["fills"],
        paperDays=n,
        forward=forward,
        archive=summarize(b["archive"]),
        extra=summarize(b["extra"]),
        walk=sum(block["train"] is not None for block in b["blocks"]),
        sourceHash=hashlib.sha256(
            json.dumps(sources, separators=(",", ":")).encode()
        ).hexdigest(),
        paperHash=envelope["sha256"],
    )
    batch = dict(summary=summary, dashboard=envelope)
    validated(batch)
    return batch


def atomic(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except Exception:
            temp.unlink(missing_ok=True)
            raise
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def commit(folder, batch):
    report = validated(batch)
    current = folder / "current.json"
    payload = json.dumps(pack(batch), allow_nan=False).encode()
    check(len(payload) <= MAX_REPORT, "batch size")
    if current.exists():
        previous = unpack(read_json(current))
        old = validated(previous)
        check(
            old["sourceHash"] == report["sourceHash"]
            and old["paperDays"] <= report["paperDays"],
            "source revision or regression",
        )
        check(
            all(
                x["start"] == y["start"] and x["days"] <= y["days"]
                for x, y in zip(old["forward"], report["forward"])
            ),
            "forward regression",
        )
        if (
            old["paperHash"] != report["paperHash"]
            or old["forward"] != report["forward"]
        ):
            atomic(folder / "previous.json", current.read_bytes())
    atomic(current, payload)


def main():
    signal.alarm(120)
    folder = Path("/reports")
    try:
        batch = process(
            export("p21", 8780),
            export("p22", 8781),
            read_json(Path("/inbox/dashboard.json")),
        )
        commit(folder, batch)
    except Exception as exc:
        atomic(folder / "failed", str(time.time_ns() // 1000000).encode())
        print("Report withheld", type(exc).__name__, file=sys.stderr)
        return 1
    (folder / "failed").unlink(missing_ok=True)
    print("Verified archive days", batch["summary"]["days"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
