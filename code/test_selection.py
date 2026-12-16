import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import trail_engine
from history_wallet import DAY, FIRST, connect
from selection import advance, lock_forward, public_forward, verify
from selection_engine import (
    AUDIT,
    CASES,
    RULES,
    confirmed,
    fresh,
    leverage,
    report,
    run,
    skip,
    snapshot,
    update_price,
)

E = ["42", "BTC", 0, 1, 1000, 0, 10, 5, True]


def find(s, rule, case=CASES[0], lev=2):
    return next(
        a
        for a in s["accounts"]
        if a["rule"] == rule and a["mode"] == case and a["base"] == lev
    )


def sample(s, engine=run, offset=0):
    b = {offset + i: [100, 100, 100, 100, 10000] for i in range(1440)}
    b[offset + 2] = [100, 101, 93, 94, 10000]
    b[offset + 3] = [94, 96, 93, 95, 10000]
    b[offset + 5] = [100, 102, 100, 101, 10000]

    def ticks(c, t):
        return [(t * 60000, 1, 94), (t * 60000 + 1100, 2, 95)]

    engine(
        s,
        offset,
        {offset: [E], offset + 10: [E]},
        {"42"},
        {"BTC": b},
        {"BTC": dict.fromkeys(range(offset, offset + 1440, 60), 0.0)},
        ticks,
        False,
    )
    return s


class Selection(unittest.TestCase):
    def test_paired_controls(self):
        old = sample(trail_engine.fresh(), trail_engine.run)
        new = sample(fresh())
        self.assertEqual(len(new["accounts"]), 236)
        for a in old["accounts"]:
            if a["lev"] == 1 or a["mix"] or a["mode"] not in CASES[:4]:
                continue
            rule = AUDIT[2] if a["mode"] == CASES[3] else RULES[0]
            other = find(new, rule, a["mode"], a["lev"])
            for k in ["series", "positions", "journal", "dd", "failures"]:
                self.assertEqual(a[k], other[k])
        self.assertEqual(find(new, RULES[2])["positions"]["2"]["start"], 6)
        self.assertEqual(find(new, RULES[3])["skips"], 1)
        self.assertFalse(find(new, RULES[3])["positions"])
        self.assertTrue(find(new, RULES[0])["positions"])

    def test_confirmation_cancelled(self):
        s = fresh()
        s["signals"] = [[6, E, 100]]
        self.assertEqual(
            confirmed(s, 4, {("42", "BTC"): ["42", "BTC", 1, 0, 0, 0, 0, 0, True]}), []
        )
        self.assertFalse(s["signals"])

    def test_sizing(self):
        s = fresh()
        a = find(s, RULES[4])
        for cash, expected in [(100, 2), (90, 1), (85, 0.5)]:
            a["cash"] = cash
            self.assertEqual(leverage(a, None), expected)
        a = find(s, RULES[1])
        self.assertEqual(leverage(a, None), 1)
        self.assertEqual(leverage(a, 1.2), 0.5)
        for m in range(59, 1500, 60):
            update_price(s, "BTC", m, [100] * 5)
        self.assertEqual(leverage(a, s["vol"]["BTC"]), 2)
        update_price(s, "BTC", 1619, [100] * 5)
        self.assertIsNone(s["vol"]["BTC"])

    def test_random_restart(self):
        self.assertTrue(0 < sum(skip(i, E, 1) for i in range(100)) < 30)
        s = sample(fresh())
        other = json.loads(json.dumps(s))
        self.assertEqual(
            snapshot(sample(s, offset=1440)), snapshot(sample(other, offset=1440))
        )
        self.assertEqual(snapshot(s)["random"][0]["n"], 100)

    def test_attribution(self):
        with patch("selection_engine.rejected", return_value=True):
            s = sample(fresh())
        row = next(x for x in snapshot(s)["omitted"] if x["rule"] == AUDIT[0])
        self.assertEqual(row["net"], find(s, RULES[0])["journal"][0]["net"])
        self.assertLess(row["net"], 0)
        self.assertEqual(find(s, AUDIT[0])["count"], 0)
        self.assertGreater(find(s, AUDIT[1])["count"], 0)

    def test_strict_limit(self):
        a = fresh()["accounts"][0]
        self.assertIsNone(report(a)["pass"])
        a["series"] = [100] * 30 + [110]
        a["dd"] = 0.2
        self.assertFalse(report(a)["pass"])
        a["dd"] = 0.199
        self.assertTrue(report(a)["pass"])

    def test_forward(self):
        with tempfile.TemporaryDirectory() as tmp, connect(Path(tmp)) as db:
            verify(db)
            with patch(
                "selection.cohort", return_value={"42": ["x", 5, 6], "33": ["y", 1, 2]}
            ):
                f = lock_forward(db, FIRST + 1)
            self.assertEqual(lock_forward(db, FIRST + DAY * 3)["hash"], f["hash"])
            self.assertEqual(list(f["people"]), ["42"])
            self.assertIsNone(public_forward(f)["result"])
            self.assertFalse(advance(db, f, f["start"]))
            f["state"]["days"] = 29
            db.execute("insert into windows values (?)", [f["end"] - 900000])
            self.assertIsNone(public_forward(f)["result"])
            with (
                patch("selection.candles", return_value={}),
                patch("selection.funding", return_value={}),
            ):
                self.assertTrue(advance(db, f, f["end"] + DAY))
            self.assertEqual(public_forward(f)["result"]["accounts"], 216)
            self.assertFalse(advance(db, f, f["end"] + DAY))
