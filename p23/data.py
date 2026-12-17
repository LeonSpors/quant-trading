"""One immutable input per UTC day. Publish it and advance ranks in one transaction."""

import gzip
import hashlib
import json
import math
from pathlib import Path
from tempfile import NamedTemporaryFile

import duckdb
import requests

from . import CODE
import history_wallet as wallet
import mirror_data as market
import p21
import p22
import regime
from history_wallet import DAY, FIRST, MIN
from smart_rules import COINS

VERSION = "p23-v1"
SPLIT = 365
TOTAL = 392


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source_id():
    files = [
        Path(__file__),
        *(
            CODE / f
            for f in (
                "history_wallet.py",
                "mirror_data.py",
                "p21.py",
                "p22.py",
                "smart_rules.py",
                "regime.py",
            )
        ),
    ]
    return p21.digest([VERSION, duckdb.__version__, {p.name: sha(p) for p in files}])


def check_root(root):
    root = root.resolve()
    require(
        not root.is_relative_to(CODE.parent), "Keep local data outside the repository"
    )
    require(
        root != Path("/data").resolve() and not (root / "wallet-v2.db").exists(),
        "Use a separate P23 directory",
    )
    return root


def publish(path, writer):
    # Both files are on the same filesystem. A concurrent reader only sees complete files.
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
    try:
        writer(temp)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def manifest(root, fetch):
    path = root / "manifest.json"
    if not path.exists():
        require(fetch, "No local manifest. Use fetch first.")
        rows = regime.sources()
    else:
        rows = json.loads(path.read_bytes())
    require(
        len(rows) == TOTAL
        and p21.digest([(r["path"], r["size"], r["lfs"]["oid"]) for r in rows])
        == p21.PLAN["manifest"],
        "Unrecognized archive manifest",
    )
    if not path.exists():
        publish(path, lambda p: p.write_text(json.dumps(rows), encoding="utf-8"))
    return rows


def funding(raw, day):
    require(set(raw) == set(COINS), "Funding universe")
    expected = set(range(day // MIN, (day + DAY) // MIN, 60))
    result = {}
    for coin, data in raw.items():
        rates = {int(m): v for m, v in data.items()}
        require(
            len(data) == 24
            and set(rates) == expected
            and all(
                type(v) in (float, int) and math.isfinite(v) for v in rates.values()
            ),
            "Funding coverage " + coin,
        )
        result[coin] = rates
    return result


def inputs(root, row, day, fetch=False):
    path = root / Path(row["path"]).name
    rates_path = path.with_suffix(".json")
    if not path.exists():
        require(fetch, "Missing local Parquet file " + path.name)

        def download(temp):
            with (
                requests.get(
                    wallet.ROOT + "/resolve/" + regime.REVISION + "/" + row["path"],
                    stream=True,
                    timeout=90,
                ) as response,
                temp.open("wb") as stream,
            ):
                response.raise_for_status()
                for block in response.iter_content(2**20):
                    require(
                        stream.tell() + len(block) <= row["size"], "Oversized archive"
                    )
                    stream.write(block)
            require(
                temp.stat().st_size == row["size"] and sha(temp) == row["lfs"]["oid"],
                "Invalid download",
            )

        publish(path, download)
    require(
        path.stat().st_size == row["size"] and sha(path) == row["lfs"]["oid"],
        "Archive checksum",
    )
    if not rates_path.exists():
        require(fetch, "Missing funding " + rates_path.name)
        rates = funding(market.funding(day), day)
        publish(rates_path, lambda p: p.write_text(json.dumps(rates), encoding="utf-8"))
    return path, funding(json.loads(rates_path.read_bytes()), day)


def fetch(root, days):
    root.mkdir(exist_ok=True, parents=True)
    for i, row in enumerate(manifest(root, True)[:days]):
        inputs(root, row, FIRST + i * DAY, True)
        print("Verified", i + 1, row["path"], flush=True)


def connect(root, readonly=False):
    # Never open, attach or migrate a worker database.
    file = root / (VERSION + ".duckdb")
    require(not file.is_symlink(), "Invalid database location")
    require(duckdb.__version__ == "1.4.3", "DuckDB 1.4.3 required for wallet hashes")
    db = duckdb.connect(
        str(file),
        read_only=readonly,
        config={
            "threads": 1,
            "memory_limit": "224MB",
            "preserve_insertion_order": False,
            "temp_directory": str(root / (VERSION + ".scratch")),
            "max_temp_directory_size": "1000MB",
        },
    )
    if not readonly:
        db.execute(
            "create table if not exists scores(day bigint,uid ubigint,pnl double,n bigint,hold double)"
        )
        db.execute(
            "create table if not exists sizes(day bigint,uid ubigint,address varchar,typical double)"
        )
        db.execute(
            "create table if not exists days(idx integer primary key, version varchar, checksum varchar, payload blob)"
        )
    return db


def unpack(row, index):
    require(row is not None, "Missing day " + str(index + 1))
    checksum, blob = row
    raw = gzip.decompress(blob)
    require(
        hashlib.sha256(raw).hexdigest() == checksum, "Corrupt day " + str(index + 1)
    )
    item = json.loads(raw)
    require(item["source"]["day"] == FIRST + index * DAY, "Non-consecutive UTC days")
    item["rates"] = funding(item["rates"], FIRST + index * DAY)
    item["bars"] = {
        c: {int(m): v for m, v in bars.items()} for c, bars in item["bars"].items()
    }
    item["events"] = {int(m): v for m, v in item["events"].items()}
    return item


def read_day(db, index):
    return unpack(
        db.execute("select checksum,payload from days where idx=?", [index]).fetchone(),
        index,
    )


def inventory(db):
    records = db.execute(
        "select idx,version,checksum from days order by idx"
    ).fetchall()
    version = source_id()
    require(
        all(i == n and v == version for n, (i, v, _) in enumerate(records)),
        "Incompatible input version or missing day",
    )
    return [h for _, _, h in records]


def ingest(root, days):
    rows = manifest(root, False)
    with connect(root) as db:
        existing = inventory(db)
        previous = {}
        for i, row in enumerate(rows[:days]):
            day = FIRST + i * DAY
            path, rates = inputs(root, row, day)
            if i < len(existing):
                old = read_day(db, i)
                require(
                    old["source"]["sha"] == row["lfs"]["oid"] and old["rates"] == rates,
                    "Input revision changed. Use a new directory.",
                )
                previous = old["people"]
                continue
            # Query the ranking before today's fills even become visible.
            group = p21.eligible(market.cohort(db, day))
            bars, count = market.collect(db, path, day)
            minutes = {
                m
                for (m,) in db.execute(
                    "select distinct epoch_ms(timestamp)//60000 from read_parquet(?)",
                    [str(path)],
                ).fetchall()
            }
            gaps = p22.coverage(bars, day, minutes)
            # Include yesterday's wallets only to cancel pending confirmations across midnight.
            pool = {uid: [None, 0, 0] for uid in previous}
            pool.update(group)
            batch = p21.group_events(db, pool)
            source = dict(
                day=day,
                path=row["path"],
                sha=row["lfs"]["oid"],
                fills=count,
                funding=p21.digest(rates),
                cohort=p21.digest(sorted(group)),
                wallets=len(group),
                gaps=gaps,
            )
            item = dict(
                source=source,
                bars=bars,
                rates=rates,
                people=sorted(group),
                events=batch,
            )
            raw = json.dumps(
                item, allow_nan=False, sort_keys=True, separators=(",", ":")
            ).encode()
            db.execute("begin")
            try:
                market.save_day(db, day, path)
                db.execute(
                    "insert into days values (?,?,?,?)",
                    [
                        i,
                        source_id(),
                        hashlib.sha256(raw).hexdigest(),
                        gzip.compress(raw, 1, mtime=0),
                    ],
                )
                db.execute("commit")
            except Exception:
                db.execute("rollback")
                raise
            previous = item["people"]
            print("Day", i + 1, "fills", count, "eligible", len(group), flush=True)
