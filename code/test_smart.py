import sqlite3
import unittest

from lab_book import Book
from smart import Study, claim, fingerprint, question
from smart_feeds import Feed
from smart_paper import HOUR, advance, begin, dump, execute, release, save, setup, stats
from smart_rules import DAY, DELAYS, WINDOW, analyze, choose, consensus, control, ranks

T = DAY * 20000


def quote(t, mid=100):
    b = Book()
    b.apply(
        {
            "ts": t,
            "type": "snapshot",
            "data": {"u": 2, "b": [[mid - 0.01, 5]], "a": [[mid + 0.01, 5]]},
        }
    )
    return (b, 0.01, 1, 0.01)


def wallet():
    state = {"marginSummary": {"accountValue": 200}, "assetPositions": []}
    series = [
        [
            "perpMonth",
            {
                "pnlHistory": [[T - i * DAY, 80 - i * i] for i in range(10)],
                "accountValueHistory": [[T - i * DAY, 200] for i in range(10)],
            },
        ]
    ]
    fills = []
    for i in range(6):
        for close in (0, 1):
            fills.append(
                {
                    "time": T - i * DAY - (1 - close) * 5 * HOUR,
                    "coin": "ETH",
                    "px": 100 + close,
                    "sz": 1,
                    "side": "A" if close else "B",
                    "startPosition": close,
                    "fee": 0.1,
                    "dir": "trade",
                    "closedPnl": close,
                }
            )
    return analyze(
        "test",
        T,
        state,
        series,
        fills,
        [{"time": T - 10, "delta": {"coin": "ETH", "usdc": -0.2}}],
        [{"time": T, "delta": {"type": "deposit", "usdc": 100}}],
        {},
    )


class SmartTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.feed = Feed(b"salt")
        self.study = Study(self.db, self.feed, T)
        self.s = self.study.s
        self.f = {
            "time": T - 500,
            "seen": T,
            "coin": "ETH",
            "id": "a",
            "price": 100,
            "action": "Long",
            "usd": 120000,
        }

    def test_live_event_is_not_replayed(self):
        uid = "anon"
        row = {
            "coin": "ETH",
            "time": T,
            "px": 100,
            "sz": 1001,
            "tid": 100,
            "startPosition": 0,
            "side": "B",
        }
        self.study.pool["other"] = dict(self.f, id="other")
        self.study.ingest("fill", T + 50, (uid, row), T + 100)
        self.study.ingest("fill", T + 50, (uid, row), T + 200)
        self.assertEqual(len(self.study.recent), 1)
        self.assertEqual(self.s["active"][0]["i"], 4)
        self.assertEqual(self.s["active"][0]["t"], T + 100)
        self.study.ingest("fill", T + 20000, (uid, dict(row, tid=101)), T + 20000)
        self.assertEqual(len(self.study.recent), 1)

    def test_scoring(self):
        p = wallet()
        self.assertAlmostEqual(p["net"], 4.6)
        self.assertEqual(p["grade"], "Plus")
        self.assertEqual(p["hold"], 5)
        self.assertIsNone(p["periods"]["180"])
        self.assertEqual(p["deposits"], 100)
        self.assertEqual(ranks([p, dict(p, id="z")], T), ["test"])
        self.assertFalse(ranks([p], T + DAY + 1))

    def test_rules(self):
        ids = ["a", *map(str, range(1, 50))]
        states = {k: (T, {"ETH": 1}) for k in ids}
        votes = consensus(ids, states, T, "ETH")
        self.assertEqual(votes, [5, 10, 50])
        self.assertEqual(consensus(ids, states, T + 301000, "ETH"), [0] * 3)
        flags = choose(
            self.f,
            ids,
            {"hold": 4},
            votes,
            {"flow": 0.3, "liq": 12000, "trend": True},
            True,
            True,
        )
        self.assertEqual(flags, [True] * 6 + [False] + [True] * 5)
        flags = choose(
            dict(self.f, action="Short"),
            [],
            {"grade": "Minus"},
            [0] * 3,
            {},
            False,
            False,
        )
        self.assertEqual([i for i, x in enumerate(flags) if x], [6])
        self.assertFalse(
            any(choose(dict(self.f, usd=10), [], {}, [0] * 3, {}, False, False))
        )

    def test_control(self):
        pool = {"a": self.f, "b": dict(self.f, id="b")}
        self.assertEqual(control(pool, 0, T, "a")["id"], "b")
        self.assertIsNone(control(pool, 0, T + 61000, "a"))

    def test_twelve_pairs_and_delays(self):
        for i in range(12):
            self.assertTrue(begin(self.db, self.s, T, i, self.f, dict(self.f, id="b")))
            self.assertFalse(begin(self.db, self.s, T + 2000, i, self.f, self.f))
        for phase in (0, HOUR):
            for delay in DELAYS:
                t = T + phase + delay * 1000
                advance(
                    self.db,
                    self.s,
                    t,
                    {"ETH": quote(t, 101 if phase else 100)},
                    {"ETH": (t, 101)},
                )
        self.assertFalse(self.s["active"])
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) FROM ledger").fetchone()[0], 120
        )
        data = release(self.db, self.s, t)
        for row in data["periods"][0]["rows"]:
            for index, c in enumerate(row["delays"]):
                self.assertEqual(c["n"], 1)
                self.assertEqual(c["edge"], 0)
                self.assertEqual(c["lag"], 500 + DELAYS[index] * 1000)
                b = c["book"]
                self.assertAlmostEqual(b["net"], b["gross"] - b["fees"] - b["slip"])
                self.assertGreater(b["fees"], 0)
                self.assertGreater(b["slip"], 0)
        data.update(gap=False, updated=T + DAY, start=T)
        self.assertLessEqual(len(question(data, 0)), 400)
        self.assertTrue(claim(self.db, data, T + DAY))
        self.assertFalse(claim(self.db, data, T + DAY))

    def test_stale(self):
        leg = {}
        self.assertIsNone(execute(leg, T, T + 1000, quote(T), 100))
        self.assertIsNone(execute(leg, T + 1000, T + 1000, quote(T), 100))
        self.assertFalse(leg)
        self.assertTrue(execute(leg, T + 20000, T + 1000, None, 100)["missing"])
        self.assertTrue(execute(leg, T, T, quote(T), 0.1)["missing"])

    def test_private_and_recovery(self):
        addr = "0x" + "1" * 40
        row = {
            "coin": "ETH",
            "time": T,
            "px": 100,
            "sz": 1,
            "tid": 45,
            "users": [addr, "0x" + "2" * 40],
        }
        self.study.ingest("trades", T, [row, row], T)
        self.study.rotate(T)
        self.assertEqual(self.db.execute("SELECT SUM(n) FROM wallets").fetchone()[0], 2)
        self.assertNotIn(addr, "".join(self.db.iterdump()))
        begin(self.db, self.s, T, 1, self.f, self.f)
        save(self.db, self.s)
        self.assertEqual(setup(self.db, T + 100, fingerprint()), self.s)
        with self.assertRaises(ValueError):
            setup(self.db, T + 100, "changed")

    def test_seal(self):
        self.study.ingest("profile", T, wallet(), T)
        self.study.tick(T + WINDOW)
        self.assertEqual(self.s["frozen"], ["test"])
        self.assertTrue(
            begin(self.db, self.s, T + WINDOW + 1, 2, dict(self.f, id="HIDDEN"), self.f)
        )
        self.study.tick(T + WINDOW + 80000)
        data = self.study.report(T + WINDOW + 80000)
        self.assertTrue(data["sealed"])
        self.assertFalse(data["traders"])
        self.assertNotIn("HIDDEN", dump(data))
        self.assertIn("HIDDEN", dump(release(self.db, self.s, T + 2 * WINDOW)))

    def test_multiple_tests(self):
        a = {"gross": 1, "fees": 0, "slip": 0, "net": 1}
        p = stats({d * DAY: {0: a, 1: dict(a, net=0)} for d in range(10)}, 0)
        self.assertAlmostEqual(p["p"], 120 / 1024)
        self.assertEqual(stats({T: {0: a, 1: dict(a, gap=True)}}, 0)["n"], 0)
