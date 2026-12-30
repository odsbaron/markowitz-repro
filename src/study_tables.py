"""Check every path from positions and daily prices, then export aggregate evidence."""

import json
import sys
from pathlib import Path

from common import b, cols, np, pd
from ledger_audit import LedgerAudit, signal_digest
from robustness import ETAS, PCTS, SEEDS, location, settings

base, dest = map(Path, sys.argv[1:])
dest.mkdir(parents=True, exist_ok=True)
prices, spreads, rf, _ = b.load_data()
p = prices.iloc[1250:]
dates = p.index[500:-5]
n = len(dates)
assert n == 4436
ann = n * 365.25 / (dates[-1] - dates[0]).days
scale = 100 * np.sqrt(ann)
audit = LedgerAudit(p, spreads, rf, dates)
S = (
    p.pct_change()
    .dropna()
    .ewm(halflife=125)
    .cov()
    .values.reshape(-1, p.shape[1], p.shape[1])[499:-5]
)
sd = np.sqrt(np.diagonal(S, axis1=1, axis2=2))
hashes = {seed: signal_digest(p, seed) for seed in SEEDS}
summary, windows, years = [], [], {}


def read(seed, arm, pct, eta):
    f = location(base, seed, arm, pct, round(100 * eta))
    sig = (f / "signal.sha256").read_text()
    if sig != hashes[seed]:
        raise ValueError(f"{f}: unexpected signal for seed {seed}")
    stats = json.loads((f / "m0.json").read_text())
    if stats["status"] != {"optimal": n}:
        raise ValueError(f"{f}: nonoptimal solves")
    d = pd.read_csv(f / "daily0.csv", index_col=0, parse_dates=True)
    q = pd.read_csv(f / "positions0.csv.gz", index_col=0, parse_dates=True)
    account = audit.check(q, d, stats, arm)
    w = account.gross / (account.nav + account.cost)[:, None]
    var = np.einsum("ti,tij,tj->t", w, S, w)
    stress = scale * np.sqrt(var + eta * (sd * abs(w)).sum(1) ** 2)
    assert stress.max() < 10.01
    ret = account.returns
    ids = {"seed": seed, "arm": arm, "percentile": pct, "eta": eta}
    summary.append(
        dict(
            **ids,
            **dict(zip(cols, account.metrics, strict=True)),
            optimal=n,
            signal=sig,
            nav_error=account.nav_error,
            metric_error=account.metric_error,
            peak_budget=stress.max(),
            nominal=scale * np.sqrt(var).mean(),
            budget=stress.mean(),
        )
    )
    for m in (126, 252, 504):
        gap = ret.rolling(m).std().dropna() * scale - 10
        assert len(gap) == n - m
        windows.append(
            dict(
                **ids,
                length=m,
                count=len(gap),
                above_pct=100 * (gap > 0).mean(),
                under=(-gap).clip(lower=0).mean(),
                over=gap.clip(lower=0).mean(),
                mae=abs(gap).mean(),
            )
        )
    if seed == 1 and pct in (0, 20) and eta in (0, 0.02):
        years[arm] = ret.groupby(ret.index.year).std().loc[2007:2022] * scale


for seed, arm, pctl, e in settings():
    read(
        seed,
        arm,
        pctl if arm in ("both", "mean") else 0,
        e / 100 if arm in ("both", "cov") else 0,
    )
assert len(set(hashes.values())) == 10
a = pd.DataFrame(summary).set_index(["seed", "arm", "percentile", "eta"])
w = pd.DataFrame(windows).set_index(["seed", "arm", "percentile", "eta", "length"])
assert a.index.is_unique and len(a) == 52 and w.index.is_unique
y = pd.DataFrame(years)
y["interaction"] = y.both - y["cov"] - y["mean"] + y.none
contrasts = []
for seed in SEEDS:
    for pctl in PCTS if seed == 1 else [20]:
        for eta in ETAS if seed == 1 else [2]:
            k = eta / 100
            rows = [
                (seed, "none", 0, 0.0),
                (seed, "mean", pctl, 0.0),
                (seed, "cov", 0, k),
                (seed, "both", pctl, k),
            ]
            v0, vm, vc, vb = [a.loc[i, "Volatility"] for i in rows]
            for m in (126, 252, 504):
                co, jo = [w.loc[i + (m,)] for i in rows[-2:]]
                du, do = co.under - jo.under, jo.over - co.over
                assert abs((co.mae - jo.mae) - (du - do)) < 1e-9
                contrasts.append(
                    {
                        "seed": seed,
                        "percentile": pctl,
                        "eta": k,
                        "length": m,
                        "interaction": vb - vc - vm + v0,
                        "vol_cov": vc,
                        "vol_both": vb,
                        "under_saved": du,
                        "over_added": do,
                        "mae_saved": du - do,
                        "lambda_star": du / do if do and du / do >= 0 else np.nan,
                    }
                )
for name, frame in [
    ("paths", a),
    ("windows", w),
    ("annual", y.rename_axis("year")),
    (
        "contrasts",
        pd.DataFrame(contrasts).set_index(["seed", "percentile", "eta", "length"]),
    ),
]:
    frame.to_csv(dest / (name + ".csv"))
print(
    "Verified",
    len(a),
    "paths,",
    n * len(a),
    "solves. Max NAV error",
    a.nav_error.max(),
    "Max metric error",
    a.metric_error.max(),
    "Max risk",
    a.peak_budget.max(),
)
