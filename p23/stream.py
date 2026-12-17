"""Closed-minute paper execution. No broker, signing or order transport."""

import json
import math
from pathlib import Path
import sys
import time

from .data import MIN, require
from .paper import PaperBook, PRECISION
from p22_engine import book, candidates
from regime_engine import regime
from risklab_engine import value

MARKETS = set(PRECISION)


def finite(v):
    return type(v) in (float, int) and math.isfinite(v)


def validate(frame):
    minute = frame["minute"]
    require(type(minute) is int and minute > 0, "Invalid UTC minute")
    fields = {"minute", "bars", "funding", "events"}
    if minute % 1440 == 0:
        fields.update(("people", "rankCutoff"))
        require(
            type(frame["rankCutoff"]) is int and frame["rankCutoff"] == minute - 1,
            "Ranking must end on the previous UTC day",
        )
        people = frame["people"]
        require(
            isinstance(people, list)
            and all(isinstance(p, str) and p for p in people)
            and len(set(people)) == len(people),
            "Invalid cohort",
        )
    require(set(frame) == fields, "Unexpected input fields")
    bars, funding = frame["bars"], frame["funding"]
    require(isinstance(bars, dict) and set(bars) <= MARKETS, "Unknown market")
    require(
        isinstance(funding, dict)
        and set(funding) == (MARKETS if minute % 60 == 0 else set())
        and all(finite(v) for v in funding.values()),
        "Missing or unexpected funding",
    )
    for bar in bars.values():
        require(
            isinstance(bar, list) and len(bar) == 5 and all(finite(v) for v in bar),
            "Malformed candle",
        )
        o, high, low, close, volume = bar
        require(
            0 < low <= min(o, close) <= max(o, close) <= high and volume >= 0,
            "Invalid candle",
        )
    require(isinstance(frame["events"], list), "Invalid events")
    seen = set()
    for e in frame["events"]:
        require(
            isinstance(e, list)
            and len(e) == 9
            and isinstance(e[0], str)
            and e[0]
            and e[1] in MARKETS
            and finite(e[2])
            and finite(e[3])
            and type(e[8]) is bool,
            "Invalid wallet event",
        )
        key = (e[0], e[1])
        require(key not in seen, "Duplicate wallet event")
        seen.add(key)


class PaperStream:
    """One ordered stream, six separate ledgers. Reconstruct from source after errors."""

    def __init__(self):
        self.paper = PaperBook()
        self.state = book([])
        self.history = []
        self.expected = None
        self.stopped = False
        self.failed = False
        self.minutes = 0

    def stop(self):
        self.stopped = True

    def accept(self, frame, *, now_ms, final=False):
        self._process(frame, now_ms, final, False)

    def receive(self, frame, *, now_ms):
        """Apply operational interlocks to the wall-clock feed only."""
        self._process(frame, now_ms, False, True)

    def _process(self, frame, now_ms, final, interlocks):
        require(not self.failed, "Stream must be reconstructed")
        self.failed = True
        validate(frame)
        m = frame["minute"]
        require(0 <= now_ms - (m + 1) * MIN < MIN, "Unclosed or stale minute")
        require(
            m == self.expected if self.expected is not None else m % 1440 == 0,
            "Expected consecutive minutes from UTC midnight",
        )
        if m % 1440 == 0:
            self.item = {
                "bars": {c: {} for c in MARKETS},
                "rates": {c: {} for c in MARKETS},
            }
            self.batch = {}
            self.trend = regime(self.history)
            self.paper.begin(self.item)
            self.iterator = candidates(
                self.state, self.batch, set(frame["people"]), m, self.item["bars"]
            )
            self.pending = next(self.iterator)
        minute, ready = self.pending
        require(m == minute, "Signal clock mismatch")
        for coin, bar in frame["bars"].items():
            self.item["bars"][coin][m] = bar
        for coin, rate in frame["funding"].items():
            self.item["rates"][coin][m] = rate
        self.batch[m] = frame["events"]
        if interlocks:
            self._guard(frame)
        self.paper.advance(
            m,
            [] if self.stopped else ready,
            self.item,
            self.state["prior"],
            self.trend,
            final,
        )
        self.pending = next(self.iterator, None)
        if self.pending is None:
            btc = self.item["bars"]["BTC"]
            require(bool(btc), "Missing BTC history")
            self.history = (self.history + [btc[max(btc)][3]])[-21:]
            self.paper.close_day(self.minutes // 1440 + 1)
        self.expected = m + 1
        self.minutes += 1
        if interlocks and any(a["dd"] >= 0.20 for a in self.paper.accounts.values()):
            self.stop()
        self.failed = False

    def _guard(self, frame):
        for a in self.paper.accounts.values():
            if a["dd"] >= 0.20:
                self.stop()
            for position in a["positions"].values():
                bar = frame["bars"].get(position["coin"])
                if not bar or not bar[4]:
                    self.stop()

    def status(self):
        return dict(
            mode="paper",
            minutes=self.minutes,
            nextMinute=self.expected,
            stopped=self.stopped or self.failed,
            accounts=[
                dict(
                    eur=eur,
                    rule=rule,
                    equity=value(a),
                    open=len(a["positions"]),
                    closed=a["closed"],
                    gaps=a["exposed"],
                )
                for (eur, rule), a in self.paper.accounts.items()
            ],
        )


def frames(item):
    start = item["source"]["day"] // MIN
    for m in range(start, start + 1440):
        frame = dict(
            minute=m,
            bars={c: v[m] for c, v in item["bars"].items() if m in v},
            funding={c: v[m] for c, v in item["rates"].items() if m in v},
            events=item["events"].get(m, []),
        )
        if m == start:
            frame.update(people=item["people"], rankCutoff=m - 1)
        yield frame


def check_day(stream, item, expected, state, final):
    for frame in frames(item):
        m = frame["minute"]
        stream.accept(frame, now_ms=(m + 1) * MIN, final=final and m % 1440 == 1439)
    require(not stream.stopped, "Paper safety stop reached")
    for key in ("signals", "confirmed", "missing", "queue", "prior", "close"):
        require(stream.state[key] == state[key], "Minute stream mismatch: " + key)
    require(stream.paper.accounts == expected.accounts, "Minute ledger mismatch")


def main():
    stream = PaperStream()
    print(json.dumps(stream.status()), flush=True)
    while line := sys.stdin.buffer.readline(1048577):
        try:
            require(len(line) <= 1048576, "Oversized input")
            if Path("/control/STOP").exists():
                stream.stop()
            stream.receive(json.loads(line), now_ms=time.time_ns() // 1000000)
            print(json.dumps(stream.status(), allow_nan=False), flush=True)
        except (
            ValueError,
            KeyError,
            TypeError,
            OverflowError,
            ArithmeticError,
            AttributeError,
            IndexError,
            RecursionError,
        ):
            print(
                "Paper input rejected. Reconstruct from trusted history.",
                file=sys.stderr,
            )
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
