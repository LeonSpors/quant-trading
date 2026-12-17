"""Offline regression using the real UTC archive. No generated prices."""

import hashlib
import json
import os
from pathlib import Path
import unittest
from .data import check_root, connect, funding, read_day, unpack, inventory
from .dashboard import summary
from .paper import paper, STRATEGIES, CAPITALS
from .engine import replay, BASE, FLEX, BRAKE, digest


@unittest.skipUnless(os.getenv("P23_INPUTS"), "Set P23_INPUTS to a local archive")
class ArchiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = check_root(Path(os.environ["P23_INPUTS"]))

    def test_reference(self):
        report = replay(self.root, 9)
        fields = ("day", "sha", "funding", "cohort", "fills")
        self.assertEqual(
            digest([[r[k] for k in fields] for r in report["sources"]]),
            "6a0a3323f6fedcf9fd9629c70232e51ab1c1af4ae02bec7f692645b77de1f385",
        )
        segment = report["segments"][0]
        self.assertEqual((segment["signals"], segment["confirmed"]), (22, 14))
        prior = replay(self.root, 8)["segments"][0]
        for rule, target in ((BASE, 94.0373), (FLEX, 96.5858), (BRAKE, 96.5858)):
            a = segment["accounts"][rule]
            self.assertAlmostEqual(a["equity"], target, places=4)
            self.assertEqual((a["closed"], a["open"]), (1, 1))
            self.assertEqual(prior["accounts"][rule]["series"], a["series"][:-1])
            self.assertEqual(prior["accounts"][rule]["open"], 1)
        for order in segment["orders"]:
            self.assertEqual(order["earliest"], order["signal"] + 6)
            self.assertFalse(order["occupied"] and order["filled"])

    def test_month(self):
        with connect(self.root, True) as db:
            if len(inventory(db)) < 30:
                self.skipTest("30 archive days required")
        report = replay(self.root, 30)
        with self.assertRaisesRegex(ValueError, "verified archive"):
            summary(report)
        fields = ("day", "sha", "funding", "cohort", "fills")
        self.assertEqual(
            digest([[r[k] for k in fields] for r in report["sources"]]),
            "f1eb5accedfd386eff567d6a01c462f97b65b49871edfadd1a508558dffc61ce",
        )
        # Archive curves in the two authorized exports, rounded to four decimals.
        for rule, a in report["segments"][0]["accounts"].items():
            expected = (
                "0826586b9dec1b3112d94fdb929fba818d9f5a3addf3b06db200135cfe182876"
                if rule == BASE
                else "6e6d771bf5738e841d5b205826b68f67f9980d8739ef7b32e6ea6c6b2bebd6ce"
            )
            self.assertEqual(a["exposedMinutes"], 2)
            self.assertIsNone(a["minuteDD"])
            series = [round(float(v), 4) for v in a["series"]]
            self.assertEqual(
                hashlib.sha256(json.dumps(series).encode()).hexdigest(), expected
            )

    def test_paper(self):
        with connect(self.root, True) as db:
            if len(inventory(db)) < 30:
                self.skipTest("30 archive days required")
        p = paper(self.root, 30)
        self.assertEqual((p["signals"], p["confirmed"]), (78, 37))
        self.assertEqual(
            [(r["eur"], r["rule"]) for r in p["rows"]],
            [(e, k) for e in CAPITALS for k in STRATEGIES],
        )
        for r in p["rows"]:
            self.assertEqual((r["operations"], r["closed"], r["open"]), (0, 6, 0))
            self.assertEqual(r["scaled"], int(r["rule"] == "Wallet-Limit"))
            self.assertIsNone(r["minuteDD"])
            self.assertAlmostEqual(r["initialUSD"], r["eur"] * 1.1593)
            self.assertAlmostEqual(
                r["equity"],
                r["initialUSD"] + r["gross"] - r["fees"] - r["slip"] - r["funding"],
            )
        self.assertEqual(p["inputHash"], replay(self.root, 30)["inputHash"])

    def test_validation(self):
        with connect(self.root, True) as db:
            day = read_day(db, 0)
            rates = day["rates"]
            next(iter(rates.values())).popitem()
            with self.assertRaisesRegex(ValueError, "Funding coverage"):
                funding(rates, day["source"]["day"])
            row = db.execute("select checksum,payload from days where idx=0").fetchone()
            with self.assertRaisesRegex(ValueError, "Corrupt day"):
                unpack(("", row[1]), 0)
            with self.assertRaisesRegex(ValueError, "Non-consecutive"):
                unpack(row, 1)
