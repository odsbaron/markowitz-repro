"""One arm per process. Use identical CVXPY formulation across all four arms."""

import argparse
import collections
import hashlib
import os
from pathlib import Path

import common
from common import ROOT, b, np, pd, record, ta

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("arm", choices=["none", "mean", "cov", "both", "turnover"])
parser.add_argument(
    "mode", nargs="?", choices=["smoke", "ablation"], default="ablation"
)
parser.add_argument("--estimator", choices=["centered", "second"], default="centered")
args = parser.parse_args()
arm = args.arm
folder = Path(os.environ.get("STUDY_DIR", ROOT / "extension" / arm))
seed = int(os.environ.get("STUDY_SEED", "1"))
pct = float(os.environ.get("STUDY_PERCENTILE", "20"))
eta = float(os.environ.get("STUDY_ETA", "0.02"))
original_signal = b.synthetic_returns


def signal(prices, information_ratio, forward_smoothing):
    # Mirror the pinned utils.synthetic_returns, exposing only its fixed RNG seed.
    avg = (
        prices.pct_change()
        .rolling(forward_smoothing)
        .mean()
        .shift(1 - forward_smoothing)
    )
    alpha = information_ratio**2
    noise = np.random.default_rng(seed).normal(
        0, np.sqrt(avg.var() * (1 - alpha) / alpha), size=avg.shape
    )
    out = alpha * (avg + noise)
    if seed == 1:
        pd.testing.assert_frame_equal(
            out,
            original_signal(prices, information_ratio, forward_smoothing),
            check_exact=True,
        )
    (folder / "signal.sha256").write_text(
        hashlib.sha256(out.to_numpy().tobytes()).hexdigest()
    )
    return out


b.synthetic_returns = signal
folder.mkdir(parents=True, exist_ok=True)
common.R = folder
common.names[0] = arm
status = collections.Counter()


def strategy(inputs):
    if args.estimator == "second":
        # Only replace the forecast risk matrix. Keep the pinned simulator's
        # calendar, execution, signals, costs and previous positions unchanged.
        day, matrix = next(moment_stream)
        if day != inputs.prices.index[-1]:
            raise ValueError(f"Risk forecast is misaligned at {day}")
        inputs.chol = np.linalg.cholesky(matrix)
        inputs.volas = np.sqrt(np.diag(matrix))
    data, param = ta.get_basic_data_and_parameters(inputs)
    if arm == "turnover":
        param.T_tar = 25 / 252  # taming.turnover_limit_markowitz
    if arm in ("both", "mean"):
        param.rho_mean = np.full(
            inputs.n_assets, np.percentile(abs(inputs.mean.values), pct)
        )
    if arm in ("both", "cov"):
        param.rho_covariance = eta
    w, c, problem = ta.markowitz(data, param)
    assert problem.solver_stats.solver_name == "CLARABEL"
    status[problem.status] += 1
    if sum(status.values()) % 500 == 0:
        print(arm, status, flush=True)
    return w, c, problem


smoke = args.mode == "smoke"
if smoke:
    os.environ["CI"] = "1"
prices = b.load_data()[0].iloc[1250:]
idx = prices.index[500:-5]
if args.estimator == "second":
    from moments import second_moments

    moment_stream = (
        (day, matrix)
        for day, matrix in second_moments(prices.pct_change(fill_method=None).iloc[1:])
        if day >= idx[0]
    )
annual = len(idx) * 365.25 / (idx[-1] - idx[0]).days
a = b.run_backtest(strategy, 0.10 / np.sqrt(annual))
assert a.history.equals(idx) and len(idx) == (45 if smoke else 4436)
record(a, 0, status)
