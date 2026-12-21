import gzip
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .archive_replay import register, roster_valid, wallet_decisions
from .collector import setup
from .handoff import validation_scope
from .test_handoff import fixture as grant
from .backfill import FIRST, END, database, insert
from .development import windows, simulate, quantity, charge, funding
from .development_sources import candle, load_market, trade_sample, streams, atomic
from .history import DAY, digest, archive
from .validation_stats import START
from .validator import refresh, store

ACCOUNT = "Bybit/180"
BTC = "Bybit/BTC"


def fixture(n=150, rate=.0001):
    markets = {}
    for stream in streams("Bybit"):
        bars, rates = {}, {}
        for i in range(n):
            price = 100+i/10
            bars[FIRST+i] = (price, price+1, price-1, price+.01, 100000)
            if not stream.endswith("/spot"):
                rates[FIRST+i] = [rate]*3
        markets[stream] = bars, rates, "x", 1, {}
    return markets


class DevelopmentTests(unittest.TestCase):
    def setUp(self):
        self.db = store(":memory:")
        self.addCleanup(self.db.close)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_registration_and_restart(self):
        before = register(self.db, "sample")
        self.assertGreater(before, END*DAY)
        self.assertEqual(register(self.db, "sample"), before)
        m = fixture()
        now = START*DAY
        reports = refresh(self.db, None, None, now, self.root, m)
        self.assertEqual(len(reports), 12)
        a = reports[ACCOUNT, "A"]
        self.assertEqual(a["archive"]["credited"], 57)
        self.assertEqual(a["evidence"]["days"], 57)
        self.assertEqual(a["validation"]["days"], 0)
        self.assertGreater(a["development_tail"]["days"], 0)
        self.assertNotIn("paper_days", a["evidence"])
        self.assertIsNone(a["evidence"]["walk_forward_sharpe"])
        self.assertEqual(reports[ACCOUNT, "B"]["archive"]["credited"], 0)
        self.assertEqual(reports[ACCOUNT, "C"]["archive"]["credited"], 147)
        self.assertTrue(all(x["stage_reached"] == "BACKTEST" for x in reports.values()))
        copy = store(":memory:")
        self.addCleanup(copy.close)
        self.db.backup(copy)
        self.assertEqual(refresh(copy, None, None, now+1, self.root, m), reports)

    def test_causal_gaps(self):
        m = fixture()
        data = windows(m, "Bybit", "A")
        rows = simulate(m, ACCOUNT, "A", data)
        self.assertTrue(rows[-1]["flat"])
        self.assertGreater(rows[0]["base"]["fees"], 0)
        self.assertAlmostEqual(rows[0]["double"]["fees"], 2*rows[0]["base"]["fees"])
        m[BTC][1].pop(FIRST+110)
        reduced = simulate(m, ACCOUNT, "A", windows(m, "Bybit", "A"))
        self.assertEqual(len(reduced), len(rows)-1)
        self.assertEqual(rows[:10], reduced[:10])
        self.assertTrue(next(x["flat"] for x in reduced if x["day"] == FIRST+109))
        del m[BTC+"/spot"]
        self.assertFalse(windows(m, "Bybit", "C")[0])
        with self.assertRaises(ValueError):
            windows(m, "Bybit", "B")

    def test_depth_lag_and_cost_floor(self):
        m = fixture()
        days = windows(m, "Bybit", "A")
        base = simulate(m, ACCOUNT, "A", days)
        m[BTC][4][FIRST+92] = (.01, .001)
        m[BTC][4][FIRST+93] = (.01, .001)
        altered = simulate(m, ACCOUNT, "A", days)
        self.assertEqual(base[0], altered[0])
        self.assertGreater(altered[1]["base"]["rejected"], 0)
        self.assertGreater(charge(BTC,"base",.01), charge(BTC,"base"))

    def test_scope_and_unseen_boundary(self):
        x = grant("A")
        x.update(scope="USDC-daily-development",validation=dict(days=329,net=.1),
                 archive=dict(credited=766, status="daily development model", halted_days=0, registered=1))
        x["evidence"].update(development_days=766, unseen_days=329)
        self.assertTrue(validation_scope(x))
        self.assertFalse(validation_scope(dict(x, rule="B")))
        self.assertFalse(validation_scope(dict(x, archive=dict(x["archive"], halted_days=1))))
        self.assertFalse(validation_scope(dict(x, validation=dict(days=328, net=.1))))
        self.assertFalse(validation_scope(dict(x, evidence=dict(x["evidence"], paper_days=90))))

    def test_joint_cost_and_stop(self):
        m = fixture(rate=.01)
        rows = simulate(m, ACCOUNT, "C", windows(m, "Bybit", "C"))
        day = rows[0]["base"]
        self.assertEqual(len(day["closed"]), 2)
        self.assertGreater(day["fees"], 0)
        self.assertAlmostEqual(day["net"]*180, sum(x[1] for x in day["closed"]))
        self.assertEqual(funding(-1, [.1, -.1], 120, 80, True), -12)
        self.assertEqual(quantity(BTC, 36, 100000, 10), 0)
        self.assertEqual(quantity(BTC, 36, 100, 1), 0)
        self.assertGreater(charge(BTC+"/spot", "base"), charge(BTC, "base"))
        m[BTC][0][FIRST+92] = (109, 110, 30, 109, 100000)
        row = simulate(m, ACCOUNT, "A", windows(m,"Bybit","A"))[0]
        self.assertTrue(row["base"]["halted"])
        self.assertLess(row["late"]["net"], -.1)

    def test_roster_integrity(self):
        db = archive(":memory:")
        self.addCleanup(db.close)
        spec = dict(roster=[str(i) for i in range(100)], roster_known=FIRST*DAY,
                    first=FIRST, roster_size=100)
        self.assertTrue(roster_valid(db, spec))
        self.assertFalse(roster_valid(db, dict(spec, roster_known=FIRST*DAY+1)))
        self.assertFalse(roster_valid(db, dict(spec, roster=["1"]*100)))
        db.execute("insert into signals values('x','other','BTC','Neu',1,1,2,3,4,'1')")
        self.assertFalse(roster_valid(db, spec))

    def test_wallet_reconstruction_uses_knowledge_time(self):
        db = archive(":memory:")
        self.addCleanup(db.close)
        setup(db)
        t = FIRST*DAY
        for i, dt in enumerate((100, 20000, DAY)):
            db.execute("insert into signals values(?, '1','BTC','Mehr',1,?,?,?,?,'1')",
                       (str(i),t,t+1,t+2,t+dt))
        results = list(wallet_decisions(db, FIRST))
        self.assertEqual(len(results), 8)
        self.assertEqual({r[3] for r in results}, {"observation gap","addition or unresolved"})
        self.assertTrue(all(r[4] is None for r in results))

    def test_verified_input(self):
        src = database(":memory:")
        self.addCleanup(src.close)
        insert(src, "bars", BTC, [(FIRST, 100, 100)])
        insert(src, "funding", BTC, [(FIRST*DAY+i*28800000, .0001) for i in range(3)])
        body = dict(stream=BTC, bars=[[FIRST*DAY, 100, 110, 90, 100, 100]], samples={})
        path = self.root/"data.json"
        atomic(path, dict(sha=digest(body), body=body))
        self.assertEqual(len(load_market(src,path,BTC)[1]), 1)
        src.execute("delete from funding where due=?", (FIRST*DAY,))
        with self.assertRaisesRegex(ValueError, "funding"):
            load_market(src,path,BTC)
        atomic(path, dict(sha="wrong", body=body))
        with self.assertRaisesRegex(ValueError, "identity"):
            load_market(src,path,BTC)
        for t in (END*DAY, FIRST*DAY-1):
            with self.assertRaises(ValueError):
                candle([t, 1, 1, 1, 1, 1])

    @patch("quantcore.development_sources.fetch")
    def test_trade_scope(self, fetch):
        fetch.return_value = gzip.compress(
            f"timestamp,symbol,size,price\n{FIRST*86400},BTCPERP,1,100\n".encode())
        self.assertEqual(trade_sample(BTC, FIRST)[1], 100)
        with self.assertRaises(ValueError):
            trade_sample(BTC, FIRST+1)
        with self.assertRaises(ValueError):
            trade_sample(BTC, END)
