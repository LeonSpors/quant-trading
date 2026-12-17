import json
import os
import secrets
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gateway.app import COOKIE, PAGES, ROUTES, TTL, create_app, password_hash

ORIGIN = "https://private.example"


class GatewayTests(unittest.TestCase):
    def setUp(self):
        salt = secrets.token_bytes(16)
        self.password = secrets.token_urlsafe(27)
        self.client = create_app(
            (salt + password_hash(self.password, salt)).hex(), host="private.example"
        ).test_client()

    def post(self, path="/login", password=None, origin=ORIGIN):
        return self.client.post(
            path,
            base_url=ORIGIN,
            headers={"Origin": origin},
            data={"password": password or self.password},
        )

    def test_private_question(self):
        def ask(origin):
            return self.client.post(
                "/ask",
                base_url=ORIGIN,
                headers={"Origin": origin},
                json={"question": "Test"},
            )

        with patch("gateway.app.HTTPConnection") as backend:
            self.assertEqual(ask(ORIGIN).status_code, 303)
            self.post()
            self.assertEqual(ask("https://other.example").status_code, 403)
            self.assertEqual(self.post("/ask").status_code, 415)
            backend.assert_not_called()
            result = backend.return_value.getresponse.return_value
            result.status = 200
            result.read.return_value = b"{}"
            self.assertEqual(ask(ORIGIN).status_code, 200)
            backend.return_value.request.assert_called_once()

    def test_review_budget_and_receipt(self):
        from gateway.app import review_once

        log = []

        def call(path, body=None):
            log.append((path, body))
            if path == "/intelligence":
                return {
                    "budget": {"spent": spent, "held": 100},
                    "gap": False,
                    "quote": True,
                    "calls": [
                        {"question": "Discovery W1", "usd": 42000, "status": "ok"}
                    ],
                }
            if path == "/review":
                return {"week": 0, "question": "Discovery W1"}
            return {}

        spent = 4499900
        review_once(call)
        self.assertEqual(len(log), 1)
        spent = 0
        review_once(call)
        self.assertEqual(log[-1][0], "/receipt")
        self.assertEqual(log[-1][1]["receipt"]["usd"], 42000)

    def test_smart_review_is_private(self):
        from gateway.app import review_once

        log = []

        def call(path, body=None):
            log.append((path, body))
            if path == "/intelligence":
                return {
                    "budget": {"spent": 0, "held": 0},
                    "gap": False,
                    "quote": True,
                    "calls": [
                        {"question": "Smart Money W1", "usd": 45000, "status": "ok"}
                    ],
                }
            if path == "/smart/review":
                return {"week": 0, "question": "Smart Money W1"}
            return {}

        review_once(call, smart=True)
        self.assertEqual(log[-1][0], "/smart/receipt")
        self.assertEqual(log[-1][1]["receipt"]["usd"], 45000)
        self.post()
        for path in ("/smart/receipt", "/smart/review"):
            self.assertEqual(self.client.get(path, base_url=ORIGIN).status_code, 404)

    def test_archive_report(self):
        self.post()

        def status():
            return self.client.get("/p23/data", base_url=ORIGIN).status_code

        with (
            TemporaryDirectory() as folder,
            patch.dict("os.environ", {"P23_REPORT_DIR": folder}),
        ):
            self.assertEqual(status(), 503)
            path = Path(folder) / "dashboard.json"
            path.write_bytes(b'{"payload":"{}", "sha256":"wrong"}')
            self.assertEqual(status(), 503)
            path.write_bytes(b"x" * 131073)
            self.assertEqual(status(), 503)
        with patch.dict("os.environ", {"P23_REPORT_DIR": ""}):
            self.assertEqual(status(), 404)

    @unittest.skipUnless(os.getenv("P25_REPORT"), "Set P25_REPORT to a verified report")
    def test_extended_paper(self):
        from gateway.reports import pack, unpack

        report = unpack(json.loads(Path(os.environ["P25_REPORT"]).read_bytes()))
        self.assertGreater(report["days"], 30)
        self.post()
        with (
            TemporaryDirectory() as folder,
            patch.dict("os.environ", {"P23_REPORT_DIR": folder}),
        ):

            def status(data):
                path = Path(folder) / "dashboard.json"
                path.write_text(json.dumps(pack(data)), encoding="utf-8")
                return self.client.get("/p23/data", base_url=ORIGIN).status_code

            self.assertEqual(status(report), 200)
            for key in ("initialUSD", "fees", "net", "unexpected"):
                changed = json.loads(json.dumps(report))
                tail = changed["paper"]["rows"][0]["extension"]
                tail[key] = tail.get(key, 0) + 1
                self.assertEqual(status(changed), 503)

            if "sourceHash" in report["paper"]:
                for key in ("halved", "unexpected", "gapRuns", "topTwo"):
                    changed = json.loads(json.dumps(report))
                    diag = changed["paper"]["rows"][0]["diagnostics"]
                    diag[key] = 1000000
                    self.assertEqual(status(changed), 503)
                if report["days"] > 60:
                    changed = json.loads(json.dumps(report))
                    changed["paper"]["rows"][0]["continuation"]["net"] += 1
                    self.assertEqual(status(changed), 503)

            if "stream" in report["paper"]:
                for key, value in (
                    ("mode", "live"),
                    ("verifiedMinutes", 0),
                    ("extra", True),
                ):
                    changed = json.loads(json.dumps(report))
                    changed["paper"]["stream"][key] = value
                    self.assertEqual(status(changed), 503)
                if report["days"] > 120:
                    changed = json.loads(json.dumps(report))
                    changed["paper"]["rows"][0]["after120"]["net"] += 1
                    self.assertEqual(status(changed), 503)

    def test_login_mark(self):
        for result in (
            self.client.get("/login", base_url=ORIGIN),
            self.post(password="invalid"),
        ):
            self.assertEqual(result.data.count(b"data:image/svg+xml;base64,"), 2)
            self.assertNotIn(b"{{", result.data)
            self.assertIn(b'autocomplete="current-password"', result.data)
            self.assertIn(
                "img-src 'self' data:", result.headers["Content-Security-Policy"]
            )
        self.assertEqual(result.status_code, 401)
        self.assertIn(b"Anmeldung fehlgeschlagen", result.data)

    def test_public_surface(self):
        with patch("gateway.app.fetch") as backend:
            for path in [
                *ROUTES,
                "/p23/data",
                "/p24/results",
                "/assets/app.js",
                "/stream",
                "/app.webmanifest",
                "/q.svg",
                "/sw.js",
                "/icon192.png",
                "/icon512.png",
                "/unknown",
                "/sitemap.xml",
                "/login",
                "/robots.txt",
            ]:
                response = self.client.get(path, base_url=ORIGIN)
                self.assertIn("noindex", response.headers["X-Robots-Tag"])
                self.assertIn("no-store", response.headers["Cache-Control"])
                self.assertNotIn(b"trading", response.data.lower())
                if path not in ("/login", "/robots.txt"):
                    self.assertEqual(response.status_code, 303)
                    self.assertEqual(response.location, "/login")
            backend.assert_not_called()

    def test_study_downloads(self):
        self.post()
        for worker, port in (("p21", 8780), ("p22", 8781)):
            path = f"/{worker}/export"
            with (
                self.subTest(path=path),
                patch("gateway.app.HTTPConnection") as backend,
            ):
                response = backend.return_value.getresponse.return_value
                response.status = 200
                response.getheader.return_value = "application/json"
                response.read.return_value = b"{}"
                result = self.client.get(path, base_url=ORIGIN)
                backend.assert_called_once_with(worker, port, timeout=30)
                backend.return_value.request.assert_called_once_with("GET", path)
                self.assertEqual(result.status_code, 200)
                self.assertEqual(
                    result.headers["Content-Disposition"],
                    f"attachment; filename={worker}.json",
                )
                self.assertIn("no-store", result.headers["Cache-Control"])
                self.assertIn("noindex", result.headers["X-Robots-Tag"])
                response.status = 500
                self.assertEqual(
                    self.client.get(path, base_url=ORIGIN).status_code, 502
                )

    def test_session_and_logout(self):
        self.assertEqual(self.post(origin="https://invalid.example").status_code, 403)
        self.assertEqual(self.post(password="wrong").status_code, 401)
        result = self.post()
        self.assertEqual(result.status_code, 303)
        for value in (COOKIE, "Secure", "HttpOnly", "SameSite=Strict"):
            self.assertIn(value, result.headers["Set-Cookie"])
        cookie = self.client.get_cookie(COOKIE, domain="private.example")
        with patch("gateway.app.fetch", return_value="private"):
            for path in ROUTES:
                r = self.client.get(path, base_url=ORIGIN)
                self.assertEqual(r.data, b"private")
                self.assertIn("noindex", r.headers["X-Robots-Tag"])
            self.post("/logout")
            self.client.set_cookie(COOKIE, cookie.value, domain="private.example")
            self.assertEqual(self.client.get("/", base_url=ORIGIN).status_code, 303)

    def test_expiry_and_limit(self):
        with patch("gateway.app.time.monotonic", return_value=42):
            self.post()
        with patch("gateway.app.time.monotonic", return_value=TTL + 43):
            self.assertEqual(
                self.client.get("/state", base_url=ORIGIN).status_code, 303
            )
        with patch("gateway.app.password_hash", return_value=b"invalid"):
            for _ in range(10):
                self.assertEqual(self.post().status_code, 401)
            self.assertEqual(self.post().status_code, 429)

    def test_private_shell(self):
        self.post()
        with (
            TemporaryDirectory() as folder,
            patch("gateway.app.DIST", Path(folder)),
            patch("gateway.app.HTTPConnection") as backend,
        ):
            root = Path(folder)
            (root / "assets").mkdir()
            (root / "index.html").write_text("shell")
            (root / "assets/app.js").write_text("private")
            for path in PAGES | {"/assets/app.js"}:
                with self.client.get(path, base_url=ORIGIN) as response:
                    self.assertEqual(
                        response.data, b"shell" if path in PAGES else b"private"
                    )
                    self.assertIn("noindex", response.headers["X-Robots-Tag"])
                    self.assertIn("no-store", response.headers["Cache-Control"])
            self.assertEqual(
                self.client.get("/assets/../index.html", base_url=ORIGIN).status_code,
                404,
            )
            backend.assert_not_called()
