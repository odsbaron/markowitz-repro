"""Replay proportional controls at the same stressed risk budget as the optimizer.

Use after study_tables.py. The output compares 20 new paths to 40 baseline
paths. The other 12 paths of the radius sweep are outside this comparison.
"""

import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "paths", type=Path, help="study paths with daily accounts and positions"
)
parser.add_argument(
    "evidence", type=Path, help="directory containing paths.csv and windows.csv"
)
args = parser.parse_args()
ARCHIVE, OUT = args.paths, args.evidence
ROOT = Path(__file__).resolve().parents[1]
DATA = (
    Path(os.environ.get("MARKOWITZ_INPUTS", ROOT / "inputs"))
    / "markowitz-reference/data"
)
REF = pd.read_csv(OUT / "paths.csv").set_index(["seed", "arm", "percentile", "eta"])
WINDOWS = pd.read_csv(OUT / "windows.csv").set_index(
    ["seed", "arm", "percentile", "eta", "length"]
)
ETA = 0.02
TARGET = 10.0


def read(path):
    return pd.read_csv(path, index_col=0, parse_dates=True)


prices = read(DATA / "prices.csv").iloc[1250:]
dates = prices.index[500:-5]
n = len(dates)
assert n == 4436
A = n * 365.25 / (dates[-1] - dates[0]).days
annual_pct = 100 * np.sqrt(A)
p = prices.loc[dates].to_numpy()
prev = prices.shift().loc[dates].to_numpy()
halfspread = read(DATA / "spreads.csv").loc[dates, prices.columns].to_numpy() / 2
rf = read(DATA / "rf.csv").iloc[:, 0].shift().loc[dates].to_numpy()
days = np.diff(prices.index.values[499:-5]) / np.timedelta64(1, "D")
cash_gross = (1 + rf) ** days
short_rate = (1 + rf + 0.05 / 360) ** days - 1
cov = prices.pct_change().dropna().ewm(halflife=125).cov()
assert cov.index.get_level_values(0).unique()[499:-5].equals(dates)
S = cov.to_numpy().reshape(-1, p.shape[1], p.shape[1])[499:-5]
sd = np.sqrt(np.diagonal(S, axis1=1, axis2=2))


def risks(w):
    nominal = np.sqrt(np.einsum("ti,tij,tj->t", w, S, w)) * annual_pct
    extra = np.sqrt(ETA) * (sd * abs(w)).sum(axis=1) * annual_pct
    return nominal, extra, np.hypot(nominal, extra)


def load(seed, arm, pct, eta):
    path = ARCHIVE / f"s{seed:02}_p{pct}_e{eta}" / arm
    q = read(path / "positions0.csv.gz")
    d = read(path / "daily0.csv")
    assert (
        q.index.equals(dates)
        and q.columns.equals(prices.columns)
        and d.index.equals(dates)
    )
    fee = (np.abs(q.diff().fillna(q).to_numpy()) * p * halfspread).sum(axis=1)
    # Markowitz weights use portfolio value before paying the current spread.
    w = q.to_numpy() * p / (d.nav.to_numpy() + fee)[:, None]
    return w, d.nav.to_numpy(), (path / "signal.sha256").read_text().strip()


def replay(w):
    # Rebuild each account from scratch including the new path's financing and trades.
    cash, q = 1e6, np.zeros(w.shape[1])
    nav, turnover = np.empty(n), np.empty(n)
    for i in range(n):
        cash = cash * cash_gross[i] + (np.minimum(q, 0) @ prev[i]) * short_rate[i]
        current = q * p[i]
        pre = cash + current.sum()
        target = pre * w[i]
        tr = target - current
        fee = abs(tr) @ halfspread[i]
        cash -= tr.sum() + fee
        q = target / p[i]
        nav[i] = pre - fee
        turnover[i] = abs(tr).sum() / 2 / nav[i]
    assert np.all(nav > 0)
    return nav, turnover[1:].sum() * A / n


def evaluate(seed, arm, w, old_nav=None, key=None, scale=None):
    nom, extra, stress = risks(w)
    if arm in ("scaled_none", "scaled_mean", "cov", "both"):
        np.testing.assert_allclose(stress, TARGET, rtol=0, atol=1e-4)
    else:
        np.testing.assert_allclose(nom, TARGET, rtol=0, atol=1e-4)
    nav, turnover = replay(w)
    ret = pd.Series(nav, index=dates).pct_change().dropna()
    gap = ret.rolling(252).std().dropna() * annual_pct - TARGET
    assert len(gap) == 4184
    vol = ret.std() * annual_pct
    dd = (1 - nav / np.maximum.accumulate(nav)).max() * 100
    err = np.nan
    if old_nav is not None:
        err = abs(nav / old_nav - 1).max()
        assert err < 1e-8, (seed, arm, err)
        ref = REF.loc[key]
        refwin = WINDOWS.loc[key + (252,)]
        np.testing.assert_allclose(
            [nom.mean(), vol, dd, turnover, gap.abs().mean(), 100 * (gap > 0).mean()],
            [
                ref.nominal,
                ref.Volatility,
                ref.Drawdown,
                ref.Turnover,
                refwin.mae,
                refwin.above_pct,
            ],
            atol=1e-7,
            rtol=0,
        )
    out = {
        "seed": seed,
        "arm": arm,
        "nominal_pct": nom.mean(),
        "stress_pct": stress.mean(),
        "nominal_variance_share_pct": 100 * (nom**2 / stress**2).mean(),
        "stress_addon_share_pct": 100 * (extra**2 / stress**2).mean(),
        "gross_abs_weight": abs(w).sum(axis=1).mean(),
        "vol_pct": vol,
        "dd_pct": dd,
        "turnover_x": turnover,
        "exceed_pct": (gap > 0).mean() * 100,
        "mae_pp": gap.abs().mean(),
        "under_pp": (-gap).clip(lower=0).mean(),
        "over_pp": gap.clip(lower=0).mean(),
        "mean_scale": scale.mean() if scale is not None else np.nan,
        "nav_relative_error": err,
    }
    return out, nom, extra, gap, abs(w).sum(axis=1)


rows, mechanism = [], []
for seed in range(1, 11):
    metrics, signals = {}, set()
    for arm, pct, eta in [
        ("none", 0, 0),
        ("mean", 20, 0),
        ("cov", 0, 2),
        ("both", 20, 2),
    ]:
        w, old, sig = load(seed, arm, pct, eta)
        signals.add(sig)
        result = evaluate(seed, arm, w, old, (seed, arm, pct, eta / 100))
        rows.append(result[0])
        metrics[arm] = result
        if eta == 0:
            # Shrink every stock by the same factor. For g=0 keep all weights.
            g = risks(w)[2]
            scale = TARGET / np.maximum(TARGET, g)
            assert np.all((scale > 0) & (scale <= 1))
            np.testing.assert_allclose(
                risks(scale[:, None] * w)[2], np.minimum(TARGET, g), atol=1e-10, rtol=0
            )
            result = evaluate(seed, "scaled_" + arm, scale[:, None] * w, scale=scale)
            rows.append(result[0])
    assert (
        len(signals) == 1 and sig and sig == REF.loc[(seed, "none", 0, 0.0), "signal"]
    )
    c, nc, ec, gc, lc = metrics["cov"]
    j, nj, ej, gj, lj = metrics["both"]
    du, do = c["under_pp"] - j["under_pp"], j["over_pp"] - c["over_pp"]
    # These inputs have a common positive mean radius at each date.
    # The directional change in volatility-weighted exposure is empirical.
    assert (lc >= lj - 1e-5).all()

    mechanism.append(
        {
            "seed": seed,
            "lower_gross_days": int((lj < lc).sum()),
            "min_daily_gross_reduction": float((lc - lj).min()),
            "exception_dates": "|".join(
                dates[(ej >= ec) | (nj <= nc)].strftime("%Y-%m-%d")
            ),
            "min_nominal_change_pp": float((nj - nc).min()),
            "lower_stress_addon_days": int((ej < ec).sum()),
            "higher_nominal_days": int((nj > nc).sum()),
            "closer_windows": int((gj.abs() < gc.abs()).sum()),
            "lower_stress_addon_and_higher_nominal_days": int(
                ((ej < ec) & (nj > nc)).sum()
            ),
            "net_saving_lambda1_pp": du - do,
            "net_saving_lambda2_pp": du - 2 * do,
            "crossing": du / do if do and du / do >= 0 else np.nan,
        }
    )
res = pd.DataFrame(rows)
m = pd.DataFrame(mechanism)
assert len(res) == 60 and res.nav_relative_error.count() == 40
print("Replayed 40 original accounts and 20 proportional controls.")
print(
    "Lower gross exposure, lower add-on and higher nominal risk (paired counts):",
    m.lower_gross_days.sum(),
    m.lower_stress_addon_and_higher_nominal_days.sum(),
)
print("max relative NAV error", res.nav_relative_error.max())

pairs = []
for scale, fit in [("scaled_none", "cov"), ("scaled_mean", "both"), ("cov", "both")]:
    diff = (
        res.set_index(["arm", "seed"]).loc[scale]
        - res.set_index(["arm", "seed"]).loc[fit]
    )
    for name in [
        "vol_pct",
        "dd_pct",
        "exceed_pct",
        "mae_pp",
        "turnover_x",
        "gross_abs_weight",
    ]:
        delta = diff[name]
        pairs.append(
            {
                "reference": scale,
                "comparison": fit,
                "metric": name,
                "seed1_reference_minus_comparison": delta.loc[1],
                "mean_delta": delta.mean(),
                "smallest_delta": delta.min(),
                "largest_delta": delta.max(),
                "comparison_lower_count": int((delta > 0).sum()),
            }
        )
pd.DataFrame(pairs).to_csv(OUT / "scaling_pairs.csv", index=False)
res.to_csv(OUT / "scaling.csv", index=False)
m.to_csv(OUT / "scaling_mechanism.csv", index=False)
