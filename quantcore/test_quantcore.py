"""Deterministic regression tests on small fixtures. No network, no market data."""

import json
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from quantcore import data, lifecycle, registry, stats, study
from quantcore.engine import Costs, Limits, causal, run
from quantcore.strategies import CashCarry, CrossMomentum, FundingCarry, Trend, _long_short

FREE = Costs(perp_fee_bps=0, spot_fee_bps=0, spread_bps=0, impact=0, participation=1.0)
DAY = 86_400_000


def panel(close, open_=None, high=None, low=None, funding=None, turnover=1e9, step=0.001, min_qty=0.001, spot=None, names=None, start="2024-01-01"):
    close = np.asarray(close, dtype=float)
    close = close[:, None] if close.ndim == 1 else close
    rows, cols = close.shape
    if open_ is None:
        open_ = np.vstack([close[:1], close[:-1]])
    open_ = np.asarray(open_, dtype=float).reshape(rows, cols)
    high = np.fmax(open_, close) if high is None else np.asarray(high, dtype=float).reshape(rows, cols)
    low = np.fmin(open_, close) if low is None else np.asarray(low, dtype=float).reshape(rows, cols)
    funding = np.zeros((rows, cols)) if funding is None else np.asarray(funding, dtype=float).reshape(rows, cols)
    volume = np.where(np.isfinite(close), turnover, np.nan) * np.ones((rows, cols))
    return data.Panel(
        pd.date_range(start, periods=rows, freq="D"), names or [f"S{i}USDT" for i in range(cols)],
        open_, high, low, close, volume, funding,
        np.full(cols, step), np.full(cols, min_qty), np.full(cols, 5.0),
        np.zeros(cols, dtype=bool) if spot is None else np.asarray(spot, dtype=bool), "fixture",
    )


def always(p, value=1.0):
    return pd.DataFrame(value, index=p.index, columns=p.symbols)


def random_panel(seed=3, rows=420, cols=12, drift=0.0):
    rng = np.random.default_rng(seed)
    steps = rng.normal(drift, 0.03, size=(rows, cols))
    close = 100 * np.exp(np.cumsum(steps, axis=0))
    open_ = np.vstack([close[:1], close[:-1]])
    wiggle = np.abs(rng.normal(0, 0.01, size=(rows, cols)))
    volume = np.exp(rng.normal(18, 1, size=cols)) * np.exp(rng.normal(0, 0.3, size=(rows, cols)))
    out = panel(close, open_, np.fmax(open_, close) * (1 + wiggle), np.fmin(open_, close) * (1 - wiggle), rng.normal(1e-4, 3e-4, size=(rows, cols)))
    out.turnover[:] = volume
    return out


class EngineTest(unittest.TestCase):
    def test_decision_fills_at_next_open_with_fee_and_rejections(self):
        p = panel([100, 100, 110, 110], open_=[100, 100, 100, 110])
        costs = Costs(perp_fee_bps=10, spread_bps=0, impact=0)
        result = run(p, always(p), 1000.0, costs)
        np.testing.assert_allclose(result.daily["equity"], [1000, 999, 1099, 1099])
        self.assertEqual(len(result.fills), 1)
        fill = result.fills.iloc[0]
        self.assertEqual((fill.time, fill.qty, fill.price, fill.fee), (p.index[1], 10.0, 100.0, 1.0))
        self.assertEqual(result.daily["net"].iloc[0], 0.0)
        self.assertEqual(list(result.events["kind"]), ["rejected", "rejected"])

    def test_delay_moves_the_fill_one_more_bar(self):
        p = panel([100, 100, 100, 100])
        self.assertEqual(run(p, always(p), 1000.0, FREE, delay=2).fills.time.iloc[0], p.index[2])
        with self.assertRaises(ValueError):
            run(p, always(p), 1000.0, FREE, delay=0)

    def test_long_pays_and_short_receives_positive_funding(self):
        p = panel([100, 100, 100], funding=[0, 0.001, 0])
        self.assertAlmostEqual(run(p, always(p), 1000.0, FREE).daily["equity"].iloc[1], 999.0)
        self.assertAlmostEqual(run(p, always(p, -1.0), 1000.0, FREE).daily["equity"].iloc[1], 1001.0)
        self.assertAlmostEqual(run(p, always(p), 1000.0, FREE).daily["funding"].sum(), 1.0)

    def test_orders_round_down_to_the_lot_step(self):
        p = panel([30, 30, 30], step=1.0, min_qty=1.0)
        self.assertEqual(run(p, always(p), 100.0, FREE).fills.qty.iloc[0], 3.0)

    def test_small_account_cannot_buy_one_lot(self):
        p = panel([100_000.0] * 3, step=0.001)
        result = run(p, always(p, 0.1), 180.0, FREE)
        self.assertEqual(len(result.fills), 0)
        self.assertIn("rejected", set(result.events["kind"]))

    def test_gross_limit_scales_new_exposure(self):
        p = panel(np.full((3, 2), 100.0))
        result = run(p, always(p, 1.5), 1000.0, FREE, Limits(max_gross=2.0, max_weight=2.0))
        self.assertAlmostEqual(result.daily["gross_exposure"].iloc[1], 2.0, places=3)
        self.assertIn("scaled", set(result.events["kind"]))

    def test_adverse_extreme_liquidates_a_leveraged_book(self):
        p = panel([100, 100, 100], low=[100, 40, 100])
        result = run(p, always(p, 2.0), 1000.0, FREE, Limits(max_gross=2.0, max_weight=2.0))
        self.assertEqual(list(result.daily["equity"]), [1000.0, 0.0, 0.0])
        self.assertIn("liquidated", set(result.events["kind"]))
        self.assertEqual(result.daily["net"].iloc[1], -1.0)

    def test_ended_contract_is_closed_at_the_last_price(self):
        p = panel([100, 100, 100, np.nan, np.nan])
        result = run(p, always(p), 1000.0, FREE)
        self.assertEqual(list(result.daily["positions"]), [0, 1, 1, 0, 0])
        self.assertEqual(result.fills.reason.iloc[-1], "ended")
        self.assertAlmostEqual(result.daily["equity"].iloc[-1], 1000.0)

    def test_drawdown_stop_flattens_and_waits(self):
        p = panel(100 * 0.95 ** np.arange(12))
        result = run(p, always(p), 1000.0, FREE, Limits(drawdown_stop=0.10, cooldown=3))
        self.assertEqual(list(result.daily["positions"]), [0, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 0])
        self.assertEqual(list(result.events["kind"]).count("halt"), 2)

    def test_flip_at_the_gross_limit_still_closes_and_halt_retries(self):
        p = panel(np.full((4, 2), 100.0))
        weights = pd.DataFrame([[0.5, 1.5], [-1.0, 1.5], [-1.0, 1.5], [-1.0, 1.5]], index=p.index, columns=p.symbols)
        result = run(p, weights, 1000.0, FREE, Limits(max_gross=2.0, max_weight=2.0))
        self.assertAlmostEqual(result.fills[result.fills.time == p.index[2]].qty.iloc[0], -10.0)
        q = panel([100, 100, 80, 80, 80, 80, 80], turnover=50_000.0)
        held = run(q, always(q), 1000.0, Costs(0, 0, 0, 0, 0.01), Limits(drawdown_stop=0.10, cooldown=4))
        self.assertEqual(held.daily["positions"].iloc[-1], 0)

    def test_gross_return_keeps_funding(self):
        p = panel([100, 100, 100], funding=[0, 0.001, 0])
        d = run(p, always(p, -1.0), 1000.0, FREE).daily
        self.assertAlmostEqual(d["gross"].iloc[1], 0.001)

    def test_spot_cannot_be_short_and_missing_funding_is_an_error(self):
        p = panel([100, 100, 100], spot=[True])
        with self.assertRaises(ValueError):
            run(p, always(p, -1.0), 1000.0, FREE)
        q = panel([100, 100, 100], funding=[0, np.nan, 0])
        with self.assertRaises(ValueError):
            run(q, always(q), 1000.0, FREE)

    def test_ledger_identity_and_cost_direction(self):
        p = random_panel()
        rng = np.random.default_rng(1)
        weights = pd.DataFrame(rng.uniform(-0.2, 0.2, size=p.close.shape), index=p.index, columns=p.symbols)
        result = run(p, weights, 500.0, Costs())
        d = result.daily
        self.assertAlmostEqual(d["equity"].iloc[-1] - 500.0, (d["price"] - d["fee"] - d["slip"] - d["funding"]).sum(), places=6)
        self.assertTrue((d["fee"] >= 0).all() and (d["slip"] >= 0).all())
        dearer = run(p, weights, 500.0, Costs().scaled(2)).daily
        self.assertLess(dearer["equity"].iloc[-1], d["equity"].iloc[-1])
        np.testing.assert_allclose(np.cumprod(1 + d["net"]) * 500.0, d["equity"], rtol=1e-9)

    def test_past_ledger_ignores_future_prices(self):
        p = random_panel()
        weights = Trend(top=5).weights(p)
        changed = random_panel()
        for name in ("open", "high", "low", "close"):
            getattr(changed, name)[300:] *= 3.0
        before = run(p, weights, 500.0).daily.iloc[:300]
        after = run(changed, weights, 500.0).daily.iloc[:300]
        pd.testing.assert_frame_equal(before, after)


@dataclass(frozen=True)
class Leaky:
    def weights(self, p):
        return np.sign(p.frame("close").shift(-1) / p.frame("close") - 1).fillna(0.0)


class StrategyTest(unittest.TestCase):
    def setUp(self):
        base = random_panel(cols=13)
        base.symbols[0], base.symbols[1], base.symbols[12] = "BTCUSDT", "ETHUSDT", "BTCUSDT.S"
        base.spot[12] = True
        base.funding[:, 12] = 0.0
        for name in ("open", "high", "low", "close"):
            getattr(base, name)[:, 12] = getattr(base, name)[:, 0]
        self.panel = base

    def test_every_rule_is_causal(self):
        for rule in (Trend(top=5), Trend(top=5, short=False, every=7), CrossMomentum(top=10), FundingCarry(top=10), CashCarry(bases=("BTC",))):
            causal(rule, self.panel)

    def test_a_rule_that_reads_tomorrow_is_caught(self):
        with self.assertRaises(AssertionError):
            causal(Leaky(), self.panel)

    def test_universe_needs_age_and_excludes_spot(self):
        young = self.panel.select()
        young.close[:300, 3] = np.nan
        member = young.universe(top=5, history=120)
        self.assertFalse(member.iloc[:449, 3].any() if len(member) > 449 else member.iloc[:, 3].iloc[:419].any())
        self.assertFalse(member["BTCUSDT.S"].any())
        self.assertLessEqual(int(member.sum(axis=1).max()), 5)
        self.assertEqual(int(member.iloc[:119].sum().sum()), 0)

    def test_books_are_neutral_and_long_only_has_no_shorts(self):
        cross = CrossMomentum(top=10).weights(self.panel)
        self.assertLess(abs(cross.sum(axis=1)).max(), 1e-9 + 2.0)
        raw = _long_short(self.panel.frame("close").iloc[200:], 0.2)
        np.testing.assert_allclose(raw.sum(axis=1), 0.0, atol=1e-12)
        np.testing.assert_allclose(raw.abs().sum(axis=1), 1.0)
        self.assertGreaterEqual(Trend(top=5, short=False).weights(self.panel).min().min(), 0.0)

    def test_volatility_target_is_met_before_the_cap(self):
        weights = Trend(top=5, target=0.10).weights(self.panel)
        returns = self.panel.frame("close").pct_change()
        i = 300
        cov = returns.iloc[i - 59 : i + 1].cov() * 365
        risk = float(np.sqrt(weights.iloc[i] @ cov @ weights.iloc[i]))
        self.assertTrue(abs(risk - 0.10) < 1e-6 or abs(weights.iloc[i].abs().sum() - 2.0) < 1e-6)

    def test_cash_and_carry_is_hedged_and_uses_hysteresis(self):
        p = self.panel
        p.funding[:, 0] = 0.0
        p.funding[100:200, 0] = 0.001
        p.funding[200:260, 0] = 0.0001
        weights = CashCarry(bases=("BTC",), window=14, enter=0.10, leave=0.0).weights(p)
        state = weights.ffill()
        np.testing.assert_allclose(state["BTCUSDT"] + state["BTCUSDT.S"], 0.0)
        self.assertEqual(state["BTCUSDT.S"].iloc[99], 0.0)
        self.assertEqual(state["BTCUSDT.S"].iloc[150], 0.5)
        self.assertEqual(state["BTCUSDT.S"].iloc[259], 0.5)
        self.assertLess(int(weights.notna().all(axis=1).sum()), 6)
        rule = CashCarry(bases=("BTC",), window=14, enter=0.10, leave=0.0)
        p.step[0] = 1.0  # a coarse perpetual lot must not unhedge the pair
        result = run(p, weights, 500.0, FREE, pairs=rule.pairs)
        self.assertLess(abs(result.daily["net_exposure"]).max(), 1e-9)
        self.assertLess(result.daily["funding"].sum(), 0.0)

    def test_trend_is_not_brilliant_on_noise(self):
        ratios = [stats.sharpe(run(random_panel(seed, rows=900), Trend(top=5).weights(random_panel(seed, rows=900)), 500.0).net) for seed in (1, 2, 3, 4)]
        self.assertLess(np.mean(ratios), 0.5)


class StatsTest(unittest.TestCase):
    def test_drawdown_depth_and_duration(self):
        depth, days = stats.drawdown([1.0, 1.2, 0.9, 1.0, 1.3, 1.25])
        self.assertAlmostEqual(depth, -0.25)
        self.assertEqual(days, 2)

    def test_sharpe_error_matches_the_normal_case(self):
        r = np.random.default_rng(0).normal(0.001, 0.02, 4000)
        s = stats.sharpe(r) / np.sqrt(365)
        self.assertAlmostEqual(stats.sharpe_error(r) / np.sqrt(365), np.sqrt((1 + s * s / 2) / 3999), places=3)
        self.assertGreater(stats.probabilistic_sharpe(r), 0.5)

    def test_more_trials_raise_the_hurdle(self):
        r = np.random.default_rng(0).normal(0.001, 0.02, 1500)
        few = stats.deflated_sharpe(r, [0.1, 0.5, 0.9])
        many = stats.deflated_sharpe(r, list(np.linspace(0.1, 0.9, 40)))
        self.assertGreater(many["hurdle"], few["hurdle"])
        self.assertLess(many["probability"], stats.probabilistic_sharpe(r))

    def test_overfitting_probability_separates_noise_from_a_real_edge(self):
        rng = np.random.default_rng(5)
        noise = pd.DataFrame(rng.normal(0, 0.01, size=(1600, 12)))
        self.assertGreater(stats.overfit_probability(noise)["probability"], 0.3)
        edge = noise.copy()
        edge[0] += 0.004
        self.assertLess(stats.overfit_probability(edge)["probability"], 0.05)

    def test_bootstrap_is_reproducible_and_ordered(self):
        r = np.random.default_rng(2).normal(0.0005, 0.01, 800)
        one, two = stats.bootstrap(r, samples=200), stats.bootstrap(r, samples=200)
        self.assertEqual(one, two)
        self.assertLessEqual(one["sharpe"][0], one["sharpe"][2])
        self.assertLessEqual(one["prob_target_and_limit"], one["prob_target_monthly"])

    def test_walk_forward_only_scores_unseen_windows(self):
        idx = pd.date_range("2022-01-01", periods=800, freq="D")
        matrix = pd.DataFrame({"a": 0.001, "b": -0.001}, index=idx)
        matrix.loc[idx[:400], "a"] += np.tile([0.002, -0.002], 200)
        matrix.loc[idx[:400], "b"] += np.tile([0.002, -0.002], 200)
        folds = stats.walk_forward(matrix, train=365, test=90)
        self.assertTrue((folds["pick"] == "a").all())
        self.assertEqual(folds.attrs["returns"].index[0], idx[365])

    def test_summary_withholds_the_monthly_figure_under_thirty_days(self):
        p = random_panel(rows=200)
        weights = pd.DataFrame(0.1, index=p.index, columns=p.symbols)
        result = run(p, weights, 500.0)
        self.assertIsNone(stats.summary(result.daily.iloc[:29], result.episodes, 500.0)["monthly_geometric"])
        full = stats.summary(result.daily, result.episodes, 500.0)
        self.assertIsNotNone(full["monthly_geometric"])
        self.assertLess(full["total_net"], full["total_gross"] + abs(full["funding_paid"]) + 1e-9)


class DataTest(unittest.TestCase):
    def snapshot(self, folder):
        root = Path(folder)
        (root / "kline_D").mkdir()
        (root / "funding").mkdir()
        t0 = int(pd.Timestamp("2024-01-01").value // 10**6)
        rows = [f"{t0 + i * DAY},100,101,99,100,10,1000" for i in range(4) if i != 2]
        (root / "kline_D" / "AAAUSDT.csv").write_text("ts,open,high,low,close,volume,turnover\n" + "\n".join(rows) + "\n")
        rates = [(t0, "0.5"), (t0 + DAY // 3, "0.001"), (t0 + 2 * DAY // 3, "0.002"), (t0 + DAY, "0.004")]
        (root / "funding" / "AAAUSDT.csv").write_text("ts,rate\n" + "\n".join(f"{t},{r}" for t, r in rates) + "\n")
        spec = dict(symbol="AAAUSDT", lotSizeFilter=dict(qtyStep="0.1", minOrderQty="0.1", minNotionalValue="5"))
        (root / "specs.json").write_text(json.dumps([spec]))
        data.write_manifest(root, "2024-01-05")
        return root

    def test_midnight_funding_belongs_to_the_bar_that_ended(self):
        with tempfile.TemporaryDirectory() as folder:
            p = data.load(self.snapshot(folder))
            self.assertAlmostEqual(p.funding[0, 0], 0.007)
            self.assertEqual(p.funding[1, 0], 0.0)
            self.assertEqual((p.step[0], p.min_qty[0]), (0.1, 0.1))
            report = data.validate(p)["AAAUSDT"]
            self.assertEqual((report["bars"], report["gaps"], report["bad_ohlc"]), (3, 1, 0))

    def test_changed_file_fails_verification(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.snapshot(folder)
            self.assertEqual(len(data.verify(root)), 64)
            with (root / "funding" / "AAAUSDT.csv").open("a") as handle:
                handle.write("1,0.1\n")
            with self.assertRaises(ValueError):
                data.verify(root)


class GovernanceTest(unittest.TestCase):
    def test_holdout_is_sealed_until_a_reason_is_recorded(self):
        p = panel(np.full(40, 100.0), start="2025-12-01")
        self.assertEqual(registry.sealed(p).index[-1], registry.HOLDOUT - pd.Timedelta(days=1))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "registry.jsonl"
            with self.assertRaises(ValueError):
                registry.sealed(p, "curious", path)
            opened = registry.sealed(p, "Single approved evaluation of the trend rule", path)
            self.assertEqual(len(opened.index), 40)
            self.assertEqual(registry.read(path)[0]["event"], "unseal")

    def test_registry_keeps_one_line_per_variant(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "registry.jsonl"
            entry = dict(event="variant", family="trend", role="base", strategy=registry.describe(Trend()), metrics=dict(sharpe=1.0))
            self.assertEqual(registry.append(entry, path), registry.append({**entry, "metrics": dict(sharpe=2.0)}, path))
            registry.append({**entry, "strategy": registry.describe(Trend(top=5))}, path)
            self.assertEqual(len(registry.trials("trend", path)), 2)
            self.assertEqual(len(registry.code_hash()), 64)

    def test_code_never_reaches_real_money_stages(self):
        passing = {c.key: (True if c.op == "==" and c.limit is True else c.limit + (1 if c.op in (">", ">=") else -1 if c.op in ("<", "<=") else 0)) for stage in lifecycle.GATES.values() for c in stage}
        self.assertEqual(lifecycle.advance("VALIDATION", passing), "PAPER")
        self.assertEqual(lifecycle.advance("FORWARD_VALIDATION", passing), "LIVE_CANDIDATE")
        for stage in ("LIVE_CANDIDATE", "MANUAL_APPROVAL", "LIMITED_LIVE"):
            with self.assertRaises(PermissionError):
                lifecycle.advance(stage, passing)
        self.assertEqual(lifecycle.advance("BACKTEST", {**passing, "sharpe": 0.1}), "BACKTEST")
        self.assertEqual(lifecycle.advance("BACKTEST", {}), "BACKTEST")

    def test_study_records_every_variant_and_stops_at_a_failed_gate(self):
        p = random_panel(rows=1500, cols=13)
        p.symbols[0], p.symbols[1], p.symbols[12] = "BTCUSDT", "ETHUSDT", "BTCUSDT.S"
        p.index = pd.date_range("2021-01-01", periods=1500, freq="D") - pd.Timedelta(days=200)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "registry.jsonl"
            report = study.study(p, "trend", 500.0, Path(folder), path, log=lambda *_: None)
            self.assertEqual(len(registry.trials("trend", path)), len(study.FAMILIES["trend"]))
            self.assertEqual(len(registry.read(path)), len(study.FAMILIES["trend"]) + len(study.STRESS) + 1)
            self.assertIn(report["stage_reached"], ("RESEARCH", "BACKTEST"))
            self.assertTrue((Path(folder) / "trend.json").exists())
            again = study.study(p, "trend", 500.0, None, path, log=lambda *_: None)
            self.assertEqual(report["metrics"], again["metrics"])
            self.assertEqual(len(registry.read(path)), len(study.FAMILIES["trend"]) + len(study.STRESS) + 1)


if __name__ == "__main__":
    unittest.main()
