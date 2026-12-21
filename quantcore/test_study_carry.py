import json
import unittest
from .study_carry import Pair, forecast, paired_plan, DAY, D, historical_book

S = "Bybit/BTC"
T = 19586*DAY


def pair(t,price=100):
    return [historical_book(s,t,[[[str(price),"10"]],[[str(price+.01),"10"]]]) for s in (S+"/spot",S)]


class CarryTests(unittest.TestCase):
    def test_forecast(self):
        data = {i:[.001]*3 for i in range(7)}
        self.assertAlmostEqual(forecast(data,7,"week"),.003)
        data[7] = [-.1]
        self.assertAlmostEqual(forecast(data,7,"week"),.003)
        self.assertIsNone(forecast(data,7,"late"))
        data[4] = [-.1]
        self.assertLessEqual(forecast(data,7,"month"),0)

    def test_cost_and_sync(self):
        a,b = pair(T)
        with self.assertRaisesRegex(ValueError,"cost"):
            paired_plan(a,b,D(180),.0001)
        b["time"] += 5000
        with self.assertRaisesRegex(ValueError,"synchronization"):
            paired_plan(a,b,D(180),.1)

    def test_pair_recovery(self):
        e = Pair("Bybit/180","C")
        e.data["pending"][S] = [T,.04]
        e.tick("dynamic",*pair(T),.01,{})
        self.assertFalse(e.positions)
        e.tick("dynamic",*pair(T+1),.01,{})
        self.assertTrue(e.positions)
        e.tick("dynamic",*pair(T+1000,120),.01,{})
        self.assertNotIn("stop",e.positions[e.key(S)])
        e.settle(S,T+2000,.001)
        self.assertGreater(float(e.s["funding"]),0)
        e = Pair(e.account,e.rule,json.loads(json.dumps(e.data)))
        e.tick("dynamic",*pair(T+DAY+2),-.001,{})
        self.assertTrue(e.positions)
        e.tick("dynamic",*pair(T+DAY+1000),-.001,{})
        self.assertFalse(e.positions)
        self.assertEqual(e.status()["fills"],4)
        self.assertAlmostEqual(e.status()["equity"]-180,e.data["closed"][0][1])
