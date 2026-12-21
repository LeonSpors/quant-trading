import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from .archive_replay import manifest, prepare, merge
from .backfill import FIRST, END, WALLET, database, insert, download, snapshot
from .collector import record, setup
from .handoff import VERSION, approved
from .historical_study import diagnostics, released_wallets
from .history import DAY, archive, digest, ingest
from .lifecycle import GATES, advance
from .primary import REGISTER
from .research import init
from .test_handoff import fixture
from .validator import store
from .validation_stats import SCENARIOS, evaluate


class BackfillTests(unittest.TestCase):
    def setUp(self):
        self.db = database(":memory:")
        self.addCleanup(self.db.close)

    def test_scoped_concentration(self):
        for rule in ("A","C"):
            ev = fixture(rule)["evidence"]
            self.assertTrue(approved(dict(ev,largest_symbol_share=.7),rule))
            for bad in (dict(largest_symbol_share=.701),dict(largest_symbol_share=.49),
                        dict(two_profitable_markets=False),dict(min_market_closures=9)):
                self.assertFalse(approved(dict(ev,**bad),rule))
            self.assertFalse(approved(ev,"B"))
            self.assertFalse(approved(ev))
            self.assertEqual(advance("VALIDATION",ev,rule),"PAPER")
        forward = {c.key:c.limit for c in GATES["FORWARD_VALIDATION"]}
        forward.update(paper_days=89,paper_total_net=.2,paper_max_drawdown=-.01,holdout_sharpe=1)
        self.assertEqual(advance("FORWARD_VALIDATION",forward,"A"),"FORWARD_VALIDATION")
        self.assertEqual(advance("FORWARD_VALIDATION",dict(forward,paper_days=90),"A"),"LIVE_CANDIDATE")
        with self.assertRaises(PermissionError):
            advance("LIVE_CANDIDATE",forward,"C")

    def test_seal_and_conflicts(self):
        for row in [(END,1,1),(FIRST-1,1,1),(FIRST,1,float("nan"))]:
            with self.assertRaises(ValueError):
                insert(self.db,"bars","Bybit/BTC",[row])
        for _ in range(2):
            insert(self.db,"bars","Bybit/BTC",[(FIRST,1,2)])
        with self.assertRaises(ValueError):
            insert(self.db,"bars","Bybit/BTC",[(FIRST,1,3)])
        self.assertEqual(self.db.execute("select count(*) from bars").fetchone()[0],1)

    def test_contributions_come_from_closed_trades(self):
        trial = dict(net=.01,gross=.02,fees=.1,funding=0,worst=0,
                     closed=[("Bybit/BTC",3),("Bybit/ETH",2)])
        rows = [dict(day=FIRST+i,verified=True,causal=True,**{v:trial for v in SCENARIOS})
                for i in range(10)]
        result = evaluate("A",rows,[])
        evidence = result["evidence"]
        self.assertEqual(evidence["min_market_closures"],10)
        self.assertEqual(evidence["largest_symbol_share"],.6)
        self.assertTrue(evidence["two_profitable_markets"])
        self.assertEqual(result["stage_reached"],"BACKTEST")
        self.assertNotIn("paper_days",evidence)

    @patch("quantcore.backfill.time.sleep")
    def test_interrupted_funding_resumes_with_pacing(self, sleep):
        stream = "Hyperliquid/BTC"
        row = dict(coin="BTC",time=FIRST*DAY,fundingRate=".001")
        with patch("quantcore.backfill.read",side_effect=[[row],TimeoutError,[]]) as fetch:
            with self.assertRaises(TimeoutError):
                download(self.db,stream,"funding",{})
            download(self.db,stream,"funding",{})
            self.assertEqual(fetch.call_args.args[1]["startTime"],FIRST*DAY+1)
            self.assertEqual([x.args for x in sleep.call_args_list],[(15,)]*3)

    @patch("quantcore.backfill.time.sleep")
    def test_pagination(self, sleep):
        pages = [dict(symbol="BTCPERP",list=[[(FIRST+1)*DAY,2,2,2,2]]),
                 dict(symbol="BTCPERP",list=[[FIRST*DAY,1,1,1,1]])]
        with patch("quantcore.backfill.bybit",side_effect=pages) as fetch:
            download(self.db,"Bybit/BTC","bars",{})
            self.assertIn(f"&start={FIRST*DAY}&end={END*DAY-1}",fetch.call_args_list[0].args[0])
            self.assertIn(f"&end={(FIRST+1)*DAY-1}",fetch.call_args.args[0])
        with patch("quantcore.backfill.bybit",return_value=dict(list=[])) as fetch:
            download(self.db,"Bybit/BTC","funding",{})
            self.assertIn(f"&startTime={FIRST*DAY}&endTime={END*DAY-1}",fetch.call_args.args[0])
        out_of_scope = dict(symbol="BTCUSDC",list=[[END*DAY,1,1,1,1]])
        with patch("quantcore.backfill.bybit",return_value=out_of_scope):
            with self.assertRaisesRegex(ValueError,"pagination"):
                download(self.db,"Bybit/BTC/spot","bars",{})
        with patch("quantcore.backfill.read",side_effect=[
                [dict(coin="BTC",time=FIRST*DAY,fundingRate=".001")],[]]) as fetch:
            download(self.db,"Hyperliquid/BTC","funding",{})
            self.assertEqual(fetch.call_args.args[1]["startTime"],FIRST*DAY+1)
        with patch("quantcore.backfill.bybit",return_value=dict(symbol="BTCUSDT",list=[])):
            with self.assertRaises(ValueError):
                download(self.db,"Bybit/BTC","bars",{})

    def test_depth(self):
        row = dict(ts=FIRST*DAY,type="snapshot",data=dict(s="BTCPERP",b=[["99","1"]],a=[["101","1"]]))
        buf = io.BytesIO()
        with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
            z.writestr("data",json.dumps(row)+"\n")
        with patch("quantcore.backfill.fetch",return_value=buf.getvalue()):
            self.assertEqual(snapshot("Bybit/BTC",FIRST,"2022-01-01_BTCPERP_ob200.data.zip")[2],FIRST*DAY)
            with self.assertRaises(ValueError):
                snapshot("Bybit/ETH",FIRST,"2022-01-01_ETHPERP_ob200.data.zip")

    def test_costs_and_missing_funding(self):
        for coin in ("BTC","ETH"):
            name = "Bybit/"+coin
            for day in range(FIRST,FIRST+120):
                insert(self.db,"bars",name,[(day,day,day+1)])
                insert(self.db,"bars",name+"/spot",[(day,day,day+1)])
                insert(self.db,"funding",name,[(day*DAY+i*28800000,.004) for i in range(3)])
        result = diagnostics(self.db)["Bybit"]["reports"]
        self.assertEqual(result["A"]["base"]["full"]["days"],28)
        self.assertGreater(result["A"]["base"]["full"]["net"],result["A"]["double"]["full"]["net"])
        self.assertGreater(result["C"]["base"]["full"]["trades"],0)
        self.db.execute("delete from funding where due=?",((FIRST+100)*DAY,))
        self.assertEqual(diagnostics(self.db)["Bybit"]["reports"]["A"]["base"]["missing"],
                         result["A"]["base"]["missing"]+1)

    def test_released_cohort(self):
        src = archive(":memory:")
        setup(src)
        self.addCleanup(src.close)
        for i in (-1,1):
            t = WALLET*DAY+i*100
            ingest(src,i+2,t,dict(signal=dict(alias="a",stamp=t-10,seen=t-5,checked=t,
                   coin="BTC",kind="Neu",direction=1,px=100)))
        result = released_wallets(src,WALLET+1)
        self.assertEqual(result["accounts"]["Bybit/180"]["signals"],1)
        self.assertEqual(result["accounts"]["Bybit/180"]["candidates"],0)

    def test_frozen_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = dict(version=VERSION,scope="USDC-observed-books",first=FIRST,end=FIRST+1,
                        timing="observed",rules="point-in-time",released=True)
            for name in ("research","history"):
                file = root/(name+".sqlite")
                db = init(file) if name=="research" else archive(file)
                setup(db)
                if name=="research":
                    db.execute("update experiments set stamp=? where id=?", (FIRST*DAY,digest(REGISTER)))
                record(db,"Bybit/BTC"+("/spot" if name=="research" else ""),
                       FIRST*DAY,FIRST*DAY+1,[[["99","1"]],[["101","1"]]])
                db.commit()
                db.close()
                spec[name] = hashlib.sha256(file.read_bytes()).hexdigest()
            file = root/"manifest.json"
            file.write_text(json.dumps(spec))
            db = store(":memory:")
            self.addCleanup(db.close)
            key = prepare(db,manifest(root),root)
            self.assertEqual(prepare(db,manifest(root),root),key)
            scopes = {("Bybit/180","A"):[]}
            self.assertEqual(merge(db,key,scopes)["Bybit/180","A"]["credited"],0)
            file.write_text(json.dumps(dict(spec,end=END+1)))
            with self.assertRaises(ValueError):
                manifest(root)

    def test_merge(self):
        db = store(":memory:")
        self.addCleanup(db.close)
        k = ("Bybit/180","B")
        old = dict(day=FIRST,flat=True,causal=True,verified=True,warmup=False)
        db.execute("insert into daily values(?,?,?,?,?)",("x",FIRST,*k,json.dumps(old)))
        scopes = {k:[dict(day=END+400)]}
        self.assertEqual(merge(db,"x",scopes)[k]["credited"],1)
        self.assertEqual([x["day"] for x in scopes[k]],[FIRST,END+400])
        with self.assertRaises(ValueError):
            merge(db,"x",scopes)
