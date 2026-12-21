import json
import unittest
from collections import Counter
from .collector import setup, record
from .history import archive
from .study_wallet import DAY, WALLET, candidates, outcome, normalized, edge

T = WALLET*DAY
S = "Bybit/BTC"


class WalletTests(unittest.TestCase):
    def setUp(self):
        self.db = archive(":memory:")
        setup(self.db)
        self.addCleanup(self.db.close)

    def signal(self,name,kind,offset,lag=3):
        self.db.execute("insert into signals values(?,?,?,?,?,?,?,?,?,?)",
                        (str(offset),name,"BTC",kind,1,T+offset,T+offset+1,T+offset+lag,T+offset+2,"100"))

    def test_alignment(self):
        self.signal("a","Neu",10)
        self.signal("a","Mehr",30)
        self.signal("a","Neu",50)
        self.signal("b","Wechsel",70)
        self.signal("c","Neu",90,18000)
        stats = Counter()
        rows = list(candidates(self.db,WALLET,[(T,"a",{"BTC":[1,.1,.3]})],stats))
        self.assertEqual(len(rows),4)
        self.assertEqual(rows[-1][4],"consensus")
        self.assertEqual(rows[0][3],T+13)
        self.assertEqual(stats["delayed"],1)
        self.assertEqual(stats["weighted"],2)

    def test_correlated(self):
        for i in range(5):
            for name in ("a","b"):
                t = T-(i+1)*60000
                self.db.execute("insert into signals values(?,?,?,?,?,?,?,?,?,?)",
                    (name+str(i),name,"BTC","Neu",1,t,t,t,t,"100"))
        self.signal("a","Neu",2000)
        self.signal("b","Neu",4000)
        rows = list(candidates(self.db,WALLET,[],Counter()))
        self.assertFalse(any(x[4]=="consensus" for x in rows))

    def test_edge(self):
        self.assertEqual(normalized(None,{"BTC":(4,40)},100)["BTC"],[1,.4,None])
        self.assertEqual(normalized({},{"BTC":(4,40)},100)["BTC"],[1,.4,1])
        row = dict(n=5,net=.1,best=[.04,.03])
        data = {str(i):dict(outcomes={"Bybit/180/consensus-60":row}) for i in range(3)}
        self.assertIsNone(edge(data,"Bybit/180","consensus",60,2))
        self.assertGreater(edge(data,"Bybit/180","consensus",60,3),0)
        self.assertEqual(normalized({"BTC":(2,20)},{"BTC":(4,40)},100)["BTC"],[1,.4,.5])

    def test_latency_and_cost(self):
        self.assertIsNone(outcome(self.db,"Bybit/180","BTC",1,T,15))
        for t in (T+10,T+900020):
            record(self.db,S,t,t+1,[[["99","1"]],[["100","1"]]])
            self.db.execute("insert into rules values(?,?,?)",(S,t,json.dumps(
                dict(step=".001",size=".001",minimum="5",interval=DAY,bps=5))))
        gross,net,known,lag = outcome(self.db,"Bybit/180","BTC",1,T,15)
        self.assertEqual((gross,known,lag),(0,T+900021,11))
        self.assertLess(net,0)
