"""Execute fixed pre-spread stock weights against the evolving, self-financed account."""

import numpy as np


def replay(
    weights, prices, previous, half_spread, cash_growth, short_rate, *, skip=None
):
    """On skipped dates keep shares, accrue financing, and record NAV but no trades."""
    n, assets = weights.shape
    if not (
        weights.shape == prices.shape == previous.shape == half_spread.shape
        and cash_growth.shape == short_rate.shape == (n,)
    ):
        raise ValueError("Mismatched replay inputs")
    if skip is not None and (skip.shape != (n,) or skip.dtype != bool):
        raise ValueError("Expected one boolean per rebalance date")
    cash, q = 1e6, np.zeros(assets)
    nav, turnover, fees = np.empty(n), np.zeros(n), np.zeros(n)
    for i in range(n):
        cash = cash * cash_growth[i] + (np.minimum(q, 0) @ previous[i]) * short_rate[i]
        current = q * prices[i]
        pre = cash + current.sum()
        if skip is not None and skip[i]:
            nav[i] = pre
            continue
        target = pre * weights[i]
        tr = target - current
        fees[i] = abs(tr) @ half_spread[i]
        cash -= tr.sum() + fees[i]
        q = target / prices[i]
        nav[i] = pre - fees[i]
        turnover[i] = abs(tr).sum() / 2 / nav[i]
    if not np.isfinite(nav).all() or (nav <= 0).any():
        raise ValueError("Invalid post-trade NAV")
    turnover[0] = 0  # Upstream excludes first-date turnover but pays its spread.
    return nav, turnover, fees
