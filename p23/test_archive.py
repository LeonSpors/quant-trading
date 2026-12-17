"""Offline regression using the real UTC archive. No generated prices."""

import hashlib
import json
import os
from pathlib import Path
import unittest
from .data import check_root, connect, funding, read_day, unpack, inventory
from .dashboard import summary
from .paper import PaperBook, paper, STRATEGIES, CAPITALS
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

    def test_shared_stream(self):
        with connect(self.root, True) as db:
            if len(inventory(db)) < 60:
                self.skipTest("60 archive days required")
        from unittest.mock import patch
        from .engine import candidates

        accounts = PaperBook()
        with patch("p23.engine.candidates", wraps=candidates) as stream:
            combined = replay(self.root, 60, paper=accounts)
            self.assertEqual(stream.call_count, 60)
        self.assertEqual(combined, replay(self.root, 60))
        before = paper(self.root, 30)
        after = accounts.report(combined)
        self.assertEqual(len(after["rows"]), 6)
        self.assertEqual((after["signals"], after["confirmed"]), (210, 103))
        fields = ("day", "sha", "funding", "cohort", "fills")
        self.assertEqual(
            digest([[s[k] for k in fields] for s in combined["sources"]]),
            "5d2f549f44cf607b68e6b1b89b655d14e4cf9b2f91edd99923c2260f5016e023",
        )
        # Independent 60-day run of the pre-consolidation paper loop.
        metrics = ("net", "gross", "fees", "slip", "funding", "dailyDD")
        self.assertEqual(
            digest(
                [
                    [r["eur"], r["rule"], *[round(r[k], 8) for k in metrics]]
                    for r in after["rows"]
                ]
            ),
            "d9e5a064a4008fbdebff451b7f637fa436a6adc1b1e7768d9590de3f3ee6518d",
        )
        for previous, full in zip(before["rows"], after["rows"], strict=True):
            self.assertNotIn("extension", previous)
            self.assertEqual(previous["eur"], full["eur"])
            self.assertEqual(previous["rule"], full["rule"])
            self.assertEqual(full["operations"], 0)
            tail = full["extension"]
            self.assertEqual(tail["initialUSD"], previous["equity"])
            self.assertAlmostEqual(tail["initialUSD"] + tail["net"], full["equity"])
            for key in (
                "gross",
                "fees",
                "slip",
                "funding",
                "net",
                "scaled",
                "closed",
                "exposedMinutes",
            ):
                self.assertAlmostEqual(previous[key] + tail[key], full[key])
            self.assertEqual(full["minuteDD"] is None, full["exposedMinutes"] > 0)

    def test_120_days(self):
        with connect(self.root, True) as db:
            if len(inventory(db)) < 120:
                self.skipTest("120 archive days required")
        book = PaperBook()
        result = replay(self.root, 120, paper=book)
        sources = result["sources"]
        fields = ("day", "sha", "funding", "cohort", "wallets", "fills")
        self.assertEqual(sum(r["fills"] for r in sources), 219561944)
        self.assertEqual(
            digest([[r[k] for k in fields] for r in sources]),
            "c7934045029c1fa1baea52113545774c5fdadbcab99ca6b98dfe5ec463b87823",
        )
        # Fingerprints of all 121 opening and closing marks from the approved exports.
        for rule, account in result["segments"][0]["accounts"].items():
            expected = (
                "840f9b656bdf9fd13a6991623f181e34a672173548868f08be0f2c2fbdd1bf0b"
                if rule == BASE
                else "7817686dc716b9ea96591ec29f0a7dcb51e700171e716cd6e8bb1ef19df0f8e7"
            )
            self.assertEqual(
                digest([round(float(v), 4) for v in account["series"]]), expected
            )
        first = paper(self.root, 60)["rows"]
        full = book.report(result)["rows"]
        for before, row in zip(first, full, strict=True):
            new = row["continuation"]
            self.assertEqual(before["equity"], new["initialUSD"])
            self.assertAlmostEqual(before["net"] + new["net"], row["net"])
            self.assertEqual(
                before["exposedMinutes"] + new["exposedMinutes"], row["exposedMinutes"]
            )
            d = row["diagnostics"]
            self.assertEqual((row["closed"], row["open"], d["winners"]), (23, 1, 11))
            self.assertEqual((row["exposedMinutes"], d["gapRuns"]), (58, 43))
            self.assertEqual((d["halved"], d["quartered"]), (0, 0))
            self.assertEqual(row["scaled"], 8 if row["rule"] == "Wallet-Limit" else 0)
            self.assertLess(d["observedDD"], 0.10)
            self.assertGreater(d["topTwo"], row["net"] * 0.85)
            self.assertLessEqual(d["winners"], row["closed"])
            self.assertLessEqual(d["topTwo"], d["positive"] + 1e-8)
            self.assertLessEqual(d["topWallet"], d["positive"] + 1e-8)
            self.assertEqual(
                d["halved"] + d["quartered"],
                row["scaled"] if row["rule"] == BRAKE else 0,
            )
            self.assertEqual(row["minuteDD"] is None, d["gapRuns"] > 0)
            self.assertEqual(row["operations"], 0)

    def test_180_days(self):
        with connect(self.root, True) as db:
            if len(inventory(db)) < 180:
                self.skipTest("180 archive days required")
        book = PaperBook()
        result = replay(self.root, 180, paper=book)
        fields = ("day", "sha", "funding", "cohort", "wallets", "fills")
        self.assertEqual(sum(r["fills"] for r in result["sources"]), 319675708)
        self.assertEqual(
            digest([[r[k] for k in fields] for r in result["sources"]]),
            "9dab6dd60c4b23677aed24fb7fd011022ccb9be8cd64d77ecc9f82583ac906fa",
        )
        for rule, account in result["segments"][0]["accounts"].items():
            expected = (
                "b4eec127aacda1e92d2f173a397ae59286f8f9041d997c544a7e59b272722f38"
                if rule == BASE
                else "35caf042bbd644ee941ac98d9fa86d4b2c2fc95c9d9a2dd2db45372c7265fa56"
            )
            self.assertEqual(
                digest([round(float(v), 4) for v in account["series"]]), expected
            )
        rows = book.report(result)["rows"]
        self.assertEqual(len(rows), 6)
        for previous, row in zip(paper(self.root, 120)["rows"], rows, strict=True):
            self.assertEqual(
                (row["eur"], row["rule"]), (previous["eur"], previous["rule"])
            )
            self.assertEqual(previous["equity"], row["after120"]["initialUSD"])
            for k in (
                "gross",
                "fees",
                "slip",
                "funding",
                "net",
                "scaled",
                "closed",
                "exposedMinutes",
            ):
                self.assertAlmostEqual(previous[k] + row["after120"][k], row[k])
            self.assertEqual(row["operations"], 0)
            self.assertLessEqual(row["diagnostics"]["shortCount"], row["closed"])

    def test_minute_safety(self):
        from .stream import PaperStream, frames, MIN

        with connect(self.root, True) as db:
            item = read_day(db, 0)
        first, second, third = list(frames(item))[:3]
        now = (first["minute"] + 1) * MIN
        for bad, clock in (
            (first, now - 1),
            (first, now + MIN),
            (dict(first, funding={}), now),
            (dict(first, rankCutoff=first["minute"]), now),
            (dict(first, mode="live"), now),
        ):
            stream = PaperStream()
            with self.assertRaises(ValueError):
                stream.accept(bad, now_ms=clock)
            self.assertTrue(stream.status()["stopped"])
            with self.assertRaises(ValueError):
                stream.accept(first, now_ms=now)
        for packet in (first, third):
            stream = PaperStream()
            stream.accept(first, now_ms=now)
            with self.assertRaisesRegex(ValueError, "consecutive"):
                stream.accept(packet, now_ms=(packet["minute"] + 1) * MIN)
            self.assertEqual(stream.minutes, 1)
        stream = PaperStream()
        stream.accept(first, now_ms=now)
        stream.stop()
        stream.accept(second, now_ms=now + MIN)
        self.assertTrue(stream.status()["stopped"])

    def test_exposure_interlock(self):
        from .stream import PaperStream, frames, MIN

        stream = PaperStream()
        with connect(self.root, True) as db:
            if len(inventory(db)) < 12:
                self.skipTest("12 archive days required")
            for index in range(12):
                for frame in frames(read_day(db, index)):
                    stream.receive(frame, now_ms=(frame["minute"] + 1) * MIN)
                    if stream.stopped:
                        self.assertTrue(
                            any(a["gaps"] for a in stream.status()["accounts"])
                        )
                        self.assertTrue(
                            any(a["open"] for a in stream.status()["accounts"])
                        )
                        return
        self.fail("First missing BTC mark should latch the paper stop")

    def test_paper_stop(self):
        from .stream import PaperStream, frames, MIN

        stream = PaperStream()
        stream.stop()
        with connect(self.root, True) as db:
            for index in range(9):
                for frame in frames(read_day(db, index)):
                    stream.accept(frame, now_ms=(frame["minute"] + 1) * MIN)
        self.assertGreater(stream.state["confirmed"], 0)
        for a in stream.status()["accounts"]:
            self.assertEqual((a["open"], a["closed"]), (0, 0))
            self.assertAlmostEqual(a["equity"], a["eur"] * 1.1593)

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
