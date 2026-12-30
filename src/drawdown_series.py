"""Export monthly worst daily drawdown for the two seed-1 scaling policies."""

import argparse
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

if __package__:
    from .ledger_audit import LedgerAudit, signal_digest
    from .weight_replay import replay
else:
    from ledger_audit import LedgerAudit, signal_digest
    from weight_replay import replay

ROOT = Path(__file__).resolve().parents[1]


def monthly_drawdown(nav):
    """Compute running peaks before taking each calendar month's worst loss (%)."""
    if nav.empty or not nav.index.is_monotonic_increasing or not nav.index.is_unique:
        raise ValueError("Expected unique dates in ascending order")
    if not np.isfinite(nav.to_numpy()).all() or (nav <= 0).any().any():
        raise ValueError("Expected finite positive NAV")
    losses = 100 * (1 - nav / nav.cummax())
    return losses.groupby(nav.index.strftime("%Y-%m")).max().rename_axis("month")


def read(path):
    return pd.read_csv(path, index_col=0, parse_dates=True)


def build(paths, scaling):
    data = (
        Path(os.environ.get("MARKOWITZ_INPUTS", ROOT / "inputs"))
        / "markowitz-reference/data"
    )
    prices = read(data / "prices.csv").iloc[1250:]
    dates = prices.index[500:-5]
    if len(dates) != 4436:
        raise ValueError("Expected 4,436 rebalance dates")
    audit = LedgerAudit(
        prices, read(data / "spreads.csv"), read(data / "rf.csv").iloc[:, 0], dates
    )
    digest = signal_digest(prices, 1)

    def account(arm, eta):
        folder = paths / f"s01_p0_e{eta}" / arm
        meta = json.loads((folder / "m0.json").read_text())
        if (folder / "signal.sha256").read_text().strip() != digest or meta[
            "status"
        ] != {"optimal": len(dates)}:
            raise ValueError(f"Invalid seed-1 signal or solver status for {arm}")
        return audit.check(
            read(folder / "positions0.csv.gz"), read(folder / "daily0.csv"), meta, arm
        )

    basic = account("none", 0)
    cov = account("cov", 2)
    # Match scaling.py: recover weights before today's spread and shrink stocks
    # proportionally when annualized stressed volatility would exceed 10%.
    w = basic.gross / (basic.nav + basic.cost)[:, None]
    matrix = (
        prices.pct_change(fill_method=None).iloc[1:].ewm(halflife=125).cov().loc[dates]
    )
    if not matrix.index.equals(pd.MultiIndex.from_product([dates, prices.columns])):
        raise ValueError("Unexpected covariance panel order")
    matrix = matrix.to_numpy().reshape(len(dates), w.shape[1], w.shape[1])
    sd = np.sqrt(np.diagonal(matrix, axis1=1, axis2=2))
    variance = np.einsum("ti,tij,tj->t", w, matrix, w)
    stress = np.sqrt(audit.annual * (variance + 0.02 * (sd * abs(w)).sum(axis=1) ** 2))
    scale = 0.10 / np.maximum(stress, 0.10)
    nav, traded, _ = replay(
        w * scale[:, None],
        audit.prices,
        audit.prev,
        audit.spreads / 2,
        audit.growth,
        audit.short,
    )
    daily = pd.DataFrame({"scaled_none": nav, "cov": cov.nav}, index=dates)
    monthly = monthly_drawdown(daily)
    # Compare before rounding. A fresh study can supply its own scaling table.
    reference = pd.read_csv(scaling).set_index(["seed", "arm"], verify_integrity=True)
    for arm, turnover in (("scaled_none", traded), ("cov", cov.turnover)):
        row = reference.loc[(1, arm)]
        np.testing.assert_allclose(
            [
                monthly[arm].max(),
                turnover.mean() * audit.annual,
                daily[arm].pct_change(fill_method=None).std()
                * 100
                * np.sqrt(audit.annual),
            ],
            [row.dd_pct, row.turnover_x, row.vol_pct],
            rtol=0,
            atol=1e-7,
            err_msg=f"Mismatch with {scaling} for {arm}",
        )
    return monthly


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, help="path to a study's paths/ directory")
    parser.add_argument("output", type=Path, help="destination CSV file")
    parser.add_argument("--scaling", type=Path, default=ROOT / "evidence/scaling.csv")
    args = parser.parse_args()
    table = build(args.paths, args.scaling)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output, float_format="%.4f")
    print(f"{len(table)} months written to {args.output}")
    for name in table:
        print(f"{name}: {table[name].max():.4f}% in {table[name].idxmax()}")
