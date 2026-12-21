"""Experiment registry and the sealed hold-out.

Every simulated variant is appended once to a tracked JSON-lines file with
the data, code and parameter fingerprints that produced it. The count of
recorded variants is the multiple-testing denominator; deleting lines would
falsify it. The final year of each snapshot stays sealed: research code only
ever receives bars before HOLDOUT. Opening it needs a written reason, is
recorded here, and should happen once per strategy.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, is_dataclass
from pathlib import Path

import pandas as pd

from .data import Panel

HOLDOUT = pd.Timestamp("2025-12-19")  # first sealed UTC day
START = pd.Timestamp("2021-01-01")  # first evaluated UTC day
REGISTRY = Path(__file__).with_name("registry.jsonl")


def code_hash() -> str:
    """Digest of the package sources with normalised line endings."""
    digest = hashlib.sha256()
    for path in sorted(Path(__file__).parent.glob("*.py")):
        if not path.name.startswith("test_"):
            digest.update(path.name.encode() + b"\0" + path.read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()


def describe(obj) -> dict:
    """A JSON description of a frozen strategy, cost or limit object."""
    body = asdict(obj) if is_dataclass(obj) else dict(obj)
    return dict(kind=type(obj).__name__, **{k: list(v) if isinstance(v, tuple) else v for k, v in body.items()})


def fingerprint(entry: dict) -> str:
    return hashlib.sha256(json.dumps(entry, sort_keys=True, default=str).encode()).hexdigest()[:16]


def sealed(panel: Panel, reason: str | None = None, path: Path = REGISTRY) -> Panel:
    """Return only development bars, or everything after recording why the seal was broken."""
    if reason is None:
        return panel.select(until=HOLDOUT - pd.Timedelta(days=1))
    if len(reason.strip()) < 20:
        raise ValueError("Opening the hold-out needs a written reason of at least 20 characters")
    append(dict(event="unseal", dataset=panel.dataset, reason=reason.strip(), when=pd.Timestamp.now(tz="UTC").isoformat()), path)
    return panel


def append(entry: dict, path: Path = REGISTRY) -> str:
    """Add an entry unless the same fingerprint is already recorded. Returns the id."""
    key = fingerprint({k: v for k, v in entry.items() if k not in ("metrics", "when")})
    known = {row["id"] for row in read(path)}
    if key not in known:
        with Path(path).open("a", newline="\n", encoding="utf-8") as handle:
            handle.write(json.dumps(dict(id=key, **entry), sort_keys=True, default=str) + "\n")
    return key


def read(path: Path = REGISTRY) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def trials(family: str | None = None, path: Path = REGISTRY) -> list[dict]:
    """Recorded base-cost variants, the denominator for selection tests."""
    rows = [r for r in read(path) if r.get("event") == "variant" and r.get("role") == "base"]
    return [r for r in rows if family is None or r.get("family") == family]
