"""Strategy lifecycle gates.

RESEARCH -> BACKTEST -> VALIDATION -> PAPER -> FORWARD_VALIDATION ->
LIVE_CANDIDATE -> MANUAL_APPROVAL -> LIMITED_LIVE -> MONITORING -> PAUSED / RETIRED

Code can move a strategy at most to LIVE_CANDIDATE. Nothing here approves
real-money trading: `advance` stops before MANUAL_APPROVAL by construction,
and a good backtest alone never passes the forward stages, which need
observed paper days. Thresholds are deliberately conservative defaults for
daily strategies on a small account; a faster class should raise the trade
counts, never lower the evidence.
"""

from __future__ import annotations

import operator
import json
from pathlib import Path
from dataclasses import dataclass

STAGES = (
    "RESEARCH", "BACKTEST", "VALIDATION", "PAPER", "FORWARD_VALIDATION",
    "LIVE_CANDIDATE", "MANUAL_APPROVAL", "LIMITED_LIVE", "MONITORING",
)
LAST_AUTOMATIC = "LIVE_CANDIDATE"
OPS = {">=": operator.ge, "<=": operator.le, ">": operator.gt, "<": operator.lt, "==": operator.eq}


@dataclass(frozen=True)
class Check:
    key: str  # evidence field
    op: str
    limit: float
    why: str


GATES: dict[str, tuple[Check, ...]] = {
    # Leaving RESEARCH: the idea is written down before any result exists.
    "RESEARCH": (
        Check("hypothesis_written", "==", True, "Economic reason and counterparty stated before testing"),
        Check("variants_declared", ">=", 1, "Primary rule and neighbours fixed in advance"),
    ),
    # Leaving BACKTEST: the simulation is technically sound and not obviously dead.
    "BACKTEST": (
        Check("data_verified", "==", True, "Dataset matches its manifest"),
        Check("causal", "==", True, "Past decisions unchanged when later bars are removed"),
        Check("days", ">=", 1095, "At least three years, so more than one market regime"),
        Check("trades", ">=", 30, "Enough closed positions to estimate an expectancy"),
        Check("sharpe", ">=", 0.8, "Net Sharpe, the lower of same-instant and one-day-late fills"),
        Check("max_drawdown", ">", -0.15, "Backtest loss leaves room under the 20% limit"),
        Check("total_net", ">", 0.0, "Positive after fees, spread, impact and funding"),
    ),
    # Leaving VALIDATION: the result is unlikely to be luck, selection or fragility.
    "VALIDATION": (
        Check("deflated_sharpe_probability", ">=", 0.95, "Beats the best Sharpe expected from all recorded variants"),
        Check("overfit_probability", "<=", 0.20, "The in-sample winner rarely lands in the worse half out of sample"),
        Check("neighbours_positive", ">=", 0.75, "A plateau of profitable neighbours, not a spike"),
        Check("sharpe_double_costs", ">", 0.0, "Survives doubled fees, spread and impact"),
        Check("sharpe_delayed", ">", 0.0, "Survives one more bar of delay"),
        Check("walk_forward_sharpe", ">=", 0.5, "Trailing selection keeps working on unseen folds"),
        Check("positive_years", ">=", 0.6, "Not carried by a single year"),
        Check("pnl_without_top2", ">", 0.0, "Profitable without the two best trades"),
        Check("largest_symbol_share", "<=", 0.4, "Not carried by a single market"),
        Check("prob_drawdown_within_limit", ">=", 0.8, "Resampled paths mostly stay inside the 20% limit"),
    ),
    # Leaving PAPER: the paper engine reproduces the backtest on the same days.
    "PAPER": (
        Check("paper_days", ">=", 30, "Thirty complete UTC days before any monthly figure"),
        Check("paper_trades", ">=", 20, "Enough fills to measure execution"),
        Check("data_coverage", ">=", 0.99, "Market data present for 99% of decisions"),
        Check("tracking_error_bps_per_day", "<=", 5.0, "Paper equals a replay of the same days within 5 bp per day"),
        Check("risk_breaches", "==", 0, "No limit was exceeded"),
    ),
    # Leaving FORWARD_VALIDATION: unseen paper results agree with the research.
    "FORWARD_VALIDATION": (
        Check("paper_days", ">=", 90, "Three months of unseen observations"),
        Check("paper_trades", ">=", 60, "Sample size for the forward expectancy"),
        Check("paper_total_net", ">", 0.0, "Positive after observed costs"),
        Check("paper_inside_backtest_band", "==", True, "Forward Sharpe lies inside the 5-95% bootstrap band"),
        Check("paper_max_drawdown", ">", -0.10, "Half of the drawdown budget at most"),
        Check("cost_ratio_observed_to_model", "<=", 1.25, "Observed costs at most 25% above the model"),
        Check("holdout_opened_once", "==", True, "The sealed year was evaluated once, with approval"),
        Check("holdout_sharpe", ">", 0.0, "The sealed year was positive after costs"),
    ),
}

# Not gates but standing limits once a human has approved limited live trading.
LIMITED_LIVE = dict(
    max_capital_usdc=100.0,  # or 20% of the intended allocation, whichever is smaller
    max_loss_share=0.15,  # stop and return to PAUSED
    min_days=30,
    max_gross_exposure=1.0,
)
PAUSE_TRIGGERS = dict(
    strategy_drawdown=-0.10,
    portfolio_drawdown=-0.15,
    rolling_60d_sharpe_below_band=True,
    cost_ratio_observed_to_model=1.5,
    tracking_error_bps_per_day=10.0,
    stale_data_minutes=5,
    consecutive_losing_trades=10,
)


HISTORY_PLAN = json.loads(Path(__file__).with_name("history_plan.json").read_text())


def checks(stage, rule=None):
    if stage != "VALIDATION" or rule not in ("A", "C"):
        return GATES[stage]
    spec = HISTORY_PLAN["concentration"][rule]
    return tuple(Check(c.key, c.op, spec["limit"], c.why)
                 if c.key == "largest_symbol_share" else c for c in GATES[stage]) + (
        Check("two_profitable_markets", "==", True, "BTC and ETH both positive after costs"),
        Check("min_market_closures", ">=", spec["min_closures_each"], "Closed trades on each asset"),
    )


def review(stage: str, evidence: dict, rule=None) -> list[dict]:
    """Evaluate every check of a stage. Missing evidence fails."""
    rows = []
    for check in checks(stage, rule):
        value = evidence.get(check.key)
        passed = value is not None and bool(OPS[check.op](value, check.limit))
        rows.append(dict(check=check.key, value=value, rule=f"{check.op} {check.limit}", passed=passed, why=check.why))
    return rows


def advance(stage: str, evidence: dict, rule=None) -> str:
    """Next stage if every check passes, otherwise the same stage."""
    if stage not in GATES:
        raise PermissionError(f"{stage} can only change by a recorded human decision")
    if not all(row["passed"] for row in review(stage, evidence, rule)):
        return stage
    following = STAGES[STAGES.index(stage) + 1]
    if STAGES.index(following) > STAGES.index(LAST_AUTOMATIC):
        raise PermissionError("Real-money stages need a recorded human decision")
    return following
