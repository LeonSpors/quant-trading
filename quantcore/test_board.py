import json
import secrets
import unittest
from unittest.mock import patch

from . import board
from .collector import setup
from .execution import ledger
from .history import archive


class BoardTests(unittest.TestCase):
    def setUp(self):
        self.host = "private.example"
        self.origin = "https://" + self.host
        self.client = board.create_app(self.host).test_client()

    def get(self, path="/decisions"):
        return self.client.get(path, base_url=self.origin)

    def test_denied(self):
        with patch.object(board, "overview") as data:
            self.assertEqual(self.get().status_code, 303)
            self.assertEqual(self.client.get("/decisions").status_code, 400)
            self.assertEqual(self.client.post("/decisions", base_url=self.origin).status_code, 405)
            self.client.set_cookie(board.COOKIE, secrets.token_urlsafe(32), domain=self.host)
            with patch.object(board, "HTTPConnection") as http:
                http.return_value.getresponse.return_value.status = 303
                self.assertEqual(self.get().status_code, 303)
                http.return_value.getresponse.return_value.status = 200
                self.assertEqual(self.get("/decisions?account=other").status_code, 400)
                self.assertEqual(self.get("/decisions?owner=other").status_code, 400)
            data.assert_not_called()

    @patch.object(board, "authorized", return_value=True)
    def test_safe_data(self, auth):
        def database(path):
            if "ledger" in path:
                return ledger(":memory:")
            db = archive(":memory:")
            setup(db)
            return db
        values = dict(days=100, gross=.12, net=.09, drawdown=.07, sharpe=.85)
        account = dict(reasons={key: {"history": 1} for key in "ABC"})
        summary = dict(stamp=0, accounts={"Bybit/180": account}, private="private-marker",
                       proxy={"primary": dict(full=values, validation=values)},
                       rules={k: dict(name=k, failed=["days"]) for k in "ABC"})
        with patch.object(board.Path, "read_text", return_value=json.dumps(summary)), patch.object(
                board.Path, "read_bytes", side_effect=FileNotFoundError), patch.object(
                board, "validations", return_value={}), patch.object(board, "reader", side_effect=database):
            result = self.get()
        self.assertEqual(result.status_code, 200)
        body = result.get_data(as_text=True)
        for word in ("gesperrt", "veraltet", "9,00 %", "Wallet-Historie"):
            self.assertIn(word, body)
        self.assertNotIn("private-marker", body)
        self.assertIn("no-store", result.headers["Cache-Control"])
        self.assertIn("frame-ancestors 'none'", result.headers["Content-Security-Policy"])
        self.assertIn("Intraday-Prüfung fehlt", body)

    def test_scoped_study(self):
        values = dict(days=0,trades=0)
        study = dict(primary="vote",forward_required=90,active=1,halted=0,enabled=False,
                     full=values,paper=values,validation=values,development_tail=values,
                     plan=dict(target=1095,cap=766,minimum=329,verified=1,remaining=1094,unseen=0),
                     comparisons={},planned=116,archive_days=3,bad_days=0,development=1,prospective=0)
        rule = dict(name="Trend",key="A",stages={},study=study,gates=[],reasons=[])
        with self.client.application.test_request_context():
            html = board.render_template("decisions.html",accounts=board.ACCOUNTS,
                account="Bybit/180",rules=[rule],stale=False,updated="UTC",errors=0)
        self.assertIn("0 von mindestens 90 echten Forward-Tagen",html)
        self.assertIn("Trendabstimmung",html)
        self.assertIn("1 von 1095 geprüften Tagen",html)

    def test_unavailable(self):
        with patch.object(board, "authorized", side_effect=OSError("private-marker")):
            r = self.get()
            self.assertEqual(r.status_code, 503)
            self.assertNotIn(b"private-marker", r.data)
