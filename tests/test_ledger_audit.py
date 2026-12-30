"""Hand-sized, offline checks for the post-trade ledger and its paired inputs."""

import hashlib
import unittest

import numpy as np
import pandas as pd

from src.ledger_audit import LedgerAudit, signal_digest


class LedgerTest(unittest.TestCase):
    def setUp(self):
        # Short 1,000 shares and buy 200 on Friday. Cover on Monday and
        # liquidate Tuesday. The two stocks have different quoted spreads.
        dates = pd.to_datetime(["2024-01-04", "2024-01-05", "2024-01-08", "2024-01-09"])
        prices = pd.DataFrame(
            {"A": [10, 10, 11, 11], "B": [20, 20, 30, 9]}, index=dates
        )
        spreads = pd.DataFrame({"B": 0.02, "A": 0.01}, index=dates)
        rf = pd.Series([0, 0.001, 0.002, 0.003], index=dates)
        self.audit = LedgerAudit(prices, spreads, rf, dates[1:])
        self.q = pd.DataFrame({"A": [-1000, 0, 0], "B": [200, 200, 0]}, index=dates[1:])
        fri = 1_000_000 + 9_950 - 4_040
        mon = fri * 1.001**3 - 10_000 * ((1.001 + 0.05 / 360) ** 3 - 1) - 11_055
        tue = mon * 1.002 + 1_782
        nav = np.array([fri - 6000, mon + 6000, tue])
        ret = np.array([nav[1] / nav[0] - 1, nav[2] / nav[1] - 1])
        turnover = [0, 5500 / nav[1], 900 / nav[2]]
        self.daily = pd.DataFrame(
            {
                "nav": nav,
                "cash": [fri, mon, tue],
                "returns": [np.nan, *ret],
                "leverage": [14000 / nav[0], 6000 / nav[1], 0],
                "turnover": turnover,
                "rf": rf.iloc[1:],
            },
            index=dates[1:],
        )
        annual = 3 * 365.25 / 4
        excess = ret - [0.002, 0.003]
        self.meta = {
            "strategy": "none",
            "n": 3,
            "first": "2024-01-05",
            "last": "2024-01-09",
            "Return": 100 * annual * ret.mean(),
            "Volatility": 100 * np.sqrt(annual) * ret.std(ddof=1),
            "Sharpe": np.sqrt(annual) * excess.mean() / excess.std(ddof=1),
            "Turnover": sum(turnover) * annual / 3,
            "Leverage": 14000 / nav[0],
            "Drawdown": -100 * ret[1],
        }

    def check(self):
        return self.audit.check(self.q, self.daily, self.meta, "none")

    def test_short_accrual_over_weekend_and_initial_spread(self):
        a = self.check()
        np.testing.assert_allclose(a.cost, [90, 55, 18])
        self.assertAlmostEqual(a.borrow[1], -10_000 * ((1.001 + 0.05 / 360) ** 3 - 1))
        self.assertEqual(a.turnover[0], 0)
        self.assertLess(a.cumulative_error, 1e-12)

    def test_last_day_records_cannot_be_silently_ignored(self):
        for field in self.daily.columns:
            for change in (1.0, np.nan):
                with self.subTest(field=field, change=change):
                    row = self.daily.index[-1]
                    original = self.daily.at[row, field]
                    self.daily.at[row, field] += change
                    with self.assertRaisesRegex(ValueError, field + "|NAV"):
                        self.check()
                    self.daily.at[row, field] = original

    def test_recorded_cash_and_nav_cannot_fabricate_a_deposit(self):
        self.daily.loc["2024-01-09", ["nav", "cash"]] += 100
        with self.assertRaisesRegex(ValueError, "2024-01-09 cash"):
            self.check()

    def test_small_daily_drift_fails_cumulative_reconstruction(self):
        # Every individual deposit is below the relative one-step tolerance.
        self.daily.loc[:, ["cash", "nav"]] += np.arange(1, 4)[:, None] * 6e-5
        with self.assertRaisesRegex(ValueError, "cumulative NAV"):
            self.check()

    def test_strategy_identity_and_ordered_assets(self):
        with self.assertRaisesRegex(ValueError, "Strategy"):
            self.audit.check(self.q, self.daily, self.meta, "mean")
        with self.assertRaisesRegex(ValueError, "misaligned"):
            self.audit.check(self.q[["B", "A"]], self.daily, self.meta, "none")

    def test_missing_first_return_and_nonfinite_metric(self):
        self.daily.iloc[0, self.daily.columns.get_loc("returns")] = 0
        with self.assertRaisesRegex(ValueError, "first return"):
            self.check()
        self.daily.iloc[0, self.daily.columns.get_loc("returns")] = np.nan
        self.meta["Sharpe"] = np.nan
        with self.assertRaisesRegex(ValueError, "Sharpe"):
            self.check()

    def test_seeded_signal_uses_five_changes_and_retains_missing_edges(self):
        # Five consecutive daily changes average 0.2, 0.0 and -0.1.
        prices = pd.DataFrame({"A": [1.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 1.0]})
        avg = np.array([np.nan, 0.2, 0.0, -0.1, np.nan, np.nan, np.nan, np.nan])
        alpha = 0.15**2
        eps = np.random.default_rng(3).normal(
            0, np.sqrt(avg[1:4].var(ddof=1) * (1 - alpha) / alpha), size=8
        )
        expected = hashlib.sha256((alpha * (avg + eps)).tobytes()).hexdigest()
        self.assertEqual(signal_digest(prices, 3), expected)
        self.assertNotEqual(signal_digest(prices, 2), expected)
