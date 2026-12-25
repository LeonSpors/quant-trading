import json
import unittest
from .paper_trials import DAY, PLAN, advance, initialize, manifest

D = 21000
T = D * DAY
S = "Hyperliquid/BTC"


def quote(offset, stream=S, depth="10", age=0):
    t = T + offset
    return (t, 2, stream, dict(stream=stream, received=t, time=t-age,
            levels=[[["99.99", depth]], [["100", depth]]],
            rules=dict(step=".001", size=".001", minimum="10", bps=5)))


def signal(offset):
    return (T+offset, 3, S, ("event", 1, "consensus", 100))


def sample():
    return {str(d): dict(outcomes={a+"/"+v: dict(n=5, net=.1, best=[.03, .02])
            for a, r, v in PLAN if r == "B"}) for d in range(D-3, D+1)}


class PaperTrials(unittest.TestCase):
    def setUp(self):
        self.state = initialize(T-123)
        self.state["closes"] = {s: {str(d): 100+(d-D)*.1 for d in range(D-185, D)}
                                for s in ("Bybit/BTC", "Bybit/ETH")}

    def test_isolation(self):
        self.assertEqual(self.state["cursor"], T)
        self.assertEqual(len(self.state["accounts"]), len(PLAN))
        spec = manifest("1"*40, "python@sha256:"+"a"*64)["spec"]["template"]["spec"]
        mounts = spec["containers"][0]["volumeMounts"]
        self.assertEqual([x["name"] for x in mounts if not x.get("readOnly")], ["state","temp"])
        self.assertEqual(next(x for x in spec["volumes"] if x["name"]=="state")["hostPath"]["path"],
                         "/srv/quant/live/paper-trials")
        with self.assertRaises(ValueError):
            advance(self.state,T+100,[quote(-1)],{})

    def test_restart(self):
        ticks = [quote(i,s) for i in (100,10100) for s in self.state["closes"]]
        full = json.loads(json.dumps(self.state))
        advance(full,T+11000,ticks,sample())
        advance(self.state,T+200,ticks[:2],sample())
        restored = json.loads(json.dumps(self.state))
        advance(restored,T+11000,ticks[2:],None)
        self.assertEqual(full,restored)
        self.assertNotIn(str(D),full["screen"])
        for variant in ("flat","near"):
            row = full["accounts"]["Bybit/500/"+variant]["current"]
            self.assertEqual(row["fills"],2)
            self.assertGreater(row["fees"],0)
        with self.assertRaises(ValueError):
            advance(restored,T+12000,ticks,None)

    def wallet(self, amount=180):
        return self.state["accounts"][f"Hyperliquid/{amount}/consensus-240"]

    def test_cost_and_depth(self):
        ticks = [quote(100),signal(200),quote(10000,depth=".001")]
        advance(self.state,T+11000,ticks,{})
        self.assertEqual(self.wallet()["current"]["rejected"],{"history or cost":1})
        self.state = initialize(T-1)
        advance(self.state,T+11000,ticks,sample())
        self.assertEqual(self.wallet()["current"]["rejected"],{"depth":1})
        self.assertFalse(self.wallet()["current"]["fills"])

    def test_exit_and_funding(self):
        advance(self.state,T+1000,[quote(100),signal(200),quote(300,age=100)],sample())
        self.assertFalse(self.wallet()["current"]["fills"])
        advance(self.state,T+11000,[quote(10000)],None)
        for amount in (180,500):
            self.assertEqual(self.wallet(amount)["current"]["positions"],1)
        due = T+15000
        advance(self.state,T+17000,[(due,0,S,None),(due+1000,1,S,(due,due+1000,.001))],None)
        self.assertLess(self.wallet()["current"]["funding"],0)
        pos = self.wallet()["states"]["consensus-240"]["ledger"]["positions"]["B/"+S]
        pos["stop"] = T+17000
        advance(self.state,T+30000,[quote(20000)],None)
        self.assertEqual(self.wallet()["current"]["positions"],0)
        self.assertEqual(self.wallet(500)["current"]["positions"],1)
        limit = 10000+240*60000
        advance(self.state,T+DAY,[quote(limit-1),quote(limit),quote(limit+10000)],None)
        row = self.wallet(500)["days"][0]
        self.assertEqual(row["positions"],0)
        self.assertEqual(row["fills"],2)
        self.assertLess(row["net"],0)
        self.assertNotIn("current",self.wallet())

    def test_worker_checkpoint(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from . import paper_trials as worker
        from .collector import setup
        from .history import archive, reader
        from contextlib import closing

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/"trials.json"
            db = root/"fixture.sqlite"
            with closing(archive(db)) as h:
                setup(h)
                h.commit()
            packet = root/"B-screen.json"
            packet.write_text(json.dumps(dict(stamp=T-500,days=sample())))
            with patch.object(worker,"LAB",root), patch.object(worker,"reader",lambda _:reader(db)):
                worker.cycle(path,T-100)
                packet.write_text(json.dumps(dict(stamp=T+1,days={})))
                worker.cycle(path,T+5000)
                data = worker.load(path)
                self.assertEqual(data["screen_stamp"],T-500)
                self.assertEqual(data["cursor"],T+2500)
                row = data["accounts"]["Bybit/500/near"]["current"]
                self.assertFalse(row["ready"])
                self.assertEqual(row["closes_available"]["Bybit/BTC"],0)
                worker.cycle(path,T+8000)
                self.assertEqual(worker.load(path)["screen"],data["screen"])
                worker.atomic(path,dict(data,version="other"))
                with self.assertRaises(ValueError):
                    worker.cycle(path,T+10000)

    def test_noon_recovery(self):
        half = DAY//2
        for stream in self.state["closes"]:
            self.state["halves"][stream] = {str(d): 100+(d-2*D)*.1 for d in range(2*D-180,2*D)}
        ticks = [quote(i,s) for i in (100,10100,half-1000,half+100,half+10100)
                 for s in self.state["closes"]]
        full = json.loads(json.dumps(self.state))
        advance(full,T+DAY,ticks,{})
        advance(self.state,T+half,ticks[:6],{})
        after = json.loads(json.dumps(self.state))
        advance(after,T+DAY,ticks[6:],None)
        self.assertEqual(full,after)
        for v in ("flat","near"):
            arm = after["accounts"]["Bybit/500/"+v+"-12h"]
            row, = arm["days"]
            self.assertEqual(row["fills"],2)
            self.assertEqual(row["interval_hours"],12)
            self.assertFalse(row["ready"])
            self.assertEqual(row["closes_available"]["Bybit/BTC"],181)
            self.assertAlmostEqual(row["net"],float(row["equity"])/500-1)
            self.assertTrue(all(p["opened"]>T+half for p in arm["states"][v]["ledger"]["positions"].values()))

    def test_missing_half_and_future(self):
        from .paper_trials import half_prices
        self.state["halves"]["Bybit/BTC"] = {str(2*D+i): 100+i for i in (-2,0,1)}
        bars = half_prices(self.state,T)["Bybit/BTC"][0]
        self.assertEqual(set(bars),{D-2})
