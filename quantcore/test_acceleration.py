import unittest
from .test_study_review import ACCOUNT, T, prepared, quotes, consume
from .study_review import assess, CRASH


def sample(d, parent=None, ok=True):
    results = consume(ACCOUNT,"A",T,prepared(),quotes(1000),{}, {})["results"]
    for row in results.values():
        row.update(flat=True, ready=True)
    return dict(day=d, parent=parent, id=d, verified=ok, results=results)


class Clock(unittest.TestCase):
    def test_limit(self):
        from .study_review import CAP, INDEPENDENT, schedule, utc
        self.assertEqual((CAP,INDEPENDENT),(766,329))
        x = sample(T)
        rows = [dict(x,id=i,day=T+i,parent=i-1 if i else None) for i in range(770)]
        rows[765] = sample(T+765,764)
        rows[765]["results"]["late"]["flat"] = False
        report = assess({(ACCOUNT,"A"):rows},{})[ACCOUNT+"/A"]
        self.assertEqual(report["development"],765)
        self.assertEqual(report["exclusions"]["surplus"],4)
        plan = schedule(report,T,T+1)
        self.assertEqual(plan["earliest"],utc(T+331))
        self.assertIsNone(schedule(report,T,None)["earliest"])

    def test_gap(self):
        from .study_review import schedule
        report = assess({}, {(ACCOUNT,"A"):[sample(T),sample(T+2)]})[ACCOUNT+"/A"]
        self.assertFalse(report["granted"])
        self.assertTrue(schedule(report,T,T+1)["blocked"])


class Storage(unittest.TestCase):
    def test_repair(self):
        import json, tempfile
        from pathlib import Path
        from .study_storage import validate,checksum
        with tempfile.TemporaryDirectory() as d:
            meta = Path(d)/"day.json"
            raw = meta.with_suffix(".gz")
            raw.write_bytes(b"checked")
            meta.write_text(json.dumps(dict(sha=checksum(raw))))
            self.assertTrue(validate(meta))
            raw.write_bytes(b"bad")
            self.assertFalse(validate(meta))
            self.assertFalse(meta.exists())
            self.assertTrue(raw.exists())

    def test_export(self):
        import tempfile, sqlite3, gzip
        from unittest.mock import patch
        from pathlib import Path
        from .study_storage import export, WALLET, DAY, checksum
        from .collector import setup, record
        with tempfile.TemporaryDirectory() as d:
            src = Path(d)/"fixture.db"
            db = sqlite3.connect(src)
            setup(db)
            t = WALLET*DAY
            record(db,"Bybit/BTC",t,t+1,[[["99","1"]],[["100","1"]]])
            db.commit()
            db.close()
            path = Path(d)/"hour.gz"
            with patch("time.time_ns",return_value=(t+DAY)*1000000):
                result = export(path,WALLET*24,[src])
            self.assertFalse(result["complete"])
            self.assertEqual(result["sha"],checksum(path))
            with gzip.open(path) as f:
                self.assertEqual(len(f.readlines()),1)

    def test_seal(self):
        from .study_storage import export, WALLET
        with self.assertRaises(ValueError):
            export(None,WALLET*24-1,[])


class Feasibility(unittest.TestCase):
    def test_partial(self):
        from .study_wallet import reconstruct
        row = dict(coin="BTC",tid=1,startPosition="3",sz="2",side="A",time=10)
        out = reconstruct([row,row,dict(row,tid=2,sz="4"),dict(row,time=20)],0,20)
        self.assertEqual(out,dict(duplicate=1,reduce=1,flip=1,capped=0))

    def test_sized(self):
        from .study_review import DAY
        key = ACCOUNT+"/sized-60"
        rows = {str(d):dict(outcomes={key:dict(n=5,net=.10,best=[.02,.02])}) for d in range(T-3,T)}
        ticks = quotes(1)+[(T*DAY+100,3,"Bybit/BTC",("x",1,"consensus",200))]+quotes(10500)
        data = consume(ACCOUNT,"B",T,{},ticks,{},rows)["results"]
        self.assertEqual(data["sized-60"]["fills"],1)
        self.assertEqual(data["consensus-60"]["fills"],0)


class Warmup(unittest.TestCase):
    def test_seed(self):
        from .study_review import seed, markets, initialize, DAY
        from .backfill import WALLET
        d = WALLET+2
        s = "Bybit/BTC"
        state = initialize(d*DAY+5)
        packet = dict(stamp=d*DAY+2,bars={s:{str(d-1):100,str(d):101,str(WALLET-1):102}})
        funding = dict(stamp=d*DAY+2,rates={s:[[(d-1)*DAY+i*DAY//3,.01] for i in range(3)]})
        seed(state,packet,funding)
        empty = dict(stamp=0,rates={})
        self.assertEqual(markets(state,empty,d)[s],({},{}))
        bars,rates = markets(state,empty,d+1)[s]
        self.assertEqual(list(bars),[d-1])
        self.assertEqual(list(rates),[d-1])
        self.assertEqual(state["days"],{})


class Lanes(unittest.TestCase):
    def test_limit_and_retry(self):
        from unittest.mock import Mock
        from .study_lab import schedule
        pool = Mock()
        active, retry = {}, {}
        queue = [("trend",("a",)),("trend",("b",)),("paired",("c",))]
        schedule(pool,active,retry,queue,1,1)
        self.assertFalse(active)
        schedule(pool,active,retry,queue,1,20*1024**3)
        self.assertEqual(len(active),2)
        pool.submit.return_value.done.return_value = True
        pool.submit.return_value.exception.return_value = ValueError()
        schedule(pool,active,retry,queue,2,20*1024**3)
        self.assertEqual(active["trend"][0],("b",))
        self.assertEqual(len(retry),2)


class Credit(unittest.TestCase):
    def report(self, *rows):
        return assess({(ACCOUNT,"A"):list(rows)}, {})[ACCOUNT+"/A"]

    def test_start(self):
        bad = sample(T,ok=False)
        self.assertEqual(self.report(bad,sample(T+1,T))["development"],0)
        self.assertEqual(self.report(bad,sample(T+1))["development"],1)
        self.assertEqual(self.report(sample(CRASH),sample(T),sample(T+1,T))["development"],2)
        self.assertEqual(self.report(sample(T),sample(T+2))["development"],1)
        self.assertEqual(self.report(sample(T),sample(T+1,T,False),sample(T+2))["development"],1)
