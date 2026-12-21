"""Completed-day statistics for the registered observed-book studies."""

import itertools
import json
import math
import random
import statistics as st
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from .handoff import RULES, STAGES, approved
from .lifecycle import advance, review

PLAN = json.loads(Path(__file__).with_name("validation_plan.json").read_text())
START = (date.fromisoformat(PLAN["start_utc"]) - date(1970, 1, 1)).days
SCENARIOS = PLAN["scenarios"]
VARIANTS = SCENARIOS[:3]


def sharpe(xs):
    sd = st.stdev(xs) if len(xs) > 1 else 0
    return st.fmean(xs) * math.sqrt(365) / sd if sd else None


def drawdown(xs):
    peak = value = 1
    worst = 0
    for x in xs:
        value *= 1 + x
        peak = max(peak, value)
        worst = min(worst, value / peak - 1)
    return worst


def deflated(xs, trials):
    ratio = sharpe(xs)
    if ratio is None or len(trials) < 2:
        return None
    normal = st.NormalDist()
    n = len(trials)
    hurdle = st.stdev(trials) * (.422784 * normal.inv_cdf(1 - 1/n)
                                + .577216 * normal.inv_cdf(1 - 1/(math.e*n)))
    mean, sd = st.fmean(xs), st.pstdev(xs)
    z = [(x - mean) / sd for x in xs]
    s = ratio / math.sqrt(365)
    var = 1 - s * st.fmean(x**3 for x in z) + (st.fmean(x**4 for x in z) - 1) * s*s / 4
    return normal.cdf((ratio - hurdle) / math.sqrt(365 * var / (len(xs)-1))) if var > 0 else None


def overfit(matrix):
    """Symmetric eight-block cross-validation. Ties cannot improve the test rank."""
    n = len(matrix[0])
    if n < 80 or len(set(map(tuple, matrix))) != len(matrix):
        return None
    def score(xs):
        m, total, square = map(sum, zip(*xs))
        var = square/m - (total/m)**2
        return total/m/math.sqrt(var) if var > 0 else 0

    blocks = []
    for xs in matrix:
        parts = [xs[i*n//8:(i+1)*n//8] for i in range(8)]
        blocks.append([(len(p), sum(p), sum(x*x for x in p)) for p in parts])
    failures = []
    for subset in itertools.combinations(range(8), 4):
        train = [score([b[i] for i in subset]) for b in blocks]
        test = [score([b[i] for i in range(8) if i not in subset]) for b in blocks]
        best = train.index(max(train))
        failures.append(test[best] <= st.median(test))
    return st.fmean(failures)


def survival(xs):
    spec = PLAN["bootstrap"]
    rng = random.Random(spec["seed"])
    passed = 0
    for _ in range(spec["samples"]):
        i = rng.randrange(len(xs))
        value = peak = 1
        for _ in xs:
            value *= 1 + xs[i]
            peak = max(value, peak)
            if value <= .8 * peak:
                break
            i = rng.randrange(len(xs)) if rng.random() < 1 / spec["block"] else (i+1) % len(xs)
        else:
            passed += 1
    return passed / spec["samples"]


def metrics(rows):
    if not rows:
        return dict(days=0, trades=0)
    net = [r["net"] for r in rows]
    ratio = sharpe(net)
    return dict(days=len(net), trades=sum(len(r["closed"]) for r in rows),
                gross=math.prod(1 + r["gross"] for r in rows) - 1,
                net=math.prod(1 + x for x in net) - 1,
                drawdown=-drawdown(net), sharpe=ratio,
                fees=sum(r["fees"] for r in rows), funding=sum(r["funding"] for r in rows),
                t=ratio * math.sqrt(len(rows)/365) if ratio is not None else None)


def evaluate(rule, rows, trial_sharpes, historical=0):
    paths = {k: [r[k] for r in rows] for k in SCENARIOS}
    returns = {k: [r["net"] for r in path] for k, path in paths.items()}
    ratios = {k: sharpe(xs) for k, xs in returns.items()}
    base = paths["base"]
    full = metrics(base)
    split = len(base)*7//10
    development_tail = metrics(base[split:])
    validation = metrics(base[max(split, historical):])
    delayed = ratios["late"]
    verified = bool(rows) and all(r["verified"] for r in rows)
    causal = bool(rows) and all(r["causal"] for r in rows)
    evidence = dict(hypothesis_written=bool(RULES[rule]["hypothesis"]), variants_declared=len(VARIANTS),
                    days=sum(r["verified"] and r["causal"] for r in rows),
                    trades=full["trades"], causal=causal, data_verified=verified,
                    sharpe_delayed=delayed, sharpe_double_costs=ratios["double"],
                    trials_counted=len(trial_sharpes))
    if rows:
        perf = returns["base"]
        profits = {}
        counts = Counter()
        trades = []
        years = {}
        for r, b in zip(rows, base):
            year = (date(1970, 1, 1) + timedelta(days=r["day"])).year
            years[year] = years.get(year, 1) * (1 + b["net"])
            for name, gain in b["closed"]:
                name = name.split("/")[-1]
                counts[name] += 1
                profits[name] = profits.get(name, 0) + gain
                trades.append(gain)
        positive = [x for x in profits.values() if x > 0]
        if rule in ("A", "C"):
            evidence.update(two_profitable_markets=set(profits) == {"BTC", "ETH"} and len(positive) == 2,
                            min_market_closures=min(counts["BTC"], counts["ETH"]))
        if positive:
            evidence["largest_symbol_share"] = max(positive) / sum(positive)
        if len(trades) >= 3:
            evidence["pnl_without_top2"] = sum(trades) - sum(sorted(trades)[-2:])
        if ratios["base"] is not None and delayed is not None:
            evidence["sharpe"] = min(ratios["base"], delayed)
        evidence.update(max_drawdown=min(-full["drawdown"], min(b["worst"] for b in base)),
                        total_net=full["net"], positive_years=st.fmean(v > 1 for v in years.values()),
                        neighbours_positive=st.fmean(metrics(paths[k])["net"] > 0
                                                     for k in VARIANTS[1:]),
                        walk_forward_sharpe=sharpe(perf[max(historical,365):]),
                        deflated_sharpe_probability=deflated(perf, trial_sharpes),
                        overfit_probability=overfit([returns[k] for k in VARIANTS]))
        if len(rows) >= 1095 and full["trades"] >= 30:
            evidence["prob_drawdown_within_limit"] = survival(perf)
    if historical:
        evidence.update(development_days=historical, unseen_days=len(rows)-historical)
        if historical > split or validation.get("net", 0) <= 0:
            evidence["walk_forward_sharpe"] = None
    reviews = {k: review(k, evidence, rule) for k in STAGES}
    stage = "RESEARCH"
    for k in STAGES:
        stage = advance(k, evidence, rule)
        if stage == k:
            break
    if stage == "PAPER" and not approved(evidence, rule):
        stage = "VALIDATION"
    return dict(stage_reached=stage, reviews=reviews, evidence=evidence,
                full=full, development_tail=development_tail, validation=validation,
                scenarios={k: metrics(v) for k, v in paths.items()})
