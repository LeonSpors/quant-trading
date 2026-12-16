import json
import unittest

from risklab_engine import allocation, exposure, new, run, stop
from risklab_report import bootstrap, metrics, report, walk


def simulate(b=None, day=0, prices=None, signal=0, side=1, final=True):
    s = b or new()
    bars = {"BTC": {m: [100, 100, 100, 100, 100000] for m in range(day, day + 1440)}}
    bars["BTC"].update(prices or {})
    signals = (
        {day + signal: [["42", "BTC", 0, side, 100, 0, 10, 5, True]]}
        if signal is not None
        else {}
    )
    run(
        s,
        day,
        signals,
        {"42"},
        bars,
        {"BTC": dict.fromkeys(range(day, day + 1440, 60), 0.0001)},
        final,
    )
    return s


class Lab(unittest.TestCase):
    def test_fill_and_costs(self):
        b = simulate(
            prices={0: [200, 200, 200, 200, 99999], 1439: [100, 110, 100, 110, 10000]}
        )
        a = b["accounts"][0]
        p = a["journal"][0]
        self.assertEqual(p["start"], 1)
        self.assertAlmostEqual(p["gross"], 15)
        self.assertAlmostEqual(p["fees"], 315 * 0.00045)
        self.assertAlmostEqual(p["funding"], 23 * 0.0001 * 150)
        self.assertAlmostEqual(a["cash"], 100 + p["net"] - a["ops"])
        json.dumps(report(b), allow_nan=False)

    def test_trailing_no_future(self):
        p = {"side": 1, "limit": 95}
        self.assertIsNone(stop(p, "Trailing", [100, 120, 99, 110, 100]))
        self.assertEqual(stop(p, "Trailing", [105, 110, 95, 100, 100]), 105)
        self.assertEqual(
            stop({"side": -1, "limit": 105}, "Fest", [108, 110, 90, 100, 10]), 108
        )

    def test_resume(self):
        s = simulate(signal=1439, final=False)
        b = simulate(json.loads(json.dumps(s)), day=1440, signal=None)
        self.assertEqual(b["accounts"][0]["journal"][0]["start"], 1440)

    def test_circuit(self):
        s = new()
        s["accounts"][0]["series"] = [100, 70]
        a = next(x for x in simulate(s)["accounts"] if x["mode"] == "Adaptiv")
        self.assertFalse(a["journal"])
        self.assertEqual(exposure([100, 75, 99]), 1 / 3)
        self.assertEqual(exposure([100] * 22), 1)

    def test_limits_and_stress(self):
        a = {x["mode"]: x for x in simulate()["accounts"]}
        self.assertEqual(len(a["Adaptiv"]["journal"]), 1)
        self.assertEqual(a["Verzug 5 min"]["journal"][0]["start"], 6)
        self.assertFalse(a["Short"]["journal"])
        self.assertLess(a["Kosten ×2"]["cash"], a["Referenz"]["cash"])

    def test_stops(self):
        a = {
            x["mode"]: x
            for x in simulate(prices={2: [100, 101, 93, 96, 10000]})["accounts"]
        }
        self.assertEqual(a["Fest"]["journal"][0]["exit"], 95)
        self.assertEqual(a["Referenz"]["journal"][0]["mae"], -10.5)

    def test_statistics(self):
        self.assertAlmostEqual(sum(allocation([[100] * 40] * 3)), 1)
        self.assertEqual(bootstrap([100] * 365)["loss"], 0)
        self.assertIsNone(bootstrap([100] * 4))
        self.assertAlmostEqual(metrics([100, 150, 75])["dd"], 0.5)
        rows = [
            {"mode": "a", "series": [100] * 90 + [110, 80]},
            {"mode": "b", "series": [100] * 91 + [200]},
        ]
        self.assertEqual(walk(rows)[0]["name"], "a")
