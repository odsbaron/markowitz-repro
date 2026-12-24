"""One arm per process. Use identical CVXPY formulation across all four arms."""

from common import *
import common

arm = sys.argv[1]
assert arm in ("none", "mean", "cov", "both")
folder = Path(os.environ.get("STUDY_DIR", ROOT / "extension" / arm))
seed = int(os.environ.get("STUDY_SEED", 1))
pct = float(os.environ.get("STUDY_PERCENTILE", 20))
eta = float(os.environ.get("STUDY_ETA", 0.02))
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
    data, param = ta.get_basic_data_and_parameters(inputs)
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


smoke = sys.argv[2:] == ["smoke"]
if smoke:
    os.environ["CI"] = "1"
idx = b.load_data()[0].index[1750:-5]
annual = len(idx) * 365.25 / (idx[-1] - idx[0]).days
a = b.run_backtest(strategy, 0.10 / np.sqrt(annual))
assert a.history.equals(idx) and len(idx) == (45 if smoke else 4436)
record(a, 0, status)
