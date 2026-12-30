"""Compare two EWMA estimators while holding fixed the data and signal (seed 1)."""

import argparse
import json
from pathlib import Path

import common as c

# Keep the upstream thread limits in common ahead of numerical imports.
# isort: split
import numpy as np
import pandas as pd

from ledger_audit import INITIAL_CASH, METRICS, LedgerAudit, signal_digest
from weight_replay import replay

ARMS = ("none", "mean", "cov", "both", "turnover")
ESTIMATORS = ("centered", "second")


def risk_matrices(prices, dates):
    # Independent of moments.py. For normalized weights E[rr'] = Cov_pop + E[r]E[r]'.
    returns = prices.pct_change(fill_method=None).iloc[1:]
    estimator = returns.ewm(halflife=125)
    mean = estimator.mean().loc[dates].to_numpy()

    def matrices(bias):
        cov = estimator.cov(bias=bias).loc[dates]
        if not cov.index.equals(pd.MultiIndex.from_product([dates, prices.columns])):
            raise ValueError("Unexpected date or asset order in covariance panel")
        return cov.to_numpy().reshape(len(dates), prices.shape[1], prices.shape[1])

    return {
        "centered": matrices(False),
        "second": matrices(True) + mean[:, :, None] * mean[:, None, :],
    }


def risk_pct(weights, matrix, eta, annual):
    nominal = np.einsum("ti,tij,tj->t", weights, matrix, weights)
    sd = np.sqrt(np.diagonal(matrix, axis1=1, axis2=2))
    return 100 * np.sqrt(annual * (nominal + eta * (sd * abs(weights)).sum(1) ** 2))


def tracking(returns, annual):
    gap = 100 * np.sqrt(annual) * returns.rolling(252).std().dropna() - 10
    if len(gap) != len(returns) - 251:
        raise ValueError("Missing rolling risks")
    return {
        "under_pp": gap.clip(upper=0).abs().mean(),
        "over_pp": gap.clip(lower=0).mean(),
        "mae_pp": gap.abs().mean(),
        "exceed_pct": 100 * (gap > 0).mean(),
    }


def turnover_stages(estimator, weights, daily, audit, account):
    """Reconcile the optimizer's turnover constraint and the executed turnover."""
    # Optimization sees lagged cash at today's stock prices, before financing.
    prior = account.gross - account.trades
    capital = np.r_[INITIAL_CASH, daily.cash.to_numpy()[:-1]] + prior.sum(axis=1)
    planned = abs(weights - prior / capital[:, None]).sum(axis=1) / 2
    actual = abs(account.trades).sum(axis=1) / (2 * (account.nav + account.cost))
    limit = 25 / 252
    tol = 1e-6
    if not np.isfinite(planned).all() or planned.max() > limit + tol:
        raise ValueError(f"Planned trades violate the turnover cap for {estimator}")
    # The first purchase is subject to the cap but excluded from reported turnover.
    factor = audit.annual / len(planned)
    return {
        "estimator": estimator,
        "daily_limit": limit,
        "annual_factor": audit.annual,
        "planned_peak": planned.max(),
        "opening_turnover": planned[0],
        "planned_x": planned[1:].sum() * factor,
        "after_financing_x": actual[1:].sum() * factor,
        "post_spread_x": account.turnover[1:].sum() * factor,
        "executed_above_days": int((actual[1:] > limit + tol).sum()),
    }


def replay_policies(estimator, arm, weights, audit, account, repeats):
    dates, annual = audit.dates, audit.annual
    for skip in (None, repeats):
        nav, traded, fees = replay(
            weights,
            audit.prices,
            audit.prev,
            audit.spreads / 2,
            audit.growth,
            audit.short,
            skip=skip,
        )
        if skip is None:
            np.testing.assert_allclose(nav, account.nav, rtol=1e-9, atol=0)
            np.testing.assert_allclose(traded, account.turnover, rtol=0, atol=1e-9)
        elif np.any(traded[repeats]) or np.any(fees[repeats]):
            raise ValueError(f"Executed on a skipped date in {estimator}/{arm}")
        ret = pd.Series(nav, index=dates).pct_change(fill_method=None).iloc[1:]
        yield dict(
            estimator=estimator,
            arm=arm,
            policy="all" if skip is None else "hold",
            skipped=0 if skip is None else int(repeats.sum()),
            turnover_x=traded[1:].sum() * annual / len(dates),
            spread_pct=(fees / nav).mean() * annual * 100,
            return_pct=ret.mean() * annual * 100,
            volatility_pct=ret.std() * np.sqrt(annual) * 100,
            drawdown_pct=100 * (1 - nav / np.maximum.accumulate(nav)).max(),
            **tracking(ret, annual),
        )


def summarize(paths, dest):
    prices, spreads, rf, volume = c.b.load_data()
    prices = prices.iloc[1250:]
    dates = prices.index[500:-5]
    if len(dates) != 4436:
        raise ValueError("Expected 4,436 rebalance dates")
    unchanged = prices.diff().eq(0).all(axis=1) & volume.diff().eq(0).all(axis=1)
    repeats = unchanged.loc[dates].to_numpy()
    digest = signal_digest(prices, 1)
    audit = LedgerAudit(prices, spreads, rf, dates)
    annual = audit.annual
    matrices = risk_matrices(prices, dates)
    rows, execution, turnover = [], [], []
    for estimator in ESTIMATORS:
        other = "second" if estimator == "centered" else "centered"
        for arm in ARMS:
            folder = paths / estimator / arm
            meta = json.loads((folder / "m0.json").read_text())
            if meta["status"] != {"optimal": len(dates)}:
                raise ValueError(f"Nonoptimal solution in {folder}")
            if (folder / "signal.sha256").read_text().strip() != digest:
                raise ValueError(f"Unexpected signal in {folder}")
            q = pd.read_csv(folder / "positions0.csv.gz", index_col=0, parse_dates=True)
            daily = pd.read_csv(folder / "daily0.csv", index_col=0, parse_dates=True)
            account = audit.check(q, daily, meta, arm)
            weights = account.gross / (account.nav + account.cost)[:, None]
            eta = 0.02 if arm in ("cov", "both") else 0
            risk = risk_pct(weights, matrices[estimator], eta, annual)
            alternate = risk_pct(weights, matrices[other], eta, annual)
            if (
                not np.isfinite(alternate).all()
                or not np.isfinite(risk).all()
                or risk.max() > 10.0001
            ):
                raise ValueError(f"Forecast risk exceeded budget in {folder}")
            rows.append(
                dict(
                    estimator=estimator,
                    arm=arm,
                    signal=digest,
                    optimal=len(dates),
                    **dict(zip(METRICS, account.metrics, strict=True)),
                    **tracking(account.returns, annual),
                    peak_budget_pct=risk.max(),
                    other_peak_pct=alternate.max(),
                    other_above_days=int((alternate > 10.0001).sum()),
                    repeated_rows=int(repeats.sum()),
                    traded_repeated_rows=int((account.turnover[repeats] > 0).sum()),
                    repeated_turnover_x=account.turnover[repeats].sum()
                    * annual
                    / len(dates),
                    repeated_spread_pct=(account.cost / account.nav)[repeats].sum()
                    * 100
                    * annual
                    / len(dates),
                    nav_error=account.cumulative_error,
                    metric_error=account.metric_error,
                )
            )
            # Holding targets fixed is inappropriate for the turnover-limited
            # policy, whose feasible trades depend on its own previous positions.
            if arm == "turnover":
                turnover.append(
                    turnover_stages(estimator, weights, daily, audit, account)
                )
                continue
            execution.extend(
                replay_policies(estimator, arm, weights, audit, account, repeats)
            )
    result = pd.DataFrame(rows)
    dest.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(turnover).to_csv(dest / "turnover.csv", index=False)
    result.to_csv(dest / "estimators.csv", index=False)
    pd.DataFrame(execution).to_csv(dest / "execution.csv", index=False)
    print(result.drop(columns="signal").to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    summarize(args.paths, args.evidence)
