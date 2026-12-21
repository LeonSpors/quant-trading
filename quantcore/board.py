"""Private, read-only decision page. No browser storage or client data API."""

import json
import os
import re
import sqlite3
import sys
import time
from contextlib import closing
from datetime import datetime, timezone
from http.client import HTTPConnection
from pathlib import Path

from flask import Flask, redirect, render_template, request

from .execution import ACCOUNTS
from .history import DAY, reader
from .handoff import DIRECTORY, MOUNT, VERSION, path_for, validations
from .workload import deployment

COOKIE = "__Host-session"
LABELS = {
    "daily history": "Tageshistorie fehlt", "missing leg": "Ein Markt fehlt",
    "funding gap": "Funding unvollständig", "asynchronous legs": "Kurse zeitversetzt",
    "history": "Wallet-Historie", "addition or unresolved": "Aufstockung oder unklar",
    "no position": "Keine Position", "correlation or quorum": "Zu wenige unabhängige Quellen",
    "cost": "Kosten", "candidate": "Kandidat", "depth": "Markttiefe",
    "minimum notional": "Mindestwert", "minimum quantity": "Mindestmenge",
    "observation gap": "Datenlücke", "unmatched size": "Mengenabweichung",
    "collateral": "Sicherheiten",
}
GATES = dict(data_verified="Datenprüfung", causal="Kausalität", days="Tage",
             min_market_closures="Abschlüsse je Markt", two_profitable_markets="BTC und ETH profitabel",
             trades="Abschlüsse", sharpe="Sharpe", max_drawdown="Drawdown", total_net="Netto",
             deflated_sharpe_probability="Mehrfachtests", overfit_probability="Überanpassung",
             neighbours_positive="Nachbarvarianten", sharpe_double_costs="Doppelte Gebühren",
             sharpe_delayed="Verzögerung", walk_forward_sharpe="Vorwärtsprüfung",
             positive_years="Positive Jahre", pnl_without_top2="Ohne zwei beste Trades",
             largest_symbol_share="Konzentration", prob_drawdown_within_limit="Verlustsimulation")


def report_for(account, key, stamp):
    try:
        report = json.loads(path_for(DIRECTORY, account, key).read_bytes())
        if (report["account"] == account and report["rule"] == key and report["version"] == VERSION
                and report["completed"] <= stamp < report["expires"] and not report.get("error")):
            return report
    except (OSError, ValueError, KeyError, TypeError):
        pass


def authorized(token, host):
    if not token or not re.fullmatch(r"[a-zA-Z0-9_-]{20,200}", token):
        return False
    with closing(HTTPConnection("gateway", 8080, timeout=3)) as conn:
        conn.request("HEAD", "/q.svg", headers={"Host": host, "Cookie": COOKIE + "=" + token})
        return conn.getresponse().status == 200


def streams(db, stamp, count):
    first, last = db.execute("select min(slot),max(slot) from books").fetchone()
    if first is None:
        return None, 0
    start = max(first, stamp // 10000 - 359)
    samples, active = db.execute("""select count(*),count(distinct case when slot>=? then stream end)
        from books where slot between ? and ?""", (stamp // 10000 - 3, start, stamp // 10000)).fetchone()
    return samples / max(1, count * (stamp // 10000 - start + 1)), active


def overview(account, stamp):
    data = json.loads(Path("/research/summary.json").read_text())
    try:
        studies = json.loads(Path("/studies/summary.json").read_bytes())
        if not (0 <= stamp-studies["stamp"] < 90000 and 0 <= stamp-studies["cut"] < 90000):
            studies = {}
    except (OSError,ValueError,TypeError,KeyError):
        studies = {}
    try:
        archive = json.loads(Path("/archive/summary.json").read_bytes())
        if not 0 <= stamp-archive["stamp"] < 4500000:
            archive = {}
    except (OSError, ValueError, TypeError, KeyError):
        archive = {}
    venue = account.split("/")[0]
    with closing(reader("/history/history.sqlite")) as db:
        coverage, active = streams(db, stamp, 14)
        orphan = db.execute("select count(*) from entries where signal is null").fetchone()[0]
        prior = db.execute("select min(n),count(*) from counts where day=?", (stamp // DAY - 1,)).fetchone()
        complete = prior[0] / 8640 if prior[1] == 14 else None
        bad, days = db.execute("select sum(cast(residual as real)>=0.01),count(distinct day) from equity").fetchone()
    with closing(reader("/research/research.sqlite")) as db:
        spot, fresh = streams(db, stamp, 4)
    with closing(reader("/ledger/paper.sqlite")) as db:
        replay = db.execute("select result from reports where account=? order by day desc limit 1",
                            (account,)).fetchone()
    rules = []
    grants = validations(stamp)
    for key in "ABC":
        rule = data["rules"][key]
        reasons = data["accounts"][account]["reasons"][key]
        stages = {}
        report = report_for(account, key, stamp)
        failed = rule["failed"]
        details = None
        if report:
            stages = {k: report[k] for k in ("full", "validation")}
            failed = [x["check"] for x in report["reviews"].get(report["stage_reached"], [])
                      if not x["passed"]]
            origin = report.get("archive", {})
            details = dict(days=report["evidence"]["days"], coverage=report["minimum_coverage"],
                           credited=origin.get("credited", 0),
                           model=origin.get("status") == "daily development model",
                           halted=origin.get("halted_days", 0), samples=origin.get("samples", 0),
                           gaps=origin.get("gaps", 0),
                           tail=report.get("development_tail", {}),
                           time=datetime.fromtimestamp(report["completed"]/1000, timezone.utc)
                           .strftime("%d.%m.%Y %H:%M UTC"))
        elif key == "A" and account.startswith("Bybit/") and data.get("proxy"):
            stages = data["proxy"]["primary"]
        eligible = (account, key) in grants and key in data["accounts"][account].get("approved", [])
        diagnostic = archive.get("venues",{}).get(venue,{}).get("reports",{}).get(key,{})
        wallet = archive.get("wallet",{}).get("accounts",{}).get(account) if key == "B" else None
        rules.append(dict(key=key, name=rule["name"], stages=stages, eligible=eligible,
                          diagnostic=diagnostic, wallet=wallet,
                          study=studies.get("accounts",{}).get(account+"/"+key),
                          signal_counts=studies.get("signals",{}),
                          details=details,
                          gates=[] if eligible else [GATES.get(k, "Weitere Prüfung") for k in failed]
                          or ["Übergabe ausstehend"],
                          reasons=sorted(((LABELS.get(k, "Weitere"), v) for k, v in reasons.items()),
                                         key=lambda pair: -pair[1])))
    return dict(rules=rules, coverage=coverage, active=active, spot=spot, fresh=fresh,
                previous=complete, orphan=orphan, errors=bad, days=days,
                replay=json.loads(replay[0]) if replay else None,
                stale=not 0 <= stamp - data["stamp"] < 45000 or active != 14 or fresh != 4,
                updated=datetime.fromtimestamp(data["stamp"] / 1000, timezone.utc).strftime("%d.%m.%Y · %H:%M:%S UTC"))


def create_app(host=None):
    host = host or os.environ["PRIVATE_HOST"]
    app = Flask(__name__, static_folder=None)

    @app.after_request
    def headers(response):
        response.headers.update({
            "Cache-Control": "private, no-store", "X-Robots-Tag": "noindex, nofollow",
            "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
            "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
        })
        return response

    @app.get("/decisions")
    def decisions():
        if request.host != host:
            return "", 400
        try:
            if not authorized(request.cookies.get(COOKIE), host):
                return redirect("/login", 303)
            account = request.args.get("account", "Bybit/180")
            if account not in ACCOUNTS or set(request.args) - {"account"}:
                return "", 400
            return render_template("decisions.html", accounts=ACCOUNTS, account=account,
                                   **overview(account, int(time.time() * 1000)))
        except Exception:
            return "Daten derzeit nicht erreichbar.", 503

    return app


def manifest(revision, image):
    obj = deployment("paper-board", "quantcore.board", revision, image, [
        ("studies", "/srv/quant/live/study-review/display", "/studies", True),
        ("archive", "/srv/quant/live/market-archive", "/archive", True),
        MOUNT,
        ("history", "/srv/quant/live/paper-history", "/history", True),
        ("research", "/srv/quant/live/paper-rules", "/research", True),
        ("ledger", "/srv/quant/live/paper-sim", "/ledger", True),
    ])
    worker = obj["spec"]["template"]["spec"]["containers"][0]
    worker["command"] = ["gunicorn", "--bind=0.0.0.0:8080", "--threads=3", "quantcore.board:create_app()"]
    worker["env"] = [dict(name="PRIVATE_HOST", value=os.environ["PRIVATE_HOST"])]
    worker["readinessProbe"]["exec"]["command"] = [
        "python", "-c", "import socket; socket.create_connection(('127.0.0.1',8080),2).close()"]
    service = dict(apiVersion="v1", kind="Service", metadata=obj["metadata"],
                   spec=dict(selector=dict(app="paper-board"), ports=[dict(port=8080, targetPort=8080)]))
    return dict(apiVersion="v1", kind="List", items=[obj, service])


if __name__ == "__main__":
    print(json.dumps(manifest(*sys.argv[1:])))
