import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from history_wallet import DAY, FIRST, MIN, connect
from trail import advance, lock_forward, public_forward, verify
from trail_engine import CASES, execute_stop, fresh, run, snapshot, tick_lookup


def sample(s=None, start=0, last=True):
    s = s or fresh()
    m = start
    bars = {m + i: [100, 100, 100, 100, 10000] for i in range(1440)}
    bars[m + 1] = [100, 110, 99, 108, 10000]
    bars[m + 2] = [101, 103, 87, 95, 10000]
    bars[m + 3] = [93, 94, 90, 93, 10000]
    e = ["42", "BTC", 0, 1, 1000, 0, 10, 5, True]
    ticks = lambda c, t: [(t * 60000, 1, 101), (t * 60000 + 1010, 2, 94)]
    run(
        s,
        start,
        {m: [e]},
        {"42"},
        {"BTC": bars},
        {"BTC": dict.fromkeys(range(m, m + 1440, 60), 0.0)},
        ticks,
        last,
    )
    return s


def find(s, case, lev=3):
    return next(
        x
        for x in s["accounts"]
        if x["mode"] == case and not x["mix"] and x["lev"] == lev
    )


class Trailing(unittest.TestCase):
    def test_fill_paths(self):
        s = sample()
        self.assertEqual(len(s["accounts"]), 36)
        for case, px in zip(CASES, [93, 94, 93, None, 87, 101]):
            if px:
                a = find(s, case)
                p = a["journal"][0]
                self.assertEqual(p["exit"], px)
                self.assertEqual(p["trigger"], 2)
                self.assertAlmostEqual(p["threshold"], 104.5)
                self.assertAlmostEqual(a["cash"], 100 + p["net"] - a["ops"])
        self.assertAlmostEqual(
            find(s, CASES[2])["journal"][0]["fees"],
            2 * find(s, CASES[0])["journal"][0]["fees"],
        )
        self.assertAlmostEqual(find(s, CASES[0], 1)["journal"][0]["q"], 0.5)
        self.assertAlmostEqual(find(s, CASES[0], 2)["journal"][0]["q"], 1)

    def test_short_and_tick_delay(self):
        p = {"side": -1, "limit": 105, "coin": "BTC"}
        self.assertIsNone(
            execute_stop(
                p,
                CASES[1],
                [100, 106, 99, 104, 500],
                2,
                lambda c, t: [(179900, 1, 106)],
            )
        )
        self.assertEqual(p["due"], 180900)
        self.assertEqual(p["out"], "Stop")

    def test_restart(self):
        s = sample(last=False)
        again = json.loads(json.dumps(s))
        self.assertEqual(snapshot(sample(again, 1440)), snapshot(sample(s, 1440)))

    def test_forward_protocol(self):
        with tempfile.TemporaryDirectory() as tmp, connect(Path(tmp)) as db:
            verify(db)
            with patch("trail.cohort", return_value={"42": ["a", 100, 5]}):
                f = lock_forward(db, FIRST + 1)
            self.assertEqual(lock_forward(db, FIRST + 5 * DAY)["hash"], f["hash"])
            self.assertEqual(f["start"], FIRST + DAY)
            self.assertFalse(advance(db, f, FIRST + DAY))
            self.assertIsNone(public_forward(f)["result"])
            self.assertNotIn("people", public_forward(f))
            f["state"]["days"] = 29
            end = f["end"]
            db.execute("insert into windows values (?)", [end - 15 * MIN])
            with (
                patch("trail.candles", return_value={}),
                patch("trail.funding", return_value={}),
            ):
                self.assertTrue(advance(db, f, end + DAY))
            self.assertEqual(len(public_forward(f)["result"]["rows"]), 1)
            self.assertFalse(advance(db, f, end + DAY))

    def test_print_order(self):
        with tempfile.TemporaryDirectory() as tmp, connect(Path(tmp)) as db:
            db.execute(
                "create temp table fills as select * from (values ('BTC',9,1,80),('BTC',2,2,90),('BTC',2,2,90),('BTC',60000,1,100)) t(c,t,tid,px)"
            )
            self.assertEqual(tick_lookup(db)("BTC", 0), [(2, 2, 90), (9, 1, 80)])
