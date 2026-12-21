import json
import unittest

from .intraday import CRASH, books, extrema
from .study_execution import Engine, historical_book, DAY

S = "Bybit/BTC"
T = CRASH*DAY


def book(offset, bid="100", ask="101", qty="5"):
    return historical_book(S,T+offset,[[[bid,qty]],[[ask,qty]]])


class TapeTests(unittest.TestCase):
    def test_book_rebuild(self):
        def row(i,t,bids):
            return json.dumps(dict(type="snapshot" if i==1 else "delta", ts=T+t,
                data=dict(u=i,s="BTCPERP",b=bids,a=[["101","1"]])))
        first = row(1,1,[["100","1"]])
        rows = [first,row(2,2,[["100","0"],["99","1"]]),row(3,10001,[])]
        data = list(books(rows,"BTCPERP",CRASH))
        self.assertEqual(len(data),2)
        self.assertEqual(data[1][1][0][0][0],"99")
        with self.assertRaises(ValueError):
            list(books([first,rows[2]],"BTCPERP",CRASH))

    def test_trade_trigger(self):
        rows = ["timestamp,symbol,price"]+[f"{T//1000+i},BTCPERP,{p}" for i,p in enumerate([99,98,102])]
        self.assertEqual(extrema(rows,"BTCPERP",CRASH),[(T+1000,98),(T+2000,102)])

    def test_protection_and_recovery(self):
        a = Engine("Bybit/180","A")
        a.request(S,T+1,.3)
        a.book(book(1))
        self.assertFalse(a.positions)
        a.book(book(2))
        a.mark(S,T+3,90)
        self.assertTrue(a.positions)
        b = Engine(a.account,a.rule,json.loads(json.dumps(a.data)))
        for engine in (a,b):
            engine.book(book(3,"91","92"))
            engine.book(book(4,"91","92","0.01"))
            self.assertTrue(engine.positions)
            engine.book(book(5,"91","92"))
            engine.book(book(5,"91","92"))
            self.assertEqual(engine.status()["fills"],2)
            self.assertAlmostEqual(engine.status()["equity"],180-3-.3*192*.002)
        self.assertEqual(a.data,b.data)

    def test_gap(self):
        engine = Engine("Bybit/180","A")
        engine.request(S,T,.1)
        engine.book(book(16000))
        self.assertEqual(engine.status()["gaps"],1)
        self.assertFalse(engine.positions)
        with self.assertRaises(ValueError):
            engine.book(book(1))
