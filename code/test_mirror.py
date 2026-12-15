import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from history_wallet import connect
from mirror import baseline, fresh, load, snapshot, store
from mirror_data import collect_live, events, schema
from mirror_engine import RULES, VENUES, initial, run_day, settings


def event(before=0, after=1, uid="1", pnl=0, reset=False):
    return [uid, "BTC", before, after, 1000, pnl, 300, 6, reset or not before]


def one(rule=0, hold=0, lev=1, hl=False):
    b = initial()
    b["accounts"] = [
        a
        for a in b["accounts"]
        if a["rule"] == RULES[rule]
        and a["hold"] == hold
        and a["lev"] == lev
        and a["venue"] == VENUES[hl]
    ]
    return b, b["accounts"][0]


def simulate(b, signals, day=0, prices=None, rate=0, final=False):
    bars = {m: [100, 100, 100, 100, 10000] for m in range(day, day + 1440)}
    for m, px in (prices or {}).items():
        bars[m] = [px, px, px, px, 10000 if px else 0]
    run_day(
        b,
        day,
        signals,
        {"1", "2", "3"},
        {v: {"BTC": bars} for v in VENUES},
        {"BTC": {m: rate for m in range(day, day + 1440, 60)}},
        settings(),
        final,
    )


class Mirror(unittest.TestCase):
    def test_next_minute_and_costs(self):
        b, a = one()
        simulate(
            b, {0: [event()], 4: [event(1, 0)]}, prices={0: 20, 1: 100, 4: 90, 5: 110}
        )
        self.assertAlmostEqual(a["gross"], 5)
        self.assertAlmostEqual(a["fees"], 105 * 0.0025)
        self.assertAlmostEqual(a["balance"], 105 - 105 * 0.0029 - 12 / 365)
        self.assertEqual(a["duration"], 4)

    def test_carry_and_flip(self):
        b, a = one()
        simulate(b, {1439: [event()]})
        self.assertIsNone(a["position"])
        b = json.loads(json.dumps(b))
        simulate(b, {1443: [event(1, -1)]}, 1440, prices={1444: 0, 1445: 110})
        self.assertEqual(b["accounts"][0]["duration"], 5)

    def test_fixed(self):
        b, a = one(hold=4320)
        simulate(b, {0: [event()], 1: [event(1, 0)]})
        for i in range(1, 4):
            simulate(b, {}, 1440 * i)
        self.assertEqual(a["duration"], 4320)

    def test_profitable_partial(self):
        b, a = one(4)
        simulate(
            b, {0: [event()], 1: [event(1, 0.8, pnl=-1)], 2: [event(0.8, 0.5, pnl=3)]}
        )
        self.assertEqual(a["duration"], 2)

    def test_scaling(self):
        b, a = one(1)
        simulate(
            b,
            {0: [event()], 5: [event(1, 0.25)], 10: [event(0.25, 0)]},
            prices={11: 120},
        )
        self.assertEqual(a["resizes"], 1)
        self.assertAlmostEqual(a["gross"], 2.5)

    def test_consensus(self):
        b, a = one(5)
        simulate(b, {0: [event()], 2: [event(uid="2")], 7: [event(uid="3")]})
        self.assertEqual(a["position"]["start"], 8)

    def test_short_funding(self):
        b, a = one(hl=True, lev=3)
        signals = {0: [event(after=-1)], 60: [event(-1, 0)]}
        simulate(b, signals, prices={61: 90}, rate=0.001)
        self.assertAlmostEqual(a["gross"], 15)
        self.assertAlmostEqual(a["funding"], -0.15)
        self.assertAlmostEqual(a["fees"], 285 * 0.00045)
        b, a = one()
        simulate(b, signals)
        self.assertEqual(a["entries"], 0)

    def test_stop(self):
        b, a = one(hl=True, lev=3)
        simulate(b, {0: [event()]}, prices={2: 20})
        self.assertEqual(a["forced"], 1)
        self.assertEqual(a["balance"], 0)

    def test_free_and_costly(self):
        state = fresh()
        b, a = one()
        state["free"], free = one()
        state["book"] = b
        signals = {0: [event()], 4: [event(1, 0)]}
        simulate(b, signals)
        markets = {
            v: {"BTC": {m: [100, 100, 100, 100, 10000] for m in range(1440)}}
            for v in VENUES
        }
        with patch("mirror.events", return_value=signals):
            baseline(None, state, 0, {"1"}, markets, True)
        self.assertEqual(free["balance"], 100)
        self.assertEqual(free["closed"], 1)
        self.assertLess(a["balance"], 100)

    def test_no_future_entry(self):
        b, a = one()
        signals = {0: [event()], 1: [event(1, 0)]}
        simulate(b, signals, prices={1: 0})
        self.assertEqual(a["entries"], 0)
        self.assertEqual(a["miss"], 1)

    def test_historical_holdout_sealed(self):
        state = fresh()
        state["holdout"] = initial()
        state["days"] = 364
        self.assertNotIn("holdout", snapshot(state)["rows"][0])
        state["days"] = 365
        self.assertIn("holdout", snapshot(state)["rows"][0])

    def test_restart(self):
        with tempfile.TemporaryDirectory() as tmp, connect(Path(tmp)) as db:
            schema(db)
            state = fresh()
            store(db, "history", state)
            self.assertEqual(len(snapshot(load(db, "history"))["rows"]), 144)
            with patch(
                "mirror_data.live_rows",
                return_value=[[1, "BTC", 0, True, 1, 100, 0, 1]],
            ):
                people = {"1": ["wallet", 100, 5]}
                collect_live(db, 0, people)
                db.execute("create temp view fills as select * from live")
                self.assertEqual(
                    events(db, state["book"], people)[0][0][:4], ["1", "BTC", 0, 1]
                )
