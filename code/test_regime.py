import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import selection_engine
from history_wallet import DAY, FIRST, MIN, connect
from regime import advance, lock_forward, public_forward, verify
from regime_engine import OPS, direction, fresh, market, move, regime, run, snapshot
from test_selection import E


def data(start):
    bars = {
        c: {start + i: [100, 100, 100, 100, 50000] for i in range(1440)}
        for c in ["BTC", "ETH"]
    }
    bars["BTC"][start + 5] = [100, 103, 100, 102, 50000]
    bars["BTC"][start + 6] = [101, 101, 100, 101, 50000]
    rates = {c: dict.fromkeys(range(start, start + 1440, 60), 0.0) for c in bars}
    return bars, rates


def day(s, i=0):
    m = i * 1440
    run(s, m, {m: [E]}, {"42"}, *data(m))
    return s


class RegimeTests(unittest.TestCase):
    def test_completed_closes(self):
        self.assertEqual(regime([100] * 7 + [105]), 0)
        self.assertEqual(regime([100] * 7 + [95]), 0)
        self.assertEqual(regime([100] * 7 + [96]), -1)
        self.assertEqual(direction("BTC", [100] * 20 + [101]), 1)
        self.assertEqual(direction("ETH", [100, 98]), 1)
        self.assertEqual(direction("ETH", [100, 102]), -1)

    def test_gate_and_paired_control(self):
        s = fresh()
        s["daily"]["BTC"] = [100] * 7 + [99]
        day(s)
        a = s["accounts"][0]
        self.assertEqual(a["positions"]["2"]["start"], 6)
        self.assertFalse(s["accounts"][2]["positions"])
        self.assertEqual(s["books"][2]["blocked"], 1)
        prev = selection_engine.fresh()
        prev["accounts"] = [
            x
            for x in prev["accounts"]
            if x["rule"] == "Bestätigung" and x["mode"] == "Folgeminute"
        ]
        selection_engine.run(prev, 0, {0: [E]}, {"42"}, *data(0), None)
        for i in (0, 1):
            self.assertEqual(prev["accounts"][i]["series"], s["books"][i]["series"])
            self.assertEqual(prev["accounts"][i]["dd"], s["books"][i]["dd"])

    def test_separate_capital(self):
        s = day(fresh())
        x = snapshot(s)
        self.assertEqual(len(x["rows"]), 24)
        self.assertEqual(len(fresh(old=True)["books"]), 8)
        self.assertTrue(all(r["ops"] == OPS and r["hit"] is None for r in x["rows"]))
        self.assertAlmostEqual(s["accounts"][4]["positions"]["2"]["q"] * 101, 50)
        self.assertAlmostEqual(
            x["rows"][4]["net"] * 100,
            x["rows"][4]["gross"] - x["rows"][4]["cost"] - OPS,
        )
        self.assertEqual(x["rows"][12]["cost"], 2 * x["rows"][0]["cost"])

    def test_market_funding_exit(self):
        p = market("ETH", 100, False, False)
        p.update(pending=True, side=-1)
        move(p, [100, 100, 90, 90, 10000], 0.5, 50000, False)
        self.assertAlmostEqual(p["cash"], 110 - 0.085)
        move(p, [90, 90, 90, 90, 10000], 0.01, 50000, True)
        self.assertEqual(p["q"], 0)
        self.assertAlmostEqual(p["cash"], 110 + 0.90 - 0.00085 * 190)

    def test_reset_and_restart(self):
        s = day(fresh())
        other = json.loads(json.dumps(s))
        self.assertEqual(snapshot(day(s, 1)), snapshot(day(other, 1)))
        new = fresh(prior=s)
        self.assertEqual(new["days"], 0)
        self.assertFalse(new["accounts"][0]["positions"])
        self.assertEqual(new["daily"], s["daily"])
        self.assertEqual(new["books"][0]["series"], [100.0])

    def test_forward_sealed(self):
        with tempfile.TemporaryDirectory() as tmp, connect(Path(tmp)) as db:
            verify(db)
            with patch("regime.cohort", return_value={"42": ["x", 5, 6]}):
                f = lock_forward(db, FIRST + 1)
            self.assertEqual(lock_forward(db, FIRST + DAY * 3)["hash"], f["hash"])
            self.assertFalse(advance(db, f, f["start"]))
            f["state"]["days"] = 29
            db.execute("insert into windows values (?)", [f["end"] - 900000])
            self.assertIsNone(public_forward(f)["result"])
            bars, rates = data((f["end"] - DAY) // MIN)
            with (
                patch("regime.candles", return_value=bars),
                patch("regime.funding", return_value=rates),
            ):
                self.assertTrue(advance(db, f, f["end"] + DAY))
            self.assertEqual(len(public_forward(f)["result"]["rows"]), 24)
            self.assertFalse(advance(db, f, f["end"] + DAY))
