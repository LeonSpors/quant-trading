"""Public Bybit history with a manifest, validation and a point-in-time panel.

Only unauthenticated market-data endpoints are read. Nothing here can reach an
account or an order route. A snapshot is frozen at a UTC end date, stored as
plain CSV and described by a manifest of SHA-256 digests, so every backtest
can name the exact data it used. Closed (delisted) contracts are downloaded
as well, which removes survivorship from the universe.

Current contract filters are back-applied. Historical filter changes are not
published and remain a documented limitation.
"""

from __future__ import annotations

import hashlib
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

API = "https://api.bybit.com/v5/market/"
DAY = 86_400_000
STABLE = {"USDC", "BUSD", "DAI", "TUSD", "USDE", "FDUSD", "USDD", "PYUSD", "USD1"}
_LOCK = threading.Lock()
_last = 0.0


def _get(endpoint: str, pace: float = 0.11) -> dict:
    """One throttled public request with retries. Raises on an API error."""
    global _last
    for attempt in range(6):
        with _LOCK:
            time.sleep(max(0.0, _last + pace - time.monotonic()))
            _last = time.monotonic()
        try:
            with urlopen(API + endpoint, timeout=30) as response:
                payload = json.load(response)
            if payload["retCode"]:
                raise ValueError(payload["retMsg"])
            return payload["result"]
        except (ValueError, OSError):
            if attempt == 5:
                raise
            time.sleep(2**attempt)
    raise AssertionError("unreachable")


def instruments(category: str = "linear") -> list[dict]:
    """All perpetual specs including closed contracts (spot: trading pairs)."""
    out = []
    for status in ("Trading", "Closed") if category == "linear" else ("Trading",):
        cursor = ""
        while True:
            page = _get(
                f"instruments-info?category={category}&limit=1000&status={status}"
                + (f"&cursor={cursor}" if cursor else "")
            )
            for spec in page["list"]:
                spec["_status"] = status
                out.append(spec)
            cursor = page.get("nextPageCursor", "")
            if not cursor:
                break
    return out


FLOOR = 1_577_836_800_000  # 2020-01-01, before the first linear USDT contract


def klines(category: str, symbol: str, end_ms: int, interval: str = "D", floor_ms: int = FLOOR) -> list[list[str]]:
    """Completed bars strictly before end_ms, oldest first, as delivered.

    Walks fixed windows back to the floor. A short or empty page is not the
    end of history: the API only looks 1000 bars behind `end`, so a contract
    that stopped trading long ago returns nothing for recent windows.
    """
    width = DAY if interval == "D" else int(interval) * 60_000
    rows: dict[int, list[str]] = {}
    cursor = end_ms
    while cursor > floor_ms:
        begin = cursor - 1000 * width
        page = _get(
            f"kline?category={category}&symbol={symbol}&interval={interval}"
            f"&limit=1000&start={begin}&end={cursor - 1}"
        )["list"]
        stamps = [int(r[0]) for r in page]
        if stamps and (max(stamps) >= cursor or min(stamps) < begin or len(set(stamps)) != len(stamps)):
            raise ValueError(f"{symbol} invalid kline page")
        rows.update({int(r[0]): r for r in page})
        cursor = begin
    return [rows[t] for t in sorted(rows) if t + width <= end_ms]


def funding(symbol: str, end_ms: int) -> list[tuple[int, str]]:
    """Every published funding settlement at or before end_ms, oldest first."""
    rows: dict[int, str] = {}
    cursor = end_ms + 1
    while True:
        page = _get(
            f"funding/history?category=linear&symbol={symbol}&limit=200&endTime={cursor - 1}"
        )["list"]
        if not page:
            break
        stamps = [int(r["fundingRateTimestamp"]) for r in page]
        if max(stamps) >= cursor:
            raise ValueError(f"{symbol} invalid funding page")
        rows.update({int(r["fundingRateTimestamp"]): r["fundingRate"] for r in page})
        cursor = min(stamps)
        if len(page) < 200:
            break
    return sorted(rows.items())


def _write(path: Path, header: str, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="\n", encoding="ascii") as handle:
        handle.write(header + "\n")
        for row in rows:
            handle.write(",".join(str(x) for x in row) + "\n")
    tmp.replace(path)


def _is_usdt_perp(spec: dict) -> bool:
    return (
        spec.get("contractType") == "LinearPerpetual"
        and spec.get("quoteCoin") == "USDT"
        and spec.get("baseCoin") not in STABLE
    )


def download(root: Path, end: str, funding_top: int = 40, spot: tuple[str, ...] = (), workers: int = 6, log=print) -> Path:
    """Freeze a snapshot of daily bars and funding up to the UTC date `end` (exclusive).

    Funding is fetched for every contract that was ever among the `funding_top`
    most traded on a trailing 30-day median, measured point in time.
    Existing files are reused, so an interrupted download can be resumed.
    """
    root = Path(root)
    end_ms = int(pd.Timestamp(end).value // 10**6)
    spec_path = root / "specs.json"
    if spec_path.exists():
        specs = json.loads(spec_path.read_text())
    else:
        specs = [s for s in instruments("linear") if _is_usdt_perp(s)]
        root.mkdir(parents=True, exist_ok=True)
        spec_path.write_text(json.dumps(specs, sort_keys=True, indent=0))
    symbols = sorted({s["symbol"] for s in specs})
    log(f"{len(symbols)} USDT perpetuals including closed contracts")

    def bars(symbol, category="linear"):
        path = root / ("kline_D" if category == "linear" else "spot_D") / f"{symbol}.csv"
        if not path.exists():
            _write(path, "ts,open,high,low,close,volume,turnover", klines(category, symbol, end_ms))

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(bars, symbols))
        list(pool.map(lambda s: bars(s, "spot"), spot))
    turnover = pd.DataFrame(
        {s: _read(root / "kline_D" / f"{s}.csv")["turnover"] for s in symbols}
    )
    member = _top(turnover, funding_top, 30)
    chosen = sorted(member.columns[member.any()])
    log(f"{len(chosen)} contracts were ever in the top {funding_top}; fetching funding")

    def rates(symbol):
        path = root / "funding" / f"{symbol}.csv"
        if not path.exists():
            _write(path, "ts,rate", funding(symbol, end_ms))

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(rates, chosen))
    write_manifest(root, end)
    return root


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*") if p.is_file() and p.name != "manifest.json" and p.suffix != ".tmp")


def write_manifest(root: Path, end: str) -> dict:
    files = {p.relative_to(root).as_posix(): _digest(p) for p in _files(root)}
    identity = hashlib.sha256("\n".join(f"{k}:{v}" for k, v in files.items()).encode()).hexdigest()
    manifest = dict(source=API, end=end, created=pd.Timestamp.now(tz="UTC").isoformat(), id=identity, files=files)
    (root / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True))
    return manifest


def verify(root: Path) -> str:
    """Return the dataset id after rechecking every digest. Raises on drift."""
    root = Path(root)
    manifest = json.loads((root / "manifest.json").read_text())
    found = {p.relative_to(root).as_posix(): _digest(p) for p in _files(root)}
    if found != manifest["files"]:
        changed = sorted(set(found.items()) ^ set(manifest["files"].items()))
        raise ValueError(f"Dataset differs from manifest: {changed[:5]}")
    return manifest["id"]


def _read(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    frame.index = pd.to_datetime(frame.pop("ts"), unit="ms")
    return frame.astype(float)


def _top(turnover: pd.DataFrame, top: int, window: int) -> pd.DataFrame:
    """Membership at row t uses the trailing median through t. Ties use column order."""
    liquidity = turnover.rolling(window, min_periods=window).median()
    rank = liquidity.rank(axis=1, ascending=False, method="first")
    return (rank <= top) & liquidity.gt(0)


@dataclass
class Panel:
    """Aligned daily arrays [time x symbol]. NaN marks an unlisted or missing bar.

    funding[t] is the sum of rates settled in (t, t + 1 day], i.e. what a
    position held through bar t pays (positive rate: long pays short).
    """

    index: pd.DatetimeIndex
    symbols: list[str]
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    turnover: np.ndarray
    funding: np.ndarray
    step: np.ndarray
    min_qty: np.ndarray
    min_notional: np.ndarray
    spot: np.ndarray
    dataset: str = "unverified"

    def frame(self, name: str) -> pd.DataFrame:
        return pd.DataFrame(getattr(self, name), index=self.index, columns=self.symbols)

    def select(self, symbols=None, until=None) -> "Panel":
        """A copy restricted to symbols and to bars at or before `until`."""
        cols = [self.symbols.index(s) for s in symbols] if symbols is not None else list(range(len(self.symbols)))
        rows = len(self.index) if until is None else int(self.index.searchsorted(pd.Timestamp(until), "right"))
        cut = lambda a: a[:rows][:, cols].copy()  # noqa: E731
        return Panel(
            self.index[:rows], [self.symbols[c] for c in cols],
            cut(self.open), cut(self.high), cut(self.low), cut(self.close), cut(self.turnover), cut(self.funding),
            self.step[cols].copy(), self.min_qty[cols].copy(), self.min_notional[cols].copy(), self.spot[cols].copy(),
            self.dataset,
        )

    def universe(self, top: int = 10, window: int = 30, history: int = 120) -> pd.DataFrame:
        """Point-in-time liquid perpetuals: trailing median turnover rank and age.

        Row t is known at the close of bar t. Spot columns are never members.
        """
        turnover = self.frame("turnover")
        turnover.loc[:, self.spot] = np.nan
        aged = self.frame("close").notna().rolling(history, min_periods=history).sum().eq(history)
        liquidity = turnover.rolling(window, min_periods=window).median().where(aged)
        rank = liquidity.rank(axis=1, ascending=False, method="first")
        return (rank <= top) & liquidity.gt(0)


def load(root: Path, check: bool = True) -> Panel:
    """Read a snapshot into a panel. Spot columns are suffixed with '.S'."""
    root = Path(root)
    dataset = verify(root) if check else "unverified"
    specs = {s["symbol"]: s for s in json.loads((root / "specs.json").read_text())}
    frames, funds, names, spot = [], {}, [], []
    for path in sorted((root / "kline_D").glob("*.csv")):
        frame = _read(path)
        if len(frame):
            frames.append(frame); names.append(path.stem); spot.append(False)
    for path in sorted((root / "spot_D").glob("*.csv")):
        frame = _read(path)
        if len(frame):
            frames.append(frame); names.append(path.stem + ".S"); spot.append(True)
    index = pd.date_range(min(f.index[0] for f in frames), max(f.index[-1] for f in frames), freq="D")
    grid = lambda col: np.column_stack([f[col].reindex(index).to_numpy() for f in frames])  # noqa: E731
    fund = np.zeros((len(index), len(names)))
    for i, name in enumerate(names):
        path = root / "funding" / f"{name}.csv"
        if spot[i] or not path.exists():
            if not spot[i]:
                fund[:, i] = np.nan
            continue
        rates = pd.read_csv(path)
        # A settlement exactly at 00:00 belongs to the bar that just ended.
        day = pd.to_datetime(rates["ts"] - 1, unit="ms").dt.floor("D")
        fund[:, i] = rates["rate"].groupby(day).sum().reindex(index, fill_value=0.0).to_numpy()
    lot = lambda name, key, default: float(  # noqa: E731
        specs.get(name.removesuffix(".S"), {}).get("lotSizeFilter", {}).get(key) or default
    )
    return Panel(
        index, names, grid("open"), grid("high"), grid("low"), grid("close"), grid("turnover"), fund,
        np.array([lot(n, "qtyStep", 1e-6) if not s else 1e-6 for n, s in zip(names, spot)]),
        np.array([lot(n, "minOrderQty", 0.0) if not s else 0.0 for n, s in zip(names, spot)]),
        np.array([lot(n, "minNotionalValue", 5.0) if not s else 5.0 for n, s in zip(names, spot)]),
        np.array(spot), dataset,
    )


def validate(panel: Panel) -> dict:
    """Count data problems per symbol. Nothing is repaired or interpolated."""
    report = {}
    o, h, l, c, v = panel.open, panel.high, panel.low, panel.close, panel.turnover
    listed = np.isfinite(c)
    for i, name in enumerate(panel.symbols):
        rows = np.flatnonzero(listed[:, i])
        if not len(rows):
            report[name] = dict(bars=0)
            continue
        span = slice(rows[0], rows[-1] + 1)
        ok = listed[span, i]
        with np.errstate(invalid="ignore"):
            bad = (
                (l[span, i] <= 0)
                | (l[span, i] > np.minimum(o[span, i], c[span, i]))
                | (h[span, i] < np.maximum(o[span, i], c[span, i]))
            ) & ok
            ret = np.abs(np.diff(np.log(c[span, i][ok])))
        entry = dict(
            bars=int(ok.sum()),
            first=str(panel.index[rows[0]].date()),
            last=str(panel.index[rows[-1]].date()),
            gaps=int((~ok).sum()),
            bad_ohlc=int(bad.sum()),
            zero_turnover=int(((v[span, i] <= 0) & ok).sum()),
            jumps_over_50pct=int((ret > np.log(1.5)).sum()),
            ended=bool(rows[-1] < len(panel.index) - 1),
            funding_before_first_bar=int((np.nan_to_num(panel.funding[: rows[0], i]) != 0).sum()),
            funding=bool(np.isfinite(panel.funding[span, i]).all()),
        )
        report[name] = entry
    return report
