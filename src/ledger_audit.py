"""Reconcile post-trade records without importing a solver or the upstream backtest."""

import hashlib
from dataclasses import dataclass

import numpy as np
import pandas as pd

METRICS = ("Return", "Volatility", "Sharpe", "Turnover", "Leverage", "Drawdown")
INITIAL_CASH = 1e6


def signal_digest(prices, seed):
    """Hash the upstream signal before shift(-1), after excluding training rows."""
    avg = prices.pct_change().rolling(5).mean().shift(-4)
    alpha = 0.15**2
    noise = np.random.default_rng(seed).normal(
        0, np.sqrt(avg.var() * (1 - alpha) / alpha), size=avg.shape
    )
    return hashlib.sha256((alpha * (avg + noise)).to_numpy().tobytes()).hexdigest()


@dataclass
class Account:
    nav: np.ndarray
    gross: np.ndarray
    trades: np.ndarray
    cost: np.ndarray
    borrow: np.ndarray
    leverage: np.ndarray
    turnover: np.ndarray
    returns: pd.Series
    metrics: list
    nav_error: float
    cumulative_error: float
    metric_error: float


class LedgerAudit:
    """Prepare a single market calendar for multiple paths, including smoke runs."""

    def __init__(self, prices, spreads, rf, dates):
        if not prices.index.is_monotonic_increasing or not prices.index.is_unique:
            raise ValueError("Market dates must be unique and increasing")
        idx = prices.index.get_indexer(dates)
        if len(idx) < 3 or idx[0] < 1 or not np.all(np.diff(idx) == 1):
            raise ValueError(
                "Need contiguous dates plus a preceding market observation"
            )
        self.dates, self.assets = dates, prices.columns
        self.annual = len(dates) * 365.25 / (dates[-1] - dates[0]).days
        prev = prices.index[idx - 1]
        days = (dates - prev).days.to_numpy()
        self.prices = prices.loc[dates].to_numpy()
        self.prev = prices.loc[prev].to_numpy()
        self.spreads = spreads.loc[dates, self.assets].to_numpy()
        self.rf = rf.loc[dates].to_numpy()
        rate = rf.loc[prev].to_numpy()
        self.growth = (1 + rate) ** days
        self.short = (1 + rate + 0.05 / 360) ** days - 1
        self.accum = self.growth.cumprod()

    def check(self, q, daily, meta, arm):
        dates = self.dates
        expected = (arm, len(dates), str(dates[0].date()), str(dates[-1].date()))
        actual = tuple(meta[k] for k in ("strategy", "n", "first", "last"))
        if actual != expected:
            raise ValueError(f"Strategy/calendar mismatch: {actual} vs {expected}")
        if not (
            q.index.equals(dates)
            and daily.index.equals(dates)
            and q.columns.equals(self.assets)
        ):
            raise ValueError(f"{arm}: misaligned positions or daily observations")
        if not np.isfinite(q.to_numpy()).all():
            raise ValueError(f"{arm}: nonfinite positions")
        if not pd.isna(daily.returns.iloc[0]):
            raise ValueError(f"{arm}: expected missing first return")
        recorded = daily.nav.to_numpy()
        if not np.isfinite(recorded).all() or (recorded <= 0).any():
            raise ValueError(f"{arm}: invalid NAV")

        before = q.shift(fill_value=0).to_numpy()
        trades = (q.to_numpy() - before) * self.prices
        cost = (abs(trades) * self.spreads / 2).sum(1)
        borrow = (np.minimum(before, 0) * self.prev).sum(1) * self.short
        gross = q.to_numpy() * self.prices
        # Retain the published one-step residual. Also reconstruct all balances
        # from initial capital alone by summing discounted net cash flows.
        lag = np.r_[INITIAL_CASH, daily.cash.to_numpy()[:-1]]
        cash = lag * self.growth + borrow - trades.sum(1) - cost
        nav = cash + gross.sum(1)
        flows = borrow - trades.sum(1) - cost
        independent = self.accum * (INITIAL_CASH + (flows / self.accum).cumsum())
        cumulative_nav = independent + gross.sum(1)

        def reconcile(field, delta, tol):
            bad = np.flatnonzero(~np.isfinite(delta) | (abs(delta) > tol))
            if bad.size:
                i = bad[0]
                raise ValueError(f"{arm} {dates[i].date()} {field} error {delta[i]}")
            return abs(delta).max()

        reconcile("cash", (cash - daily.cash.to_numpy()) / recorded, 1e-10)
        err = reconcile("NAV", nav / recorded - 1, 1e-10)
        cumulative = reconcile("cumulative NAV", cumulative_nav / recorded - 1, 1e-10)
        leverage = abs(gross).sum(1) / nav
        turnover = abs(trades).sum(1) / 2 / nav
        turnover[0] = 0  # Opening spread is paid but opening turnover is excluded.
        returns = pd.Series(nav, index=dates).pct_change(fill_method=None).iloc[1:]
        reconcile("turnover", turnover - daily.turnover.to_numpy(), 1e-10)
        reconcile("leverage", leverage - daily.leverage.to_numpy(), 1e-10)
        reconcile("rf", self.rf - daily.rf.to_numpy(), 1e-12)
        reconcile("returns", np.r_[0, returns.values - daily.returns.values[1:]], 1e-12)

        # Follow the reference Sharpe convention, distinct from cash accrual.
        excess = returns - self.rf[1:]
        scale = np.sqrt(self.annual)
        metrics = [
            100 * returns.mean() * self.annual,
            returns.std() * (100 * scale),
            excess.mean() / excess.std() * scale,
            turnover[1:].sum() / len(nav) * self.annual,
            leverage.max(),
            100 * (1 - nav / np.maximum.accumulate(nav)).max(),
        ]
        diff = np.abs(np.array([meta[k] for k in METRICS]) - metrics)
        if not np.isfinite(diff).all() or diff.max() >= 1e-8:
            raise ValueError(f"{arm}: {METRICS[diff.argmax()]} mismatch")
        return Account(
            nav,
            gross,
            trades,
            cost,
            borrow,
            leverage,
            turnover,
            returns,
            metrics,
            err,
            cumulative,
            diff.max(),
        )
