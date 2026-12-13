"""Read-only public ETHUSDT linear hourly feed.

The socket only wakes the reconciler. REST is the canonical source after
disconnects, delayed close messages and restarts. Times are UTC milliseconds.
"""

import json
import logging
import math
import time
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import urlopen

from websockets.exceptions import WebSocketException
from websockets.sync.client import connect

HOUR = 3_600_000
SYMBOL = "ETHUSDT"
TOPIC = f"kline.60.{SYMBOL}"
LOG = logging.getLogger(__name__)


def _get(endpoint, **params):
    query = urlencode(dict(category="linear", symbol=SYMBOL, **params))
    for attempt in range(3):
        try:
            with urlopen(
                f"https://api.bybit.com/v5/market/{endpoint}?{query}", timeout=7
            ) as reply:
                payload = json.load(reply)
            if payload["retCode"]:
                raise OSError(f"Bybit {endpoint} returned {payload['retCode']}")
            stamp = int(payload["time"])
            if abs(time.time() * 1000 - stamp) > 30_000:
                raise ValueError("Stale server response or local clock skew")
            result = payload["result"]
            if result["category"] != "linear" or result.get("symbol", SYMBOL) != SYMBOL:
                raise ValueError("Wrong contract")
            return stamp, result["list"]
        except (OSError, HTTPException, ValueError, KeyError, TypeError) as error:
            if attempt == 2:
                raise OSError(f"Unable to read {endpoint}: {error}") from error
            time.sleep(2**attempt)


def quote():
    """Fetch a fresh bid and ask, rejecting invalid or crossed books."""
    _, rows = _get("tickers")
    if len(rows) != 1 or rows[0]["symbol"] != SYMBOL:
        raise ValueError("Unexpected ticker")
    bid, ask = float(rows[0]["bid1Price"]), float(rows[0]["ask1Price"])
    if not 0 < bid <= ask < math.inf:
        raise ValueError("Invalid bid/ask")
    return bid, ask


def funding_at(t_ms: int) -> float:
    """Settlement at the opening of a UTC hour, including a just-opened hour."""
    if t_ms % HOUR:
        raise ValueError("Expected UTC hour boundary")
    if t_ms % (8 * HOUR):
        return 0.0
    _, rows = _get("funding/history", startTime=t_ms, endTime=t_ms + 1, limit=1)
    if (
        len(rows) != 1
        or rows[0]["symbol"] != SYMBOL
        or int(rows[0]["fundingRateTimestamp"]) != t_ms
    ):
        raise ValueError("ETHUSDT settlement not published yet")
    rate = float(rows[0]["fundingRate"])
    if not math.isfinite(rate):
        raise ValueError("Invalid settlement rate")
    return rate


def history(since_ms: int | None = None):
    """Return all closed hours opening at or after since_ms, default 720 hours."""
    server, ticker = _get("tickers")
    if (
        len(ticker) != 1
        or ticker[0]["symbol"] != SYMBOL
        or int(ticker[0]["fundingIntervalHour"]) != 8
    ):
        raise ValueError("Unexpected contract or funding interval")
    end = server // HOUR * HOUR
    first = end - 720 * HOUR if since_ms is None else -(-since_ms // HOUR) * HOUR
    if first >= end:
        return []
    candles = {}
    cursor = end
    while cursor > first:
        count = min(1000, (cursor - first) // HOUR)
        server, rows = _get("kline", interval=60, end=cursor - 1, limit=count)
        if server // HOUR * HOUR != end or len(rows) != count:
            raise ValueError("Incomplete closed hourly candles")
        for row in rows:
            t = int(row[0])
            if not cursor - count * HOUR <= t < cursor or t % HOUR or t in candles:
                raise ValueError("Duplicate or unexpected candle")
            o, h, l, c = map(float, row[1:5])
            if not (0 < l <= o <= h < math.inf and l <= c <= h):
                raise ValueError("Invalid OHLC")
            candles[t] = {"t": t, "o": o, "h": h, "l": l, "c": c, "funding": 0.0}
        cursor -= count * HOUR

    # ETHUSDT currently settles at 00, 08 and 16 UTC. Fail closed if that changes.
    interval = 8 * HOUR
    cursor = end
    while cursor > first:
        start = max(first, cursor - 200 * interval)
        expected = set(range(-(-start // interval) * interval, cursor, interval))
        server, rows = _get(
            "funding/history", startTime=start, endTime=cursor - 1, limit=200
        )
        if server // HOUR * HOUR != end:
            raise ValueError("Exchange hour changed during reconciliation, retry")
        for row in rows:
            stamp = int(row["fundingRateTimestamp"])
            rate = float(row["fundingRate"])
            if (
                row["symbol"] != SYMBOL
                or stamp not in expected
                or not math.isfinite(rate)
            ):
                raise ValueError("Unexpected funding data")
            expected.remove(stamp)
            candles[stamp]["funding"] = rate
        if expected:
            raise ValueError("Missing ETHUSDT funding event")
        cursor = start
    if int(time.time() // 3600) * HOUR > end:
        raise ValueError("Hour changed during reconciliation, retry")
    return [candles[t] for t in range(first, end, HOUR)]


def _events():
    """Generate close and watchdog events. Retry independently of consumer errors."""
    heartbeat = time.monotonic() + 60
    backoff = 1
    while True:
        try:
            with connect(
                "wss://stream.bybit.com/v5/public/linear",
                open_timeout=8,
                close_timeout=2,
            ) as ws:
                ws.send(json.dumps({"op": "subscribe", "args": [TOPIC]}))
                last_ping = last_received = time.monotonic()
                while True:
                    now = time.monotonic()
                    if now >= heartbeat:
                        heartbeat = now + 60
                        yield
                        continue
                    if now - last_received > 45:
                        raise TimeoutError("Socket silent")
                    if now - last_ping >= 18:
                        ws.send('{"op":"ping"}')
                        last_ping = now
                    try:
                        message = json.loads(ws.recv(timeout=min(5, heartbeat - now)))
                    except TimeoutError:
                        continue
                    last_received = time.monotonic()
                    if not isinstance(message, dict):
                        raise TypeError("Invalid public stream message")
                    if message.get("success") is False:
                        raise ValueError("Subscription rejected")
                    if message.get("topic") == TOPIC:
                        backoff = 1
                        if any(row["confirm"] is True for row in message["data"]):
                            heartbeat = last_received + 60
                            yield
        except (WebSocketException, OSError, ValueError, KeyError, TypeError) as error:
            LOG.warning("Public stream disconnected, using REST watchdog: %s", error)
            time.sleep(max(0, min(backoff, heartbeat - time.monotonic())))
            backoff = min(60, backoff * 2)
            if time.monotonic() >= heartbeat:
                heartbeat = time.monotonic() + 60
                yield


def listen(callback):
    """Block until interrupted. The callback owns its error and state handling."""
    for _ in _events():
        callback()
