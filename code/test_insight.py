import unittest
from unittest.mock import Mock, patch

from insight import manual, now, report, tasks
from insight_budget import (
    budget,
    connect,
    dump,
    estimate,
    invoke,
    reserve,
    settle,
    setup,
)
from insight_paper import (
    BASE,
    WINDOW,
    account,
    advance,
    new_state,
    propose,
    step,
    validate,
    view,
)
from insight_research import clean, payload, snapshot

BODY = payload({"options": {}}, "chat", {})
USAGE = {
    "input_tokens": 100,
    "output_tokens": 200,
    "input_tokens_details": {"cached_tokens": 50, "cache_write_tokens": 10},
}
ANSWER = {"title": "Test", "analysis": "Result", "finding": "Neutral"}


def quote(t, mid=100):
    return {
        "t": t,
        "bid": mid - 0.01,
        "ask": mid + 0.01,
        "mid": mid,
        "rate": 0.001,
        "due": 200,
        "period": 3600,
        "step": 0.01,
        "minimum": 5,
        "minqty": 0.01,
        "depth": 1,
    }


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        setup(self.db)
        self.addCleanup(self.db.close)
        self.t = now()

    def call(self, transport):
        return invoke(
            self.db,
            "one",
            "chat",
            BODY,
            ({}, None),
            lambda v: clean("chat", v),
            transport=transport,
        )

    def test_completed_and_duplicate(self):
        fake = Mock(
            return_value=(
                200,
                {
                    "status": "completed",
                    "usage": USAGE,
                    "output": [
                        {
                            "type": "message",
                            "content": [{"type": "output_text", "text": dump(ANSWER)}],
                        }
                    ],
                },
            )
        )
        self.assertEqual(self.call(fake), ("ok", ANSWER))
        self.assertEqual(self.call(fake)[0], "duplicate")
        fake.assert_called_once()
        b = budget(self.db, self.t)
        self.assertEqual((b["held"], b["usd"], b["spent"]), (0, 8440, 9706))

    def test_billed_incomplete(self):
        self.assertEqual(
            self.call(
                Mock(return_value=(200, {"status": "incomplete", "usage": USAGE}))
            )[0],
            "incomplete",
        )
        self.assertGreater(budget(self.db, self.t)["spent"], 0)

    def test_timeout_remains_reserved(self):
        self.call(Mock(side_effect=TimeoutError))
        setup(self.db)
        self.assertEqual(budget(self.db, self.t)["held"], estimate(BODY)[1])
        self.assertEqual(budget(self.db, self.t + 32 * 86400)["held"], 0)

    def test_denied(self):
        self.assertEqual(
            self.call(Mock(return_value=(401, {"reason": "private"})))[0], "HTTP 401"
        )
        self.assertEqual(budget(self.db, self.t)["remaining"], 10000000)
        with patch("insight.credentials", return_value=None):
            self.assertEqual(manual(self.db, "Test"), "offline")
            self.assertNotIn("private", dump(report(self.db, self.t)))

    def test_thresholds(self):
        for i, kind in enumerate(["proposal", "context", "daily", "chat"]):
            self.assertEqual(
                reserve(
                    self.db,
                    self.t,
                    str(i),
                    "chat" if i == 0 else "daily" if i < 3 else "chat",
                    BODY,
                ),
                "pending",
            )
            settle(
                self.db,
                str(i),
                "ok",
                {"input_tokens": 0, "output_tokens": [110000, 43500, 22000, 43000][i]},
            )
            self.assertEqual(reserve(self.db, self.t, "blocked", kind, BODY), "budget")

    def test_rate(self):
        for i in range(4):
            self.assertEqual(
                reserve(self.db, self.t, str(i), "chat", BODY),
                "pending" if i < 3 else "rate",
            )

    def test_candidate(self):
        with self.assertRaises(ValueError):
            clean("daily", dict(ANSWER, regime="Trend", exposure=200, allow=True))
        with self.assertRaises(ValueError):
            validate(dict(BASE, code="invalid"))
        rule = dict(BASE, family="reversal")
        reserve(self.db, self.t, "idea", "proposal", BODY)
        settle(self.db, "idea", "ok", USAGE, dict(ANSWER, **rule))
        self.assertEqual(
            next(tasks(self.db, self.t, {}))[:2], ("critique", "check-idea")
        )
        s = new_state()
        propose(s, 1, rule, "Test", True)
        propose(s, 1, dict(rule, stop=30), "Test", True)
        self.assertEqual(s["trials"][1]["status"], "Duplikat")
        advance(s, quote(1 + WINDOW), None)
        s["trials"][0]["books"][0]["net"] = 999
        self.assertEqual(len(view(s, 0)["trials"][0]["periods"]), 1)
        advance(s, quote(1 + 2 * WINDOW), None)
        self.assertEqual(len(view(s, 0)["trials"][0]["periods"]), 2)

    def test_next_quote_costs(self):
        a = account(100)
        step(a, quote(100), BASE, 1)
        self.assertEqual(a["qty"], 0)
        step(a, quote(115), BASE)
        self.assertGreater(a["qty"], 0)
        step(a, quote(201, 99), BASE)
        step(a, quote(216, 99), BASE)
        self.assertEqual(a["closed"], 1)
        self.assertLess(a["net"], 100 + a["gross"])
        self.assertAlmostEqual(a["funding"], 0.49 * 99 * 0.001)

    def test_comparison(self):
        s = new_state()
        ctx = {"time": 0, "allow": False, "exposure": 50}
        for t in range(2700, 3601, 60):
            advance(s, dict(quote(t, 101 if t == 3600 else 100), due=7200), ctx)
        advance(s, dict(quote(3615, 101), due=7200), ctx)
        a, b, c = s["accounts"]
        self.assertGreater(a["qty"], b["qty"])
        self.assertGreater(b["qty"], 0)
        self.assertEqual(c["qty"], 0)

    def test_released_only(self):
        source = {
            "updated": now() * 1000,
            "connected": True,
            "online": True,
            "accounts": [],
            "regime": "ok",
            "radar": [],
            "periods": [{"rows": [], "name": "public"}],
            "books": [],
            "execution": [],
            "gap": False,
            "complete": 0,
            "results": {"sealed": "hidden"},
            "secret": "hidden",
        }
        self.assertNotIn("hidden", dump(snapshot(lambda _: dict(source, state=source))))
