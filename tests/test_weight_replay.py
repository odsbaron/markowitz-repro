import unittest

import numpy as np

from src.weight_replay import replay


class ReplayTest(unittest.TestCase):
    def test_holding_keeps_shares_and_financing_not_stale_nav(self):
        # Short 10,000 shares at 100. Pay 1% half-spread at entry and exit.
        # On row two, a buy would have cost money. Hold and accrue interest.
        prices = np.array([[100.0], [100.0], [90.0]])
        nav, turnover, fees = replay(
            np.array([[-1.0], [1.0], [0.0]]),
            prices,
            prices,
            prices * 0 + 0.01,
            np.array([1.0, 1.01, 1.0]),
            np.array([0.0, 0.02, 0.0]),
            skip=np.array([False, True, False]),
        )
        np.testing.assert_allclose(nav, [990000, 989900, 1080900])
        np.testing.assert_allclose(fees, [10000, 0, 9000])
        np.testing.assert_allclose(turnover, [0, 0, 450000 / 1080900])

    def test_no_skip_matches_an_all_false_mask(self):
        prices = np.array([[100.0], [100.0], [90.0]])
        args = (
            np.array([[1.0], [0.5], [0.0]]),
            prices,
            prices,
            prices * 0 + 0.005,
            np.ones(3),
            np.zeros(3),
        )
        for a, b in zip(
            replay(*args), replay(*args, skip=np.zeros(3, dtype=bool)), strict=True
        ):
            np.testing.assert_array_equal(a, b)
        with self.assertRaises(ValueError):
            replay(*args, skip=np.array([True, False]))
