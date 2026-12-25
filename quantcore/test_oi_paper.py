import json
import unittest
from urllib.parse import parse_qs

from . import oi_paper as oi
from .paper_trials import HALF, half_prices, initialize
from .test_paper_trials import D, T, quote


class ConditionTests(unittest.TestCase):
    def setUp(self):
        self.packet = dict(
            day=D,
            known=T + 100,
            strong=True,
            broad=True,
            quiet=True,
            legs={s: dict(up=True, hot=False) for s in oi.STREAMS},
        )
        self.state = initialize(T - 1)
        self.state["halves"] = {
            s: {str(j): 100 + (j - 2 * D) * 0.1 for j in range(2 * D - 181, 2 * D + 1)}
            for s in oi.STREAMS
        }
        self.prices = half_prices(self.state, T)

    def test_closed_calendar(self):
        for name in ("M1W", "M3M", "M7W", "R3"):
            before = oi.weights(name, self.prices, D, self.packet, False)
            self.assertTrue(all(v > 0 for v in before.values()))
            # A midday crash can change the trend, but cannot change a prior close.
            noon = half_prices(self.state, T + HALF)
            noon["Bybit/BTC"][0][D - 1][3] = 1
            self.assertGreater(
                oi.weights(name, noon, D, self.packet, True)["Bybit/ETH"], 0
            )

    def test_timing_restart_and_stop(self):
        s = "Bybit/BTC"

        def replay(ticks, states, packet):
            return oi.replay(
                "Bybit/500", "M1O", D, self.prices, ticks, states, packet, False
            )["states"]

        state = replay([quote(50, s)], {}, self.packet)
        self.assertFalse(state["M1O"]["pending"])
        state = replay([quote(101, s)], state, self.packet)
        self.assertTrue(state["M1O"]["pending"])
        self.assertEqual(state["M1O"]["fills"], 0)
        state = replay([quote(10001, s)], json.loads(json.dumps(state)), self.packet)
        data = state["M1O"]
        self.assertEqual(data["fills"], 1)
        data["ledger"]["positions"]["A/" + s]["stop"] = T + 10002
        replay([quote(20001, s)], state, None)
        self.assertFalse(data["ledger"]["positions"])

    def test_direction(self):
        for leg in self.packet["legs"].values():
            leg.update(hot=True)
        for tag in ("M1H", "M3D", "M7H"):
            self.assertFalse(
                any(oi.weights(tag, self.prices, D, self.packet, False).values())
            )
        self.assertEqual(oi.weights("M1O", self.prices, D + 1, self.packet, False), {})

    def test_inputs(self):
        def fake(url):
            route, query = url.split("?")
            symbol = parse_qs(query)["symbol"][0]
            if route == "kline":
                rows = [[d * oi.DAY, 0, 110, 80, 100] for d in range(D - 60, D)]
            elif route == "open-interest":
                rows = [
                    dict(timestamp=d * oi.DAY, openInterest=d)
                    for d in range(D - 9, D - 1)
                ]
            else:
                rows = [
                    dict(symbol=symbol, fundingRateTimestamp=t, fundingRate=0.001)
                    for t in range(T - oi.DAY, T, oi.DAY // 3)
                ]
            return dict(symbol=symbol, list=rows)

        a = oi.collect(D, fake)
        self.assertTrue(a["legs"]["Bybit/ETH"]["hot"])
        with self.assertRaises(ValueError):
            oi.collect(oi.WALLET, fake)

        def missing(url):
            result = fake(url)
            if url.startswith("open-interest"):
                result["list"].pop()
            return result

        with self.assertRaises(ValueError):
            oi.collect(D, missing)

    def test_matched_accounts(self):
        from .paper_trials import advance
        from .oi_paper import CANDIDATES

        for leg in self.packet["legs"].values():
            leg["up"] = False
        self.state["conditions"] = self.packet
        ticks = [quote(t, s) for t in (50, 200, 10000) for s in oi.STREAMS]
        advance(self.state, T + 11000, ticks, {})
        for tag in CANDIDATES:
            acc = self.state["accounts"]["Bybit/500/" + tag + "-12h"]
            self.assertEqual(
                acc["current"]["fills"], 2 if (tag.endswith("C") or tag == "R3") else 0
            )
            self.assertTrue(acc["current"]["ready"])
        restored = json.loads(json.dumps(self.state))
        advance(restored, T + 12000, [], None)
        for tag in CANDIDATES:
            key = "Bybit/500/" + tag + "-12h"
            self.assertEqual(restored["accounts"][key], self.state["accounts"][key])
