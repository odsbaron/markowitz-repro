"""Hand-computable checks for the paper's raw exponentially weighted moment."""

import unittest

import numpy as np
import pandas as pd

from src.moments import second_moments


class MomentTest(unittest.TestCase):
    def test_geometric_weights_include_the_latest_observation(self):
        returns = pd.DataFrame([[1, 0], [0, 2], [1, -1]], index=[10, 11, 14])
        moments = dict(second_moments(returns, half_life=1))
        np.testing.assert_allclose(moments[10], [[1, 0], [0, 0]])
        np.testing.assert_allclose(moments[11], np.diag([1, 8]) / 3)
        np.testing.assert_allclose(moments[14], np.array([[5, -4], [-4, 12]]) / 7)

    def test_constant_series_has_nonzero_second_moment(self):
        returns = pd.DataFrame([[1, 2]] * 3)
        for _, matrix in second_moments(returns):
            np.testing.assert_allclose(matrix, [[1, 2], [2, 4]])

    def test_later_data_cannot_change_earlier_risk_forecasts(self):
        returns = pd.DataFrame([[0, 1], [1, -2], [3, 1000]])
        full = dict(second_moments(returns))
        for day, matrix in second_moments(returns.iloc[:-1]):
            np.testing.assert_array_equal(full[day], matrix)

    def test_missing_or_misaligned_returns_are_not_zero(self):
        for series in (
            pd.DataFrame([1, np.nan]),
            pd.DataFrame([1, 2], index=[0, 0]),
            pd.DataFrame([1, 2], index=[1, 0]),
        ):
            with self.assertRaises(ValueError):
                list(second_moments(series))
        with self.assertRaises(ValueError):
            list(second_moments(pd.DataFrame([1]), 0))
