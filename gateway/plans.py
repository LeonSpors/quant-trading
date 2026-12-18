"""Independent per-connection simulations. Only public quotes and confirmed signals."""

import json
import secrets
import time
from decimal import Decimal
from http.client import HTTPConnection

from p27.core import market
from p28 import feeds
from p28.books import RULES, TECH, books, offer, step

if __package__:
    from .connections import Refused
else:
    from connections import Refused


def clock():
    return time.time_ns() // 1000000


def configure(region, current, data):
    if set(data) != {
        "action",
        "venue",
        "revision",
        "capital",
        "mode",
        "budget",
        "limit",
        "paused",
    }:
        raise Refused("plan")
    for field, low, high in (
        ("capital", 10, 100000),
        ("budget", 1, 100),
        ("limit", 1, 19),
    ):
        value = data[field]
        if type(value) is not int or not low <= value <= high:
            raise Refused("plan")
    capital = data["capital"]
    mode = data["mode"]
    if (
        mode not in RULES
        or type(data["paused"]) is not bool
        or capital * data["budget"] < 1000
    ):
        raise Refused("plan")
    if data["revision"] != (current["revision"] if current else ""):
        raise Refused("revision")
    if (
        current
        and current["position"]
        and any(data[k] != current[k] for k in ("capital", "budget", "mode", "limit"))
    ):
        raise Refused("position")
    if not current or capital != current["capital"] or mode != current["mode"]:
        venue = "Hyperliquid" if region in ("hl", "hlsub") else "Bybit"
        current = next(x for x in books() if x["venue"] == venue and x["mode"] == mode)
        current.update(
            id=region,
            capital=capital,
            cash=str(capital),
            equity=str(capital),
            peak=str(capital),
            history=[],
            events=[],
            started=clock(),
            stamp=0,
        )
    current.update(
        revision=secrets.token_hex(12),
        budget=data["budget"],
        limit=data["limit"],
        paused=data["paused"],
        pending=None,
        since=clock(),
    )
    if Decimal(current["dd"]) * 100 >= current["limit"]:
        current["locked"] = True
    return current


def signals(quotes=None):
    client = HTTPConnection("wallet-paper", 8790, timeout=3)
    try:
        client.request("GET", "/paper")
        res = client.getresponse()
        if res.status != 200:
            return None
        feed = json.loads(res.read(512001))
        now = clock()
        if quotes is not None and feed.get("paper") is True:
            for key, q in feed.get("quotes", {}).items():
                if 0 <= now - q[0] <= 16000:
                    quotes[key] = q
        if (
            feed["paper"] is not True
            or feed["partial"]
            or now >= feed["until"]
            or not 0 <= now - feed["updated"] <= 25000
            or not 0 <= now - feed["cursor"] <= 160000
        ):
            return None
        return [
            s
            for s in reversed(feed["recent"])
            if s["confirmed"] is True
            and s["coin"] in feeds.COINS
            and 0 <= now - (s["stamp"] // 60000 + 6) * 60000 <= 120000
        ]
    finally:
        client.close()


def advance(a, specs, recent):
    now = clock()
    if a["pending"] and now - a["pending"]["at"] > 30000:
        a.update(pending=None, reason="Signal abgelaufen", missed=a["missed"] + 1)
    if a["mode"] not in TECH and not a["paused"]:
        for item in recent:
            if item["stamp"] > a["since"]:
                offer(a, item, now)
                a["since"] = item["stamp"]
    target = a["position"] or a["pending"]
    coin = target["coin"] if target else "BTC"
    key = a["venue"] + "/" + coin
    if key != a.get("market"):
        a.update(market=key, history=[])
    q = feeds.quote(key)
    if q[0] <= max(a["started"], a["stamp"]):
        return
    frame = market(a["history"], q, clock())
    rates = {}
    pos = a["position"]
    if pos and pos["due"] <= q[0]:
        try:
            rates[pos["due"]] = feeds.funding(key, pos["due"])
        except Exception:
            pass  # The shared ledger blocks settlement until a rate is available.
    event = step(a, coin, frame, q[0], specs[key], rates)
    if a["paused"] or a["locked"]:
        a["pending"] = None
    if event:
        a["events"] = [event] + a["events"][:19]
    a["stamp"] = q[0]


def cycle(store, specs):
    with store.lock:
        plans = {k: v["plan"] for k, v in store.load().items() if "plan" in v}
    if not plans:
        return
    if not specs or time.monotonic() >= specs["expiry"]:
        specs.update(data=feeds.instruments(), expiry=time.monotonic() + 3600)
    recent = []
    unavailable = False
    if any(a["mode"] not in TECH for a in plans.values()):
        try:
            recent = signals()
            unavailable = recent is None
        except Exception:
            unavailable = True
    for region, a in plans.items():
        try:
            if unavailable and a["mode"] not in TECH:
                a["pending"] = None
            advance(a, specs["data"], recent or [])
            a["offline"] = unavailable and a["mode"] not in TECH
        except Exception:
            continue
        with store.lock:
            links = store.load()
            if links.get(region, {}).get("plan", {}).get("revision") == a["revision"]:
                links[region]["plan"] = a
                store.save(links)


def run(store):
    specs = {}
    while True:
        try:
            cycle(store, specs)
        except Exception:
            print("Paper plan update unavailable", flush=True)
        time.sleep(6)
