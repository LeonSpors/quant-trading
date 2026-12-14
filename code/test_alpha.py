import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from alpha import EMBARGO, Research, fit
from alpha_feeds import Tape, agreement, parse
from alpha_observer import after_exit, blank, monthly, observe_fill, update
from alpha_study import (
    HORIZONS,
    LOCK,
    NAMES,
    TRAIN,
    VERSION,
    advance,
    create,
    daily_uncertainty,
    empty,
    phase,
    signals,
    summarize,
)
from lab_signals import DAY

T = 20000 * DAY


def quote(t, px=100):
    return {
        "mid": px,
        "ask": px + 0.01,
        "bid": px - 0.01,
        "depth": 2000,
        "fund": T + DAY,
        "turnover": 3500,
        "liq": 2000,
        "oi": 500,
        "rate": 0.0001,
        "book": 0.6,
        "flow": -0.6,
        "stamp": t,
    }


def probe():
    return create(T, "ETHUSDT", NAMES[0], 1, [0] * 26, [], [0.56, 0.54, 0.8])


class AlphaTests(unittest.TestCase):
    def research(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        study = Research(Path(temp.name) / "test.db", T)
        self.addCleanup(study.pool.shutdown)
        self.addCleanup(study.db.close)
        return study

    def test_external_confirmation_and_expiry(self):
        tape = Tape()
        for name in ("Binance", "OKX"):
            tape.external_tick(name, T, 100, T)
        tape.snapshot(T)
        tape.external_tick("Binance", T + 10000, 101, T + 10000)
        self.assertEqual(agreement(tape.snapshot(T + 10000)), 0)
        tape.external_tick("OKX", T + 10000, 101, T + 10000)
        self.assertAlmostEqual(agreement(tape.snapshot(T + 10000)), 0.01)
        self.assertEqual(agreement(tape.snapshot(T + 14000)), 0)
        self.assertEqual(
            parse("OKX", {"data": [{"ts": "123", "last": "10"}]}), (123, 10)
        )
        self.assertIsNone(parse("Kraken", {"channel": "heartbeat"}))

    def test_signals_and_time_order(self):
        path = [(T + i * 1000, 100, 500) for i in range(-60, 1)]
        result = signals(
            T,
            "ETHUSDT",
            quote(T),
            path,
            path,
            0.001,
            [{"symbol": "ETHUSDT", "side": -1}],
        )
        self.assertEqual(len(result), 4)
        self.assertTrue(all(len(x[2]) == 26 for x in result))
        e = probe()
        self.assertEqual(e["random"], probe()["random"])
        self.assertGreater(e["random"]["due"], e["signal"]["due"])
        advance(e["signal"], T, quote(T), 1)
        self.assertNotIn("entry", e["signal"])

    def test_fees_horizons_stress_and_shadow_cash(self):
        e = probe()
        for key in ("signal", "random"):
            p = e[key]
            for i in range(901):
                t = p["due"] + i * 1000
                advance(p, t, quote(t), 1)
            self.assertEqual(sorted(map(int, p["labels"])), list(HORIZONS))
            label = p["labels"]["300"]
            self.assertEqual(label["gross"], 0)
            self.assertLess(label["stress"], label["net"])
            self.assertLess(label["net"], -0.0015)
        summary = empty()
        summarize(summary, e)
        self.assertEqual(summary["models"]["Random Forest"]["net"], 0)
        self.assertEqual(summary["models"]["Logit"]["accepted"], 1)
        self.assertEqual(summary["signals"][NAMES[0] + "|300"]["pairs"], 1)

    def test_data_gap_and_funding_are_not_returns(self):
        for delay in (1, 5):
            p = probe()["signal"]
            q = quote(p["due"])
            q["fund"] = p["due"] + 500
            advance(p, p["due"], q, 1)
            advance(p, p["due"] + delay * 1000, q, 1)
            self.assertTrue(p["missing"])
            self.assertFalse(p["labels"])

    def test_holdout_and_restart(self):
        r = self.research()
        self.assertEqual(phase(T + TRAIN, T), "blind")
        e = probe()
        e["t"] += TRAIN
        r.resolve(e)
        r.state["summaries"]["blind"]["secret"] = 42
        r.save(T + LOCK, {}, {})
        self.assertNotIn("blind", json.loads(r.view)["results"])
        again = Research(r.path, T + LOCK + EMBARGO)
        self.addCleanup(again.db.close)
        self.addCleanup(again.pool.shutdown)
        again.save(T + LOCK + EMBARGO, {}, {})
        self.assertEqual(json.loads(again.view)["results"]["blind"]["secret"], 42)
        self.assertEqual(
            again.db.execute("SELECT COUNT(*) FROM observations").fetchone()[0], 1
        )
        self.assertIsNone(daily_uncertainty([0.01] * 19))
        self.assertEqual(daily_uncertainty([0.01] * 20), 0)

    @patch("alpha.train")
    def test_fit_never_sees_embargo_or_holdout(self, train):
        r = self.research()
        with r.db:
            r.db.executemany(
                "INSERT INTO observations VALUES(?,?,?,?,?,?,?)",
                [(VERSION, T + i, "x", "s", "[1]", i % 2, "{}") for i in range(310)]
                + [
                    (VERSION, T + TRAIN - EMBARGO, "x", "s", "[9]", 1, "{}"),
                    (VERSION, T + TRAIN, "x", "s", "[9]", 1, "{}"),
                ],
            )
        _, n = fit(r.path, T + TRAIN)
        self.assertEqual(n, 310)
        self.assertTrue(all(x == [1] for x, _ in train.call_args.args[0]))

    def test_position_extremes_and_after(self):
        obs = blank()
        prices = {"S": [(T + 1000, 104, 0), (T + 2000, 99, 0), (T + 3000, 102, 0)]}
        for t, q, px in [(T, 1, 100), (T + 3000, -1, 102)]:
            observe_fill(
                obs, "6/1M", {"t": t, "symbol": "S", "qty": q, "price": px}, prices
            )
        after_exit(obs, T + 303000, {"S": [(T + 303000, 103, 0)]})
        leg = obs["closed"][0]
        self.assertAlmostEqual(leg["mfe"], 0.04)
        self.assertAlmostEqual(leg["mae"], -0.01)
        self.assertEqual(leg["peak"], 1)
        self.assertAlmostEqual(leg["after"], 103 / 102 - 1)

    def test_account_observation_and_monthly_gate(self):
        r = self.research()
        obs = blank()
        a = {"id": "1M", "net": 100, "qty": 0}
        s = {"accounts": [a], "events": [], "updated": T}
        update(obs, "lab", s, {})
        self.assertIsNone(monthly(r.db, obs, T)[0]["return"])
        a["net"] = 106.18
        s["updated"] = T + LOCK
        update(obs, "lab", s, {})
        self.assertAlmostEqual(monthly(r.db, obs, T + LOCK)[0]["return"], 0.0618)
