"""Configure the pinned upstream code and numerical libraries before each run."""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS = Path(os.environ.get("MARKOWITZ_INPUTS", ROOT / "inputs"))
REPO = INPUTS / "markowitz-reference"
R = ROOT / "results"
T = REPO / "experiments" / "tuning_results"
sys.path[:0] = [str(REPO), str(REPO / "experiments")]
for k in [
    "VECLIB_MAXIMUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "RAYON_NUM_THREADS",
]:
    os.environ[k] = "1"
os.environ.pop("CI", None)
os.environ.update(MPLBACKEND="Agg")
sys.dont_write_bytecode = True
import backtest as b
import cvxpy as cp
import numpy as np
import pandas as pd
import taming as ta
import tuning_utils as tu
import utils
from loguru import logger

# Re-export the pinned modules so all stages use the same data and solver.
__all__ = [
    "INPUTS",
    "REPO",
    "ROOT",
    "R",
    "T",
    "b",
    "cols",
    "cp",
    "g0",
    "gamma",
    "metrics",
    "names",
    "np",
    "params",
    "pd",
    "peak_rss_mb",
    "record",
    "ta",
    "target",
    "tu",
    "utils",
]

logger.remove()
target = tu.Targets(25 / 252, 1.6, 0.10 / np.sqrt(252))
g0 = [1, 1, 0.005, 0.0005, 0.05]
names = [
    "Equal weight",
    "Basic Markowitz",
    "Weight-limited",
    "Leverage-limited",
    "Turnover-limited",
    "Robust",
    "Markowitz++",
    "Tuned Markowitz++",
    "Refit",
    "Hard",
    "Timing",
]
cols = ["Return", "Volatility", "Sharpe", "Turnover", "Leverage", "Drawdown"]


def peak_rss_mb():
    """ru_maxrss reports bytes on macOS and KiB on Linux. Export decimal MB."""
    import resource

    raw = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return raw * (1 if sys.platform == "darwin" else 1024) / 1e6


def metrics(a):
    return [
        100 * a.mean_return,
        100 * a.volatility,
        a.sharpe,
        a.turnover,
        a.max_leverage,
        -100 * a.max_drawdown,
    ]


def gamma(g):
    return (
        tu.HyperParameters(*[g[c] for c in g])
        if isinstance(g, pd.DataFrame)
        else tu.HyperParameters(*g)
    )


def params():
    return pd.read_csv(T / "parameters.csv", index_col=0, parse_dates=True)


def record(a, i, counts):
    d = pd.DataFrame(
        {
            "nav": a.portfolio_value,
            "cash": a.cash,
            "returns": a.portfolio_returns,
            "leverage": a.asset_weights.abs().sum(axis=1),
            "turnover": a.daily_turnover,
            "rf": b.load_data()[2].loc[a.history],
        },
        index=a.history,
    )
    assert np.isfinite(d.nav).all() and d.nav.min() > 0
    d.to_csv(R / f"daily{i}.csv")
    a.quantities.to_csv(
        R / f"positions{i}.csv.gz", compression={"method": "gzip", "compresslevel": 2}
    )
    pd.DataFrame([vars(t) for t in a.timings], index=a.history).to_csv(
        R / f"timing{i}.csv"
    )
    if i == 9:
        a.dual_optimals[["Leverage", "Turnover", "Risk"]].dropna().to_csv(
            R / "duals.csv"
        )
    rec = dict(
        strategy=names[i],
        n=len(d),
        first=str(d.index.min().date()),
        last=str(d.index.max().date()),
        **dict(zip(cols, metrics(a))),
        status=dict(counts),
    )
    print(rec, flush=True)
    (R / f"m{i}.json").write_text(json.dumps(rec, indent=2))
