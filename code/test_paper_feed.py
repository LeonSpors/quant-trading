import json
import unittest
from unittest.mock import patch

import paper_feed as f

END = f.HOUR * 2000


def fake_market(endpoint, **params):
    if endpoint == "tickers":
        return END + 1, [{"symbol": f.SYMBOL, "fundingIntervalHour": "8"}]
    if endpoint == "kline":
        end = params["end"] + 1
        return END + 1, [
            [end - i * f.HOUR, 100, 103, 99, 102] for i in range(1, params["limit"] + 1)
        ]
    if endpoint == "funding/history":
        return END + 1, [
            {"symbol": f.SYMBOL, "fundingRate": "0.001", "fundingRateTimestamp": str(t)}
            for t in range(0, END + 1, 8 * f.HOUR)
            if params["startTime"] <= t <= params["endTime"]
        ]
    raise AssertionError(endpoint)


class PublicFeedTests(unittest.TestCase):
    @patch.object(f.time, "time", return_value=END / 1000 - 1)
    @patch.object(f, "_get", side_effect=fake_market)
    def test_paginated_history_and_funding(self, fetch, clock):
        bars = f.history(0)
        self.assertEqual(len(bars), 2000)
        self.assertEqual([x["t"] for x in bars], list(range(0, END, f.HOUR)))
        self.assertEqual(sum(bool(x["funding"]) for x in bars), 250)
        self.assertEqual(bars[-8]["funding"], 0.001)
        self.assertEqual(bars[-1]["funding"], 0)
        self.assertEqual(len(f.history()), 720)
        self.assertEqual(f.history(END), [])
        self.assertEqual(f.history(END - 2 * f.HOUR + 1), bars[-1:])

    def test_bad_history(self):
        for kind in ("missing", "duplicate", "ohlc", "funding"):

            def corrupt(endpoint, kind=kind, **params):
                stamp, rows = fake_market(endpoint, **params)
                if endpoint == "kline":
                    if kind == "missing":
                        rows.pop()
                    if kind == "duplicate":
                        rows[0] = rows[1]
                    if kind == "ohlc":
                        rows[0][1] = "nan"
                if endpoint == "funding/history" and kind == "funding":
                    rows.pop()
                return stamp, rows

            with (
                self.subTest(kind=kind),
                patch.object(f, "_get", side_effect=corrupt),
                self.assertRaises(ValueError),
            ):
                f.history()

    @patch.object(f, "_get", side_effect=fake_market)
    def test_settlement(self, fetch):
        self.assertEqual(f.funding_at(END), 0.001)
        self.assertEqual(f.funding_at(END - f.HOUR), 0)
        with self.assertRaises(ValueError):
            f.funding_at(END + 8 * f.HOUR)

    @patch.object(f, "_get")
    def test_crossed_book(self, fetch):
        fetch.return_value = (
            END,
            [{"symbol": f.SYMBOL, "bid1Price": 101, "ask1Price": 100}],
        )
        with self.assertRaises(ValueError):
            f.quote()

    @patch.object(f.time, "sleep")
    @patch.object(f, "urlopen")
    def test_stale_data_retried_then_rejected(self, request, sleep):
        request.return_value.__enter__.return_value.read.return_value = (
            b'{"retCode":0,"time":1}'
        )
        with self.assertRaises(OSError):
            f.quote()
        self.assertEqual(request.call_count, 3)
        self.assertEqual(sleep.call_count, 2)

    @patch.object(f, "connect")
    def test_only_confirmed_closes_wake_consumer(self, connect):
        ws = connect.return_value.__enter__.return_value
        ws.recv.side_effect = [
            json.dumps({"topic": f.TOPIC, "data": [{"confirm": flag}]})
            for flag in (False, True)
        ]
        events = f._events()
        next(events)
        events.close()
        self.assertEqual(ws.recv.call_count, 2)

    @patch.object(f, "connect", side_effect=OSError("offline"))
    def test_watchdog_without_socket(self, connect):
        clock = [0]

        def advance(seconds):
            clock[0] += seconds

        with (
            patch.object(f.time, "monotonic", side_effect=lambda: clock[0]),
            patch.object(f.time, "sleep", side_effect=advance),
            self.assertLogs(f.LOG, level="WARNING"),
        ):
            events = f._events()
            next(events)
            self.assertEqual(clock[0], 60)
            events.close()
