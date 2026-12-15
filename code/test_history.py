import json
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch

import history
import numpy as np
from history_stats import DAY, monte, report, simulate
from history_wallet import FIRST, MIN, connect, price_pair, rank, summarize


def fixture(days=120):
    p = np.exp(np.arange(days * 24)[:, None] * 0.0002) * np.arange(1, 9)[None, :]
    return np.stack([p, p * 1.005, p * 0.99, p * 1.001, p * 0 + 100000], axis=2)


class HistoryHTTP(unittest.TestCase):
    def test_private_routes(self):
        with history.ThreadingHTTPServer(("127.0.0.1", 0), history.Handler) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                conn = HTTPConnection(*server.server_address, timeout=3)
                with patch.object(history, "state", {"private": 42}):
                    with patch.object(
                        history.json, "dumps", side_effect=AssertionError
                    ):
                        conn.request("GET", "/health")
                        response = conn.getresponse()
                        self.assertEqual(response.status, 200)
                        self.assertEqual(response.read(), b'{"ok":true}')
                    conn.request("GET", "/backtest")
                    self.assertEqual(
                        json.loads(conn.getresponse().read()), history.state
                    )
                    conn.request("GET", "/unknown")
                    self.assertEqual(conn.getresponse().status, 404)
            finally:
                server.shutdown()
                thread.join()

    def test_disconnects_only(self):
        handler = object.__new__(history.Handler)
        for error in (BrokenPipeError, ConnectionResetError, OSError):
            handler.close_connection = False
            with patch.object(
                history.BaseHTTPRequestHandler, "handle_one_request", side_effect=error
            ):
                if error is OSError:
                    self.assertRaises(OSError, handler.handle_one_request)
                else:
                    handler.handle_one_request()
                    self.assertTrue(handler.close_connection)


class Historical(unittest.TestCase):
    def test_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "test.gz"
            history.write(file, [history.START, history.CUT])
            self.assertEqual(
                history.read(file), [history.CUT - 1096 * DAY, history.CUT]
            )
            self.assertEqual(len(history.COINS), 8)

    def test_solvency(self):
        x = np.full(400, -0.04)
        result = report(0, x, x, np.ones(400))
        self.assertEqual(result["full"]["net"], -1)
        self.assertLess(result["full"]["trades"], 400)
        self.assertEqual(result["full"]["dd"], 1)
        self.assertEqual(result["curve"][-1][2], -1)
        self.assertGreater(result["hold"]["net"], -1)
        self.assertGreaterEqual(monte(x)["q"][0], -1)

    def test_grid(self):
        p = fixture()
        rows = simulate(0, p) + simulate(0, p, np.zeros(p.shape[:2]))
        self.assertEqual(len(rows), 105)
        json.dumps(rows, allow_nan=False)
        self.assertEqual(rows[0]["hold"]["days"], 30)
        self.assertGreater(rows[0]["full"]["trades"], 0)
        self.assertGreater(rows[0]["full"]["gross"], rows[0]["full"]["net"])
        self.assertGreater(rows[0]["full"]["net"], rows[21]["full"]["net"])
        self.assertEqual(rows[35]["full"]["trades"], 0)
        self.assertAlmostEqual(rows[35]["full"]["net"], -120 * 12 / 36500)

    def test_future(self):
        p = fixture()
        old = simulate(0, p)
        p[90 * 24 :, :, :4] *= 10
        for r, v in zip(old, simulate(0, p)):
            if "curve" in r:
                self.assertEqual(r["curve"][:90], v["curve"][:90])

    def test_maker_touch(self):
        p = fixture()
        p[:, :, 2] = p[:, :, 0]
        self.assertEqual(simulate(0, p)[7]["full"]["trades"], 0)

    def test_funding(self):
        p = fixture(30)
        rate = np.zeros(p.shape[:2])
        neutral = simulate(0, p, rate)
        rate[::8] = 0.001
        self.assertLess(
            simulate(0, p, rate)[0]["full"]["net"], neutral[0]["full"]["net"]
        )

    def test_draws(self):
        x = np.random.default_rng(42).normal(0.001, 0.01, 100)
        self.assertIsNone(monte(x[:89]))
        self.assertEqual(monte(x), monte(x))
        self.assertEqual(sum(monte(x)["bins"]), 10000)
        self.assertEqual(monte(-np.ones(100) * 0.001)["loss"], 1)
        self.assertIsNone(report(0, x, x, np.zeros(100))["mc"])

    def test_ranking(self):
        with tempfile.TemporaryDirectory() as tmp, connect(Path(tmp)) as db:
            for day in range(6):
                db.execute(
                    "insert into scores values (?,1,?,5,4)",
                    [day * DAY, 1 if day < 5 else -100],
                )
            self.assertFalse(rank(db, 4 * DAY)[0])
            self.assertEqual(rank(db, 5 * DAY)[0], [1])
            self.assertFalse(rank(db, 6 * DAY)[0])

    def test_execution(self):
        t = FIRST // MIN
        b = {"BTC": {m: (100, 1000) for m in range(t - 5, t + 62)}}
        b["BTC"][t] = (80, 1000)
        g, n = price_pair(b, "BTC", FIRST, 1)
        self.assertEqual(g, 0)
        self.assertAlmostEqual(n, -0.0014)
        self.assertIsNone(price_pair(b, "BTC", FIRST, 60))
        self.assertEqual(len(summarize([{"totals": [[[0, 0, 0, 0, 0]] * 5] * 12}])), 60)
