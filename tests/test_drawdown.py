import csv
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.drawdown_series import monthly_drawdown


class DrawdownTest(unittest.TestCase):
    def test_prior_month_peak_and_intramonth_trough(self):
        days = pd.to_datetime(["2024-01-31", "2024-02-01", "2024-02-29", "2024-03-01"])
        nav = pd.DataFrame(
            {"a": [100, 75, 95, 90], "b": [100, 125, 100, 150]}, index=days
        )
        table = monthly_drawdown(nav)
        self.assertEqual(list(table.index), ["2024-01", "2024-02", "2024-03"])
        np.testing.assert_allclose(table, [[0, 0], [25, 20], [10, 0]])

    def test_missing_values_and_unordered_dates(self):
        nav = pd.DataFrame({"a": [1, 2]}, index=pd.date_range("2024-01-01", periods=2))
        for invalid in (nav.iloc[::-1], nav * np.nan, nav * 0):
            with self.assertRaises(ValueError):
                monthly_drawdown(invalid)

    def test_released_months_and_maxima_match_the_scaling_study(self):
        base = Path(__file__).resolve().parents[1] / "evidence"
        with (base / "drawdown.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        months = pd.period_range("2006-09", "2023-09", freq="M").astype(str)
        self.assertEqual([r["month"] for r in rows], list(months))
        self.assertEqual(list(rows[0]), ["month", "scaled_none", "cov"])
        with (base / "scaling.csv").open(newline="") as stream:
            expected = {
                r["arm"]: float(r["dd_pct"])
                for r in csv.DictReader(stream)
                if r["seed"] == "1"
            }
        for arm in ("scaled_none", "cov"):
            for row in rows:
                self.assertRegex(row[arm], r"^\d+\.\d{4}$")
            values = [float(r[arm]) for r in rows]
            self.assertGreaterEqual(min(values), 0)
            self.assertEqual(max(values), round(expected[arm], 4))
