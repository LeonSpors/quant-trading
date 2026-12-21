import json
import unittest
from .study_trend import target, size, replay, resume, Engine, DAY, D

S = "Bybit/BTC"
T = 20000


class TrendTests(unittest.TestCase):
    def setUp(self):
        self.bars = {d:(1,1,1,300+d-T,1) for d in range(T-200,T)}

    def test_vote(self):
        w = target(self.bars,T,"vote")
        self.assertTrue(0<w<=.2)
        self.bars[T] = (1,1,1,1,1)
        self.assertEqual(w,target(self.bars,T,"vote"))
        bars = {d:(1,1,1,300+T-d,1) for d in self.bars}
        self.assertLess(target(bars,T,"vote"),0)
        self.assertEqual(target(bars,T,"flat"),0)
        del bars[T-20]
        self.assertIsNone(target(bars,T,"vote"))

    def test_limits(self):
        e = Engine("Bybit/180","A")
        self.assertIsNone(size(e,S,D(100000),.2,D(".001"),D(5),D(0)))
        e.s.update(halted=True,day=T,week=(T+3)//7)
        resume(e,T)
        self.assertTrue(e.s["halted"])
        resume(e,T+1)
        self.assertFalse(e.s["halted"])
        e.s["halted"] = e.data["hard"] = True
        resume(e,T+8)
        self.assertTrue(e.s["halted"])

    def test_replay(self):
        markets = {s:(self.bars,{}) for s in (S,"Bybit/ETH")}
        depth = [[["299","10"]],[["300","10"]]]
        ticks = [(T*DAY+i,2,s,depth) for i in [1,10001] for s in markets]
        part = replay("Bybit/180",T,markets,ticks,{})
        self.assertEqual(part["results"]["vote"]["fills"],2)
        state = json.loads(json.dumps(part["states"]))
        self.assertEqual(replay("Bybit/180",T+1,markets,[],state)["states"]["vote"]["ledger"],
                         part["states"]["vote"]["ledger"])
