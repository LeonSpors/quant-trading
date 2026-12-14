"""Private, single-user HTTP entry point."""

import hashlib
import hmac
import os
import re
import secrets
import time
from collections import deque
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from threading import Lock

from flask import Flask, Response, redirect, request

COOKIE = "__Host-session"
ROBOTS = "noindex, nofollow, noarchive, nosnippet, noimageindex"
TTL = 12 * 3600
ROUTES = {
    "/mission": ("mission", 8769, "/mission"),
    "/mission.html": ("mission", 8769, "/mission.html"),
    "/alpha": ("alpha", 8768, "/alpha"),
    "/alpha.html": ("alpha", 8768, "/alpha.html"),
    "/market": ("market", 8767, "/market"),
    "/market.html": ("market", 8767, "/market.html"),
    "/": ("lab", 8766, "/"),
    "/state": ("lab", 8766, "/state"),
    "/research": ("lab", 8766, "/research"),
    "/research.html": ("lab", 8766, "/research.html"),
    "/journal": ("lab", 8766, "/journal"),
    "/single": ("simulator", 8765, "/"),
    "/single/state": ("simulator", 8765, "/state"),
}
LOGIN = Path(__file__).with_name("login.html").read_text(encoding="utf-8-sig")


def password_hash(password, salt):
    return hashlib.scrypt(
        password.encode(), salt=salt, n=2**15, r=8, p=3, maxmem=67108864
    )


def fetch(path):
    host, port, target = ROUTES[path]
    conn = HTTPConnection(host, port, timeout=10)
    try:
        conn.request("GET", target)
        upstream = conn.getresponse()
        if upstream.status != 200:
            return "", 502
        data = upstream.read()
        if target in (
            "/",
            "/research.html",
            "/market.html",
            "/alpha.html",
            "/mission.html",
        ):
            if host != "mission":
                data = data.replace(
                    b"</header>",
                    b'<a href="/mission.html">Mission Control</a></header>',
                    1,
                )
            if host in ("lab", "market"):
                data = data.replace(
                    b"</header>", b'<a href="/alpha.html">Alpha-Labor</a></header>', 1
                )
            data = data.replace(b"http://127.0.0.1:8767/", b"/")
            data = data.replace(b"http://127.0.0.1:8765/", b"/single").replace(
                b"http://127.0.0.1:8766/", b"/"
            )
            if host == "simulator":
                data = data.replace(b'fetch("/state"', b'fetch("/single/state"')
            data = data.replace(
                b'<meta charset="utf-8">',
                b'<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">',
                1,
            )
            data = data.replace(
                b"</header>",
                b'<form method="post" action="/logout"><button>Abmelden</button></form></header>',
                1,
            )
            data = data.replace(
                b"<script>",
                b"""<script>
            window.addEventListener('pageshow',e=>{if(e.persisted)location.reload()});
            const originalFetch=window.fetch.bind(window);
            window.fetch=async(...args)=>{
              const response=await originalFetch(...args);
              if(response.redirected && new URL(response.url).pathname==='/login')location.replace('/login');
              return response
            };
            """,
                1,
            )
        result = Response(data, content_type=upstream.getheader("Content-Type"))
        if path == "/journal":
            result.headers["Content-Disposition"] = "attachment; filename=journal.jsonl"
        return result
    except (OSError, HTTPException):
        return "", 502
    finally:
        conn.close()


def create_app(verifier=None, host=None):
    host = host or os.environ["PRIVATE_HOST"]
    if not re.fullmatch(r"[a-z0-9.-]+", host):
        raise ValueError("Invalid host")
    origin = "https://" + host
    if verifier is None:
        verifier = Path("/run/secrets/verifier").read_text().strip()
    raw = bytes.fromhex(verifier)
    if len(raw) != 80:
        raise ValueError("Invalid verifier")
    salt, digest = raw[:16], raw[16:]
    app = Flask(__name__, static_folder=None)
    app.config["MAX_CONTENT_LENGTH"] = 2048
    lock = Lock()
    sessions = {}
    attempts = deque()

    @app.after_request
    def headers(response):
        response.headers.update(
            {
                "X-Robots-Tag": ROBOTS,
                "Cache-Control": "private, no-store, max-age=0",
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
                "Referrer-Policy": "same-origin",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Security-Policy": "default-src 'none'; connect-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
            }
        )
        return response

    @app.before_request
    def authorize():
        if request.host != host:
            return "", 400
        if request.method == "POST" and request.headers.get("Origin") != origin:
            return "", 403
        if request.path == "/robots.txt":
            return Response("User-agent: *\nDisallow: /\n", mimetype="text/plain")
        if request.path == "/login":
            return None
        with lock:
            if sessions.get(request.cookies.get(COOKIE), 0) <= time.monotonic():
                return redirect("/login", 303)
        return None

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method != "POST":
            return LOGIN.replace("{{error}}", "")
        if request.mimetype != "application/x-www-form-urlencoded":
            return "", 415
        with lock:
            now = time.monotonic()
            while attempts and attempts[0] <= now - 300:
                attempts.popleft()
            if len(attempts) >= 10:
                return LOGIN.replace(
                    "{{error}}", "Bitte spÃ¤ter erneut versuchen."
                ), 429
            attempts.append(now)
            if not hmac.compare_digest(
                password_hash(request.form.get("password", ""), salt), digest
            ):
                return LOGIN.replace("{{error}}", "Anmeldung fehlgeschlagen."), 401
            attempts.clear()
            token = secrets.token_urlsafe(32)
            for key, expiry in list(sessions.items()):
                if expiry <= now:
                    sessions.pop(key)
            if len(sessions) >= 20:
                sessions.pop(next(iter(sessions)))
            sessions[token] = now + TTL
        result = redirect("/", 303)
        result.set_cookie(
            COOKIE,
            token,
            max_age=TTL,
            secure=True,
            httponly=True,
            samesite="Strict",
            path="/",
        )
        return result

    @app.post("/logout")
    def logout():
        with lock:
            sessions.pop(request.cookies.get(COOKIE), None)
        result = redirect("/login", 303)
        result.delete_cookie(COOKIE, secure=True, httponly=True, samesite="Strict")
        result.headers["Clear-Site-Data"] = '"cache"'
        return result

    @app.get("/", defaults={"path": ""})
    @app.get("/<path:path>")
    def resource(path):
        key = "/" + path
        if key not in ROUTES:
            return "", 404
        return fetch(key)

    return app
