"""Source-specific forward paper controls and cost attribution."""

from decimal import Decimal as D
from collections import deque
import statistics

DAY = 86400000
SELECTED = "Wallet-Auswahl"


class Budget:
    """One reader. Reserve a short burst for new fills within a rolling ceiling."""

    def __init__(self):
        self.sent = deque()
        self.tokens = 5.0
        self.last = None

    def delay(self, now):
        while self.sent and self.sent[0] <= now - 60:
            self.sent.popleft()
        if self.last is not None:
            self.tokens = min(5.0, self.tokens + (now - self.last) * 1.5)
        self.last = now
        if len(self.sent) >= 90:
            return self.sent[0] + 60 - now
        if self.tokens < 1:
            return (1 - self.tokens) / 1.5
        self.tokens -= 1
        self.sent.append(now)
        return 0.0


def timing(samples):
    if not samples:
        return {}
    return {
        key: dict(
            median=statistics.median(values),
            p95=sorted(values)[(95 * len(values) - 1) // 100],
            under=sum(v < 2000 for v in values),
            n=len(values),
        )
        for key in ("receive", "verify", "total", "execution")
        if (values := [s[key] for s in samples if key in s])
    }


def start(state, now, ledger):
    if "analysis" in state:
        return
    state["analysis"] = dict(
        start=now,
        baseline=timing([dict(total=v) for v in state["delays"]]),
        samples=[],
        shadows={},
        selected=[],
        resumes=0,
    )
    for a in state["accounts"]:
        if a["label"] == "Direct Copy":
            state["analysis"]["selected"].append(new(a, SELECTED, now, ledger))


def start_comparison(data, now, ledger):
    if "p54" in data:
        return
    accounts = []
    for template in data["selected"]:
        for arm in ("control", "cost", "hold"):
            account = new(template, "P54 " + arm, now, ledger)
            account.update(
                arm=arm,
                deferredCount=0,
                totals=dict(gross=0, net=0, fees=0, funding=0, spread=0),
            )
            accounts.append(account)
    data["p54"] = dict(start=now, accounts=accounts)


def defer_reduction(a, kind, now):
    pos = a["position"]
    if a.get("arm") != "hold" or kind != "Weniger" or not pos or "exit" in pos:
        return False
    deadline = pos["start"] + 60000
    if now >= deadline:
        return False
    if "reduceAt" not in pos:
        pos["reduceAt"] = deadline
        a["deferredCount"] += 1
    return True


def comparison(a):
    return dict(
        arm=a["arm"],
        closed=a["closed"],
        active=bool(a["position"]),
        equityNet=float(a["equity"]) - a["capital"],
        dd=float(a["maxDD"]),
        filtered=a["rejects"].get("Kosten", 0),
        deferred=a["deferredCount"],
        **a["totals"],
    )


def new(a, label, now, ledger):
    b = ledger(a["portfolio"].split("-")[0], a["capital"], "Wallet")
    b.update(
        label=label,
        portfolio=a["portfolio"],
        trial=True,
        started=now,
        budget=16,
        limit=12,
        topTwo=[],
        profiles={},
        rejects={},
        analysis=True,
    )
    return b


def expand(state, event, ledger):
    data = state["analysis"]
    if event["kind"] not in ("Mehr", "Neu", "Wechsel"):
        return
    if event["alias"] not in data["shadows"]:
        data["shadows"][event["alias"]] = [
            new(a, "Einzelwallet", event["checked"], ledger) for a in data["selected"]
        ]


def opened(a, pos):
    a["atEntry"] = dict(
        fees=a["fees"],
        funding=a["funding"],
        spread=a["spread"],
        entry=a["source"]["kind"],
    )
    a["entryCost"] = float(
        abs(D(pos["qty"])) * D(pos["price"]) * D(str(a["rate"])) / 10000
    )


def closed(a, pos, stamp, frame):
    start = a.pop("atEntry", None)
    if not start:
        return None
    qty = D(pos["qty"])
    value = float(abs(qty) * D(pos["price"]))
    fees = a["entryCost"] + float(D(a["fees"]) - D(start["fees"]))
    funding = float(D(a["funding"]) - D(start["funding"]))
    spread = a["entrySpread"] + a["spread"] - start["spread"]
    net = float(D(a["cash"]) - D(a["base"]))
    cost = fees + funding + spread
    # Compare observed midpoint movement with all costs paid on this round trip.
    result = dict(
        time=stamp,
        entry=start["entry"],
        exit=a.pop("exitReason", "Risiko / Zeit"),
        alias=pos["alias"],
        coin=pos["coin"],
        net=net,
        gross=net + cost,
        fees=fees,
        spread=spread,
        funding=funding,
        threshold=10000 * cost / value,
        held=stamp - a["opened"],
        delay=a["delay"],
        waiting=a.get("waiting"),
    )
    if a.get("arm"):
        for key in a["totals"]:
            a["totals"][key] += result[key]
        result["signal"] = a["source"]["stamp"]
    a["rounds"] = (a.get("rounds", []) + [result])[-200:]
    return result


def rank(data, portfolio, groups, now):
    rows = []
    for alias, accounts in data["shadows"].items():
        a = next(x for x in accounts if x["portfolio"] == portfolio)
        rounds = a.get("rounds", [])
        # Freeze the selection inputs at the preceding UTC close.
        history = [t for t in rounds if t["time"] // DAY < now // DAY]
        gains = [t["net"] for t in history]
        split = len(gains) * 2 // 3
        net = sum(gains)
        robust = net - sum(sorted([g for g in gains if g > 0], reverse=True)[:2])
        hold = sum(gains[split:])
        fees = sum(t["fees"] for t in history)
        reasons = []
        if len(gains) < 10:
            reasons.append("10 Abschlüsse")
        if len({t["time"] // DAY for t in history}) < 3:
            reasons.append("3 UTC-Tage")
        if robust <= 0:
            reasons.append("Top 2")
        if hold <= 0 or sum(gains[:split]) <= 0:
            reasons.append("Teilzeiträume")
        if fees >= net:
            reasons.append("Gebühren")
        if a["locked"] or a["exposed"] or float(a["maxDD"]) >= 0.12:
            reasons.append("Risiko / Lücke")
        current = sum(t["net"] for t in rounds)
        rows.append(
            dict(
                alias=alias,
                group=groups.get(alias, alias),
                closed=len(rounds),
                net=current,
                openNet=float(a["equity"]) - a["capital"],
                maxDD=float(a["maxDD"]),
                adjusted=robust,
                hold=hold,
                reason=reasons,
                eligible=False,
                fee=sum(t["fees"] for t in rounds),
                basis=len(history),
                short=sum(t["held"] < 60000 for t in rounds),
                missed=a["missed"],
            )
        )
    chosen = set()
    for row in sorted(rows, key=lambda x: (-x["adjusted"], x["alias"])):
        if row["reason"]:
            continue
        if row["group"] in chosen:
            row["reason"].append("Gruppe")
        elif len(chosen) >= 5:
            row["reason"].append("Rang")
        else:
            row["eligible"] = True
            chosen.add(row["group"])
    return sorted(rows, key=lambda x: (not x["eligible"], -x["net"]))


def summary(state, groups, now):
    data = state["analysis"]
    ports = {}
    for a in data["selected"]:
        p = a["portfolio"]
        rows = rank(data, p, groups, now)
        trades = [
            t
            for batch in data["shadows"].values()
            for b in batch
            if b["portfolio"] == p
            for t in b.get("rounds", [])
        ]
        groupsBy = {}
        for t in trades:
            for label in ("Einstieg · " + t["entry"], "Ausstieg · " + t["exit"]):
                groupsBy.setdefault(label, []).append(t)
        costs = []
        for label, items in groupsBy.items():
            samples = [t["waiting"] for t in items if t["waiting"] is not None]
            costs.append(
                dict(
                    label=label,
                    n=len(items),
                    **{
                        k: sum(t[k] for t in items)
                        for k in ("gross", "fees", "spread", "funding", "net")
                    },
                    threshold=statistics.median(t["threshold"] for t in items),
                    waiting=sum(samples) if samples else None,
                    coverage=len(samples),
                )
            )
        ports[p] = dict(
            comparison=[
                comparison(b)
                for b in data.get("p54", {}).get("accounts", [])
                if b["portfolio"] == p
            ],
            rows=rows,
            costs=costs,
            selected=[x["alias"] for x in rows if x["eligible"]],
            net=float(a["equity"]) - a["capital"],
            closed=a["closed"],
            active=bool(a["position"]),
        )
    return dict(
        comparisonStart=data.get("p54", {}).get("start"),
        start=data["start"],
        before=data["baseline"],
        after=timing(data["samples"]),
        portfolios=ports,
        resumes=data["resumes"],
    )
