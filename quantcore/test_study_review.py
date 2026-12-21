import json
import unittest
from .study_review import (PRIMARY, FORWARD, assess, initialize, markets, step, enroll, DAY, VARIANTS)
from .study_observed import consume, release, settled
from .study_execution import historical_book
from .test_handoff import fixture

ACCOUNT = "Bybit/180"
S = "Bybit/BTC"
T = 21000


def prepared():
    return {s:({d:[0,0,0,100+(d-T)*.1,1] for d in range(T-185,T)},
               {d:[.0001]*3 for d in range(T-10,T)}) for s in (S,"Bybit/ETH")}


def quotes(offset):
    t = T*DAY+offset
    return [(t,2,s,historical_book(s,t,[[["99.99","10"]],[["100","10"]]])) for s in prepared()]


class IndependentTests(unittest.TestCase):
    def test_timing(self):
        ticks = quotes(1000)+quotes(11000)
        result = consume(ACCOUNT,"A",T,prepared(),ticks,{}, {})
        partial = consume(ACCOUNT,"A",T,prepared(),ticks[:2],{}, {})
        split = consume(ACCOUNT,"A",T,prepared(),ticks[2:],json.loads(json.dumps(partial["states"])),{})
        self.assertEqual(result,split)
        self.assertEqual(split["results"]["vote"]["fills"],2)
        states = result["states"]
        due = T*DAY+12000
        before = states["vote"]["ledger"]["cash"]
        settled(states,"A",S,due,None)
        self.assertEqual(states["vote"]["ledger"]["cash"],before)
        release(ACCOUNT,"A",states,S,due,due+5000,.001)
        self.assertLess(float(states["vote"]["ledger"]["cash"]),float(before))

    def test_historical_only(self):
        x = consume(ACCOUNT,"A",T,prepared(),quotes(1000)+quotes(11000),{}, {})
        sample = dict(day=T,coverage=1,parent=None,id="a",verified=True,results=x["results"])
        reports = assess({(ACCOUNT,"A"):[sample]}, {})
        self.assertEqual(len(reports),12)
        self.assertEqual(reports[ACCOUNT+"/A"]["development"],0)
        self.assertFalse(any(r["granted"] for r in reports.values()))
        self.assertEqual(FORWARD,90)

    def test_grants(self):
        state = initialize(T*DAY)
        k = ACCOUNT+"/A"
        grant = dict(fixture("A"),primary=PRIMARY["A"],granted=True,prospective=1095,
                     validation=dict(net=.02,trades=8))
        enroll(state,{k:dict(grant,primary="flat")},T)
        self.assertFalse(state["paper"])
        enroll(state,{k:dict(grant,development=767,prospective=328)},T)
        self.assertFalse(state["paper"])
        enroll(state,{k:grant},T)
        self.assertEqual(state["paper"][k]["days"],[])
        self.assertEqual(len(state["paper"]),1)
        enroll(state,{},T+1)
        self.assertFalse(state["paper"][k]["enabled"])

    def test_unavailable_day(self):
        state = initialize(T*DAY)
        data = markets(state,dict(stamp=0,rates={}),T)
        step(state,T,(T+1)*DAY,[],{},data)
        self.assertEqual(len(state["days"]),12)
        for days in state["days"].values():
            self.assertFalse(days[0]["verified"])
        self.assertFalse(state["paper"])

    def test_consensus_cost(self):
        key = ACCOUNT+"/consensus-60"
        rows = {str(d):dict(outcomes={key:dict(n=5,net=.10,best=[.02,.02])}) for d in range(T-3,T)}
        ticks = quotes(1)+[(T*DAY+100,3,S,("x",1,"consensus",200))]+quotes(10500)
        for data,expected in [({},0),(rows,1)]:
            out = consume(ACCOUNT,"B",T,{},ticks,{},data)
            self.assertEqual(out["results"]["consensus-60"]["fills"],expected)
        self.assertEqual(sum(map(len,VARIANTS.values()))*4,116)
