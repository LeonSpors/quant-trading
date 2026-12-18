"""Private, single-user HTTP entry point."""

import base64
import gzip
import hashlib
import hmac
import json
import math
import os
import re
import secrets
import time
from collections import deque
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from threading import Lock, Thread

from flask import Flask, Response, redirect, request, send_from_directory
from flask_sock import Sock

if __package__:
    from .connections import Connections, Refused
    from .reports import read_json, unpack, validated
else:
    from connections import Connections, Refused
    from reports import read_json, unpack, validated

DIST = Path(__file__).parent / "ui" / "dist"
PAGES = {
    "/p21",
    "/",
    "/mission.html",
    "/market.html",
    "/research.html",
    "/alpha.html",
    "/single",
}
STREAMS = (
    "/state",
    "/market",
    "/mission",
    "/alpha",
    "/research",
    "/single/state",
    "/profit",
    "/intelligence",
    "/discovery",
    "/smart",
)
COOKIE = "__Host-session"
ROBOTS = "noindex, nofollow, noarchive, nosnippet, noimageindex"
TTL = 12 * 3600
ROUTES = {
    "/p22/data": ("p22", 8781, "/p22/data"),
    "/p22/export": ("p22", 8781, "/p22/export"),
    "/p21/data": ("p21", 8780, "/p21/data"),
    "/p21/export": ("p21", 8780, "/p21/export"),
    "/selection": ("selection", 8778, "/selection"),
    "/regime": ("regime", 8779, "/regime"),
    "/trailing": ("trailing", 8777, "/trailing"),
    "/risklab": ("risklab", 8776, "/risklab"),
    "/risk-trades": ("risklab", 8776, "/risk-trades"),
    "/mirror": ("mirror", 8775, "/mirror"),
    "/backtest": ("backtest", 8774, "/backtest"),
    "/smart": ("smart", 8773, "/smart"),
    "/discovery": ("discovery", 8772, "/discovery"),
    "/intelligence": ("intelligence", 8771, "/intelligence"),
    "/profit": ("profit", 8770, "/profit"),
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
# Embed the same mark before authentication without opening a public asset route.
MARK = Path(__file__).parent / "ui" / "public" / "q.svg"
if not MARK.is_file():
    MARK = DIST / "q.svg"
LOGIN = (
    Path(__file__)
    .with_name("login.html")
    .read_text(encoding="utf-8-sig")
    .replace(
        "{{mark}}",
        "data:image/svg+xml;base64,"
        + base64.b64encode(MARK.read_bytes()).decode("ascii"),
    )
)


def password_hash(password, salt):
    return hashlib.scrypt(
        password.encode(), salt=salt, n=2**15, r=8, p=3, maxmem=67108864
    )


def fetch(path):
    if path in PAGES:
        return send_from_directory(DIST, "index.html")
    host, port, target = ROUTES[path]
    timeout = 2 if path in ("/discovery", "/smart", "/backtest", "/mirror") else 10
    if path in ("/p21/export", "/p22/export"):
        timeout = 30
    conn = HTTPConnection(host, port, timeout=timeout)
    try:
        conn.request("GET", target)
        upstream = conn.getresponse()
        if upstream.status != 200:
            return "", 502
        data = upstream.read()
        result = Response(data, content_type=upstream.getheader("Content-Type"))
        if path in ("/p21/export", "/p22/export"):
            result.headers["Content-Disposition"] = f"attachment; filename={path.split('/')[1]}.json"
        if path == "/risk-trades":
            result.headers["Content-Disposition"] = "attachment; filename=risk-trades.jsonl"
        if path == "/journal":
            result.headers["Content-Disposition"] = "attachment; filename=journal.jsonl"
        return result
    except (OSError, HTTPException):
        return "", 502
    finally:
        conn.close()


def research_request(path, body=None):
    target = (
        ("discovery", 8772)
        if path in ("/review", "/receipt")
        else ("intelligence", 8771)
    )
    if path in ("/smart/review", "/smart/receipt"):
        target = ("smart", 8773)
        path = path.removeprefix("/smart")
    conn = HTTPConnection(*target, timeout=100 if path == "/ask" else 5)
    try:
        conn.request(
            "GET" if body is None else "POST",
            path,
            body=json.dumps(body).encode() if body is not None else None,
            headers={"Content-Type": "application/json"},
        )
        return json.loads(conn.getresponse().read())
    finally:
        conn.close()


def review_once(call=research_request, smart=False):
    prefix = "/smart" if smart else ""
    snapshot = call("/intelligence")
    b = snapshot["budget"]
    if (
        not snapshot.get("quote")
        or snapshot["gap"]
        or b["spent"] + b["held"] >= 4500000
    ):
        return
    plan = call(prefix + "/review", {})
    if not plan:
        return
    question = plan["question"]
    if (
        not question.startswith("Smart Money " if smart else "Discovery ")
        or len(question) > 400
    ):
        return
    response = call("/ask", {"question": question})
    record = next(
        (x for x in call("/intelligence")["calls"] if x["question"] == question),
        response,
    )
    call(
        prefix + "/receipt",
        {
            "week": plan["week"],
            "receipt": {
                k: record.get(k) for k in ("status", "usd", "charged", "result")
            },
        },
    )


def review_loop():
    while True:
        time.sleep(900)
        try:
            review_once()
            if os.environ.get("SMART_REVIEW") == "1":
                review_once(smart=True)
        except (
            HTTPException,
            OSError,
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
        ):
            continue


def valid_diagnostics(row, streamed):
    d = row["diagnostics"]
    counts = {"winners", "halved", "quartered", "gapRuns"}
    amounts = {"positive", "topTwo", "topWallet", "realized", "observedDD"}
    if streamed:
        counts.add("shortCount")
        amounts.add("shortNet")
    if not isinstance(d, dict) or set(d) != counts | amounts:
        return False
    if any(type(d[k]) is not int or d[k] < 0 for k in counts):
        return False
    if any(type(d[k]) not in (int, float) or not math.isfinite(d[k]) for k in amounts):
        return False
    brake = row["rule"] == "DD-Bremse"
    return (
        d["winners"] <= row["closed"]
        and (not streamed or d["shortCount"] <= row["closed"])
        and (d["winners"] > 0) == (d["positive"] > 0)
        and 0 <= d["topTwo"] <= d["positive"] + 1e-8
        and 0 <= d["topWallet"] <= d["positive"] + 1e-8
        and (d["winners"] > 2 or abs(d["topTwo"] - d["positive"]) < 1e-8)
        and d["realized"] <= d["positive"] + 1e-8
        and (row["open"] or abs(d["realized"] - row["net"]) < 1e-6)
        and row["dailyDD"] - 1e-8 <= d["observedDD"] <= 1
        and d["gapRuns"] <= row["exposedMinutes"]
        and bool(d["gapRuns"]) == bool(row["exposedMinutes"])
        and d["halved"] + d["quartered"] == (row["scaled"] if brake else 0)
        and (not d["halved"] or d["observedDD"] >= 0.1)
        and (not d["quartered"] or d["observedDD"] >= 0.15)
    )


def valid_scenario(row, days, detailed, streamed):
    if type(days) is not int or type(row["eur"]) is not int:
        return False

    def valid(period, length):
        for key in ("closed", "scaled", "exposedMinutes"):
            if type(period[key]) is not int or period[key] < 0:
                return False
        if period["exposedMinutes"] > length * 1440:
            return False
        for key in ("dailyDD", "net"):
            if type(period[key]) not in (float, int) or not math.isfinite(period[key]):
                return False
        if not 0 <= period["dailyDD"] <= 1:
            return False
        if not detailed:
            return True
        for key in ("gross", "fees", "slip", "funding"):
            if type(period[key]) not in (float, int) or not math.isfinite(period[key]):
                return False
        net = period["gross"] - period["fees"] - period["slip"] - period["funding"]
        return (
            min(period["fees"], period["slip"]) >= 0 and abs(net - period["net"]) < 1e-6
        )

    if type(row["open"]) is not int or row["open"] not in (0, 1):
        return False
    if not valid(row, days) or row["scaled"] > row["closed"] + row["open"]:
        return False
    if "diagnostics" in row and not valid_diagnostics(row, streamed):
        return False
    for field, offset in (("extension", 30), ("continuation", 60), ("after120", 120)):
        if field not in row:
            continue
        ext = row[field]
        if set(ext) != {
            "initialUSD",
            "dailyDD",
            "net",
            "gross",
            "fees",
            "slip",
            "funding",
            "exposedMinutes",
            "closed",
            "scaled",
        }:
            return False
        if not valid(ext, days - offset) or any(
            ext[k] > row[k]
            for k in ("closed", "scaled", "exposedMinutes", "fees", "slip")
        ):
            return False
        initial = ext["initialUSD"]
        end = row["eur"] * 1.1593 + row["net"]
        if not (
            type(initial) in (float, int)
            and initial > 0
            and abs(initial + ext["net"] - end) < 1e-6
        ):
            return False
    return True


def valid_archive(report):
    # Reject raw exports or a journal accidentally copied to the report directory.
    keys = {
        "schema",
        "version",
        "inputHash",
        "days",
        "start",
        "signals",
        "confirmed",
        "missing",
        "fills",
        "accounts",
    }
    fields = {
        "series",
        "minuteDD",
        "gross",
        "fees",
        "slip",
        "funding",
        "operations",
        "exposedMinutes",
        "missed",
        "scaled",
        "closed",
        "open",
    }
    if "paper" in report:
        paper = report["paper"]
        if (
            set(paper) - {"sourceHash", "stream"} != {"version", "usdPerEUR", "rows"}
            or ("sourceHash" in paper and not re.fullmatch("[0-9a-f]{64}", paper["sourceHash"]))
            or not re.fullmatch("[0-9a-f]{64}", paper["version"])
            or paper["usdPerEUR"] != 1.1593
        ):
            return False
        expected = {
            (eur, rule)
            for eur in (180, 200)
            for rule in ("Flexibel", "Wallet-Limit", "DD-Bremse")
        }
        numeric = {"net", "dailyDD", "closed", "open", "scaled", "exposedMinutes"}
        detailed = any("gross" in row for row in paper["rows"])
        fields_expected = numeric | {"eur", "rule"}
        if "stream" in paper:
            stream = paper["stream"]
            if (
                "sourceHash" not in paper
                or not isinstance(stream, dict)
                or set(stream) != {"mode", "verifiedMinutes", "version"}
                or stream["mode"] != "paper"
                or type(report["days"]) is not int
                or type(stream["verifiedMinutes"]) is not int
                or stream["verifiedMinutes"] != report["days"] * 1440
                or not re.fullmatch("[0-9a-f]{64}", stream["version"])
            ):
                return False
            if report["days"] > 120:
                fields_expected.add("after120")
        if "sourceHash" in paper:
            if not detailed:
                return False
            fields_expected.add("diagnostics")
            if report["days"] > 60:
                fields_expected.add("continuation")
        if detailed:
            fields_expected.update(("gross", "fees", "slip", "funding"))
            if report["days"] > 30:
                fields_expected.add("extension")
        for row in paper["rows"]:
            if set(row) != fields_expected or (row["eur"], row["rule"]) not in expected:
                return False
            if not valid_scenario(row, report["days"], detailed, "stream" in paper):
                return False
            expected.remove((row["eur"], row["rule"]))
        if expected:
            return False
        report = {k: v for k, v in report.items() if k != "paper"}
    if set(report) != keys or report["schema"] != "p23.archive.v1":
        return False
    if not all(
        re.fullmatch("[0-9a-f]{64}", report[k]) for k in ("version", "inputHash")
    ):
        return False
    if not all(
        type(report[k]) is int
        for k in keys - {"schema", "version", "inputHash", "accounts"}
    ):
        return False
    if not 1 <= report["days"] <= 365 or set(report["accounts"]) != {
        "Flexibel",
        "DD-Bremse",
        "Bestätigung 2×",
    }:
        return False
    for account in report["accounts"].values():
        if set(account) != fields or not isinstance(account["series"], list):
            return False
        if len(account["series"]) != report["days"] + 1:
            return False
        values = [account[k] for k in fields - {"series", "minuteDD"}]
        if account["minuteDD"] is not None:
            values.append(account["minuteDD"])
        if any(type(x) not in (int, float) for x in values + account["series"]):
            return False
    return True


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
                "Content-Security-Policy": f"default-src 'none'; connect-src 'self' wss://{host}; style-src 'self' 'unsafe-inline'; script-src 'self'; img-src 'self' data:; font-src 'self'; worker-src 'self'; manifest-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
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
                    "{{error}}", "Bitte später erneut versuchen."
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

    if __package__:
        from .sandbox import Sandbox
    else:
        from sandbox import Sandbox
    connections = Connections()
    sandbox = Sandbox(connections)
    changes = deque()
    tracking = None
    if folder := os.getenv("PORTFOLIO_DIR"):
        if __package__:
            from .portfolio import Engine
            from .research import monitor
        else:
            from portfolio import Engine
            from research import monitor
        tracking = Engine(Path(folder) / "tracking.sqlite", connections)
        Thread(target=tracking.run, daemon=True).start()
        Thread(target=monitor, args=(tracking, ROUTES), daemon=True).start()
    if connections.cipher and os.getenv("PAPER_PLANS") == "1":
        if __package__:
            from .plans import run
        else:
            from plans import run
        Thread(target=run, args=(connections,), daemon=True).start()

    @app.route("/api/testnet", methods=["GET", "POST"])
    @app.route("/api/tracking", methods=["GET", "POST"])
    @app.route("/api/connections", methods=["GET", "POST"])
    def account_links():
        if not connections.cipher:
            return {"error": "storage"}, 503
        try:
            testnet = request.path == "/api/testnet"
            track = request.path == "/api/tracking"
            if track and not tracking:
                return {"error": "storage"}, 503
            if request.method != "POST":
                if testnet:
                    return sandbox.handle()
                return tracking.view() if track else connections.snapshot()
            data = request.get_json(silent=True)
            if not isinstance(data, dict):
                return {"error": "input"}, 400
            with lock:
                now = time.monotonic()
                while changes and changes[0] <= now - 300:
                    changes.popleft()
                if len(changes) >= 15:
                    return {"error": "limit"}, 429
                changes.append(now)
                password = data.pop("password", None)
                if (track or (testnet and data.get("action") != "test") or data.get("action") not in ("test","children","agentTest")) and (
                    not isinstance(password, str)
                    or not hmac.compare_digest(password_hash(password, salt), digest)
                ):
                    return {"error": "password"}, 403
            if testnet:
                return sandbox.handle(data)
            if track:
                try:
                    tracking.change(data)
                except (KeyError, ValueError, TypeError, StopIteration):
                    return {"error": "plan"}, 409
                return tracking.view()
            return connections.change(data)
        except Refused as exc:
            return {"error": str(exc)}, 422
        except Exception:
            return {"error": "storage"}, 503

    @app.get("/api/follow")
    @app.route("/api/paper", methods=["GET", "POST"])
    def paper():
        if request.method == "POST" and not request.is_json:
            return "", 415
        service = "wallet-paper" if request.path == "/api/follow" else "paper-engine"
        conn = HTTPConnection(service, 8790, timeout=4)
        try:
            conn.request(
                request.method, "/paper",
                request.get_data() if request.method == "POST" else None,
                {"Content-Type": "application/json"},
            )
            reply = conn.getresponse()
            if reply.status != 200:
                return "", 409 if reply.status == 409 else 503
            data = reply.read(512001)
            if len(data) > 512000 or json.loads(data).get("paper") is not True:
                return "", 502
            return Response(data, mimetype="application/json")
        except (OSError, HTTPException, ValueError, AttributeError):
            return "", 503
        finally:
            conn.close()

    @app.post("/logout")
    def logout():
        with lock:
            sessions.pop(request.cookies.get(COOKIE), None)
        result = redirect("/login", 303)
        result.delete_cookie(COOKIE, secure=True, httponly=True, samesite="Strict")
        result.headers["Clear-Site-Data"] = '"cache"'
        return result

    # Share a short snapshot cache across dashboard tabs.
    cache = {}
    gates = {key: Lock() for key in STREAMS}
    app.config["SOCK_SERVER_OPTIONS"] = {"max_message_size": 1024, "ping_interval": 25}
    sock = Sock(app)

    @sock.route("/stream")
    def stream(ws):
        if request.headers.get("Origin") != origin:
            ws.close(1008)
            return
        token = request.cookies.get(COOKIE)

        def allowed():
            with lock:
                return sessions.get(token, 0) > time.monotonic()

        sent = {}
        while allowed():
            for key in STREAMS:
                with gates[key]:
                    at, body, compressed = cache.get(key, (0, None, None))
                    if time.monotonic() - at > (25 if key == "/research" else 4):
                        response = fetch(key)
                        body = (
                            response.get_data()
                            if isinstance(response, Response)
                            else b"null"
                        )
                        body = '["' + key + '",' + body.decode("utf-8") + "]"
                        compressed = gzip.compress(body.encode(), compresslevel=2)
                        at = time.monotonic()
                        cache[key] = (at, body, compressed)
                if not allowed():
                    ws.close(1008)
                    return
                if sent.get(key) != at:
                    ws.send(compressed if request.args.get("gzip") == "1" else body)
                    sent[key] = at
            if ws.receive(timeout=5) is not None:
                break
        ws.close(1008)

    @app.post("/ask")
    def ask():
        if request.mimetype != "application/json":
            return "", 415
        conn = HTTPConnection("intelligence", 8771, timeout=100)
        try:
            conn.request(
                "POST",
                "/ask",
                body=request.get_data(),
                headers={"Content-Type": "application/json"},
            )
            result = conn.getresponse()
            return Response(
                result.read(), status=result.status, mimetype="application/json"
            )
        except (OSError, HTTPException):
            return "", 502
        finally:
            conn.close()

    @app.get("/p23/data")
    @app.get("/p24/results")
    def archive_report():
        folder = os.environ.get("P23_REPORT_DIR")
        if not folder:
            return "", 404
        try:
            root = Path(folder)
            current = root / "current.json"
            if current.exists():
                batch = unpack(read_json(current))
                report = validated(batch)
                envelope = batch["dashboard"]
                if not valid_archive(unpack(envelope)):
                    return "", 503
                if request.path == "/p24/results":
                    age = time.time() * 1000 - report["checked"]
                    return dict(
                        report,
                        failed=(root / "failed").exists(),
                        stale=not 0 <= age < 45 * 60 * 1000,
                    )
            elif request.path == "/p24/results":
                return "", 503 if (root / "failed").exists() else 404
            else:
                envelope = read_json(root / "dashboard.json")
                if not valid_archive(unpack(envelope)):
                    return "", 503
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
            RecursionError,
            OverflowError,
        ):
            return "", 503
        return envelope

    @app.get("/", defaults={"path": ""})
    @app.get("/<path:path>")
    def resource(path):
        key = "/" + path
        if path.startswith("assets/"):
            return send_from_directory(DIST / "assets", path.removeprefix("assets/"))
        if path in {
            "app.webmanifest",
            "sw.js",
            "q.svg",
            "icon192.png",
            "icon512.png",
        }:
            return send_from_directory(DIST, path)
        if key not in ROUTES and key not in PAGES:
            return "", 404
        return fetch(key)

    if os.environ.get("DISCOVERY_REVIEW") == "1":
        Thread(target=review_loop, daemon=True).start()
    return app
