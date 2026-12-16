"""Earlier, non-overlapping hourly price tests. No wallet inference from candles."""

import time
import traceback

from history import ROOT, cached, read, write
from history_wallet import DAY, FIRST, MIN
from regime_engine import COINS, fresh, run, snapshot
from trail import publish

SPAN = 1096
BEGIN = FIRST - SPAN * DAY


def fetch(c, kind):
    rows = {}
    interval = 60 if kind == "Linear" else 480
    for i in range(0, SPAN, 40):
        a = BEGIN + i * DAY
        b = min(a + 40 * DAY, FIRST)
        block = cached(kind, c, a, b)
        if [x[0] for x in block] != list(range(a, b, interval * MIN)):
            (ROOT / kind / f"{c}-{a}-{b}.gz").unlink(missing_ok=True)
            raise ValueError(f"{kind} {c} incomplete")
        rows.update({t // MIN: v for t, *v in block})
    return rows


def replay():
    s = fresh(old=True)
    data = {c: fetch(c, "Linear") for c in COINS}
    funding = {c: {m: v[0] for m, v in fetch(c, "Funding").items()} for c in COINS}
    for day in range(SPAN):
        start = BEGIN // MIN + day * 1440
        bars = {
            c: {t: data[c][t] for t in range(start, start + 1440, 60)} for c in COINS
        }
        run(s, start, {}, {}, bars, funding, final=day == SPAN - 1, stride=60)
    return snapshot(s)


def worker():
    file = ROOT / "older.gz"
    while True:
        try:
            if not file.exists():
                write(file, replay())
            publish(older=read(file), olderStart=BEGIN, olderError=None)
            return
        except Exception as exc:  # noqa: BLE001 - retry independently of the wallet replay
            traceback.print_exc()
            publish(olderError=type(exc).__name__)
            time.sleep(120)
