"""Private, prospective paper diagnostics. No enrollment or promotion path."""

import argparse
import json
import time
import threading
from contextlib import closing
from pathlib import Path

from . import oi_paper
from .development_sources import atomic
from .history import DAY, digest, reader
from .study_observed import events, observations, release, settled, streams, wallet_replay
from .study_review import METHOD, load, markets
from .study_trend import replay
from .study_wallet import edge
from .study_warmup import seed
from .backfill import WALLET
from .workload import deployment

LAB = Path("/lab")
PLAN = (("Bybit/500", "A", "flat"), ("Bybit/500", "A", "near"),
        ("Bybit/500", "A", "flat-12h"), ("Bybit/500", "A", "near-12h"),
        ("Hyperliquid/180", "B", "consensus-240"), ("Hyperliquid/500", "B", "consensus-240"))
PLAN += tuple(("Bybit/500", "A", name+"-12h") for name in oi_paper.CANDIDATES)
VERSION = digest(METHOD, PLAN, *[Path(__file__).with_name(f + ".py").read_text(encoding="utf-8")
                                for f in ("paper_trials", "oi_paper", "execution", "primary")])
EMPTY = dict(stamp=0, rates={})
HALF = DAY // 2


def initialize(now):
    start = (now // DAY + 1) * DAY
    return dict(version=VERSION, registered=now, cursor=start, start=start, closes={}, halves={}, payments={},
                accounts={a + "/" + v: dict(states={}, days=[]) for a, _, v in PLAN},
                counts={}, continuous=True)


def process(account, rule, variant, day, prices, ticks, states, screen, packet=None, noon=False):
    allowed = set(streams(account, rule))

    def apply(batch):
        if variant in oi_paper.CANDIDATES:
            return oi_paper.replay(account, variant, day, prices, batch, states, packet, noon)
        if rule == "A":
            return replay(account, day, prices, batch, states, (variant,))
        return wallet_replay(account, day, screen, batch, states, (variant,))

    # Capture opening equity before any midnight settlement or late payment.
    states = apply([])["states"]
    batch = []
    for t, kind, stream, value in ticks:
        if stream not in allowed or (kind == 3 and rule != "B"):
            continue
        if kind >= 2:
            batch.append((t, kind, stream, value))
            continue
        if batch:
            states = apply(batch)["states"]
            batch = []
        if kind == 0:
            settled(states, rule, stream, t, None)
        else:
            release(account, rule, states, stream, *value)
    return apply(batch)


def record_close(state, t, stream, book):
    if stream not in ("Bybit/BTC", "Bybit/ETH") or t < WALLET*DAY:
        return
    if HALF - t % HALF <= 30000:
        mid = sum(float(level[0][0]) for level in book["levels"]) / 2
        state["halves"].setdefault(stream, {})[str(t//HALF)] = mid
        if DAY - t % DAY <= 30000:
            state["closes"].setdefault(stream, {})[str(t//DAY)] = mid


def half_prices(state, lo):
    # Map the 181 completed candles onto target's relative indices. Ledger time
    # stays in real milliseconds and opening balances reset only at midnight.
    result = {}
    for stream in ("Bybit/BTC", "Bybit/ETH"):
        bars = {lo//DAY + int(k) - lo//HALF: [0,0,0,x,1]
                for k,x in state["halves"].get(stream, {}).items()
                if lo//HALF-181 <= int(k) < lo//HALF}
        result[stream] = (bars, {})
    return result


def advance(state, hi, ticks, screen):
    lo = state["cursor"]
    day = lo // DAY
    end = (day + 1) * DAY
    if not lo < hi <= end or any(not lo <= t < hi for t, *_ in ticks):
        raise ValueError("invalid trial window")
    noon = day*DAY + HALF
    if lo < noon < hi:
        advance(state, noon, [x for x in ticks if x[0] < noon], screen)
        advance(state, hi, [x for x in ticks if x[0] >= noon], None)
        return
    if lo % DAY == 0:
        # Freeze the released cost sample once per UTC day, including after restarts.
        state["screen"] = {d: row for d, row in screen.items() if int(d) < day}
        state["screen_stamp"] = state.get("sample_stamp")
    daily = markets(state, EMPTY, day)
    halves = half_prices(state, lo)
    counts = state["counts"]
    for t, kind, stream, value in ticks:
        if kind == 2:
            counts[stream] = counts.get(stream, 0) + 1
            record_close(state, t, stream, value)
    for account, rule, name in PLAN:
        obj = state["accounts"][account + "/" + name]
        variant = name.removesuffix("-12h")
        intraday = name != variant
        prices = halves if intraday else daily
        if intraday and lo == noon:
            obj["morning_ready"] = obj["current"]["ready"]
            obj["states"][variant]["opening"]["decided"] = []
        packet = state.get("conditions")
        if packet and packet["day"] != day:
            packet = None
        item = process(account, rule, variant, day, prices, ticks, obj["states"], state["screen"],
                       packet, lo >= noon)
        obj["states"] = item["states"]
        data = obj["states"][variant]
        ledger = data["ledger"]
        coverage = min(counts.get(s, 0) / 8640 for s in streams(account, rule))
        row = dict(item["results"][variant], day=day, equity=ledger["equity"],
                   positions=len(ledger["positions"]), pending=len(data["pending"]),
                   funding_due=len(data.get("due", [])), coverage=coverage,
                   continuous=state["continuous"])
        if rule == "B":
            row["prior_edge"] = edge(state["screen"], account, "consensus", 240, day)
            row["screen_stamp"] = state["screen_stamp"]
        else:
            row["interval_hours"] = 12 if intraday else 24
            if intraday and lo >= noon:
                row["ready"] &= obj["morning_ready"]
            row["closes_available"] = {s: sum(d in prices[s][0] for d in range(day-181, day))
                                       for s in streams(account, rule)}
        if hi == end:
            obj["days"].append(row)
            obj.pop("current", None)
        else:
            obj["current"] = row
    if hi == end:
        state.update(counts={}, continuous=True)
        for bars in state["halves"].values():
            for k in list(bars):
                if int(k) < hi//HALF-181:
                    del bars[k]
        for bars in state["closes"].values():
            for d in list(bars):
                if int(d) < day - 185:
                    del bars[d]
    state["cursor"] = hi


def snapshot(state, packet, cutoff):
    if state.get("sample_stamp", -1) < packet["stamp"] <= cutoff:
        state["sample_stamp"] = packet["stamp"]
        state["sample"] = {d: dict(outcomes={k: x for k, x in row["outcomes"].items()
                                            if k.endswith("/consensus-240")})
                           for d, row in packet["days"].items()}
        return True
    return False


def cycle(path, now):
    if not path.exists():
        atomic(path, initialize(now))
    state = load(path)
    if state["version"] != VERSION:
        raise ValueError("different experiment")
    lo = state["cursor"]
    hi = min(now - 2500, (lo // DAY + 1) * DAY, lo + 300000)
    changed = False
    if (LAB / "B-screen.json").exists():
        changed = snapshot(state, load(LAB / "B-screen.json"), min(lo, now))
    warmup = load(LAB / "warmup.json") if (LAB / "warmup.json").exists() else None
    if warmup and warmup["stamp"] <= min(lo, now) and warmup["stamp"] != state.get("warmup_stamp"):
        seed(state, warmup, EMPTY)
        state["warmup_stamp"] = warmup["stamp"]
        changed = True
    if hi <= lo:
        if changed:
            atomic(path, state)
        return
    if now - lo > 30000:
        state["continuous"] = False
    with closing(reader("/history/history.sqlite")) as h, closing(reader("/research/research.sqlite")) as r:
        if lo == state["start"]:
            for boundary in range(lo-180*HALF, lo+1, HALF):
                if boundary > WALLET*DAY:
                    for t, _, stream, book in observations(h, boundary-30000, boundary):
                        record_close(state, t, stream, book)
        ticks = events(h, r, lo, hi, LAB)
    condition_path = path.parent / f"conditions-{lo//DAY}.json"
    if oi_paper.CANDIDATES and condition_path.exists():
        packet = load(condition_path)
        if packet["day"] == lo//DAY and packet["known"] < hi:
            state["conditions"] = packet
    advance(state, hi, ticks, state.get("sample", {}))
    atomic(path, state)


def manifest(revision, image):
    return deployment("paper-trials", "quantcore.paper_trials", revision, image, [
        ("lab", "/srv/quant/live/study-lab", "/lab", True),
        ("history", "/srv/quant/live/paper-history", "/history", True),
        ("research", "/srv/quant/live/paper-rules", "/research", True),
        ("state", "/srv/quant/live/paper-trials", "/data", False)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", nargs=2)
    args = parser.parse_args()
    if args.manifest:
        print(json.dumps(manifest(*args.manifest)))
    else:
        if oi_paper.CANDIDATES:
            threading.Thread(target=oi_paper.refresh, args=(Path("/data"),), daemon=True).start()
        while True:
            try:
                cycle(Path("/data/trials.json"), time.time_ns() // 1000000)
                Path("/tmp/heartbeat").touch()
            except Exception as exc:
                print("trial unavailable", type(exc).__name__, flush=True)
            time.sleep(3)
