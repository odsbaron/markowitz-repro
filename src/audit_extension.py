"""Cash, risk, positions and paired diagnostics, computed independently of optimizer."""

import json
import sys

from common import ROOT, b, cols, np, pd
from ledger_audit import LedgerAudit, signal_digest

E = ROOT / "extension"
p, sp, rf, _ = b.load_data()
p = p.iloc[1250:]
d = p.index[500:-5]
ann = len(d) * 365.25 / (d[-1] - d[0]).days
audit = LedgerAudit(p, sp, rf, d)
expected_signal = signal_digest(p, 1)
S = (
    p.pct_change()
    .dropna()
    .ewm(halflife=125)
    .cov()
    .values.reshape((-1, p.shape[1], p.shape[1]))[499:-5]
)
sd = np.sqrt(np.diagonal(S, axis1=1, axis2=2))
rows = []
rolling = {}
years = {}
dd = {}
for arm in ["none", "mean", "cov", "both"]:
    folder = E / arm
    u = pd.read_csv(folder / "daily0.csv", index_col=0, parse_dates=True)
    q = pd.read_csv(folder / "positions0.csv.gz", index_col=0, parse_dates=True)
    meta = json.loads((folder / "m0.json").read_text())
    if (folder / "signal.sha256").read_text() != expected_signal:
        raise ValueError(f"{arm}: unexpected ablation signal")
    assert len(d) == 4436
    assert sum(
        meta["status"].get(k, 0) for k in ["optimal", "optimal_inaccurate"]
    ) == len(d)
    account = audit.check(q, u, meta, arm)
    nav, cost, borrow = account.nav, account.cost, account.borrow
    w = account.gross / (nav + cost)[:, None]
    nom = np.einsum("ti,tij,tj->t", w, S, w)
    stress = 100 * np.sqrt(ann * (nom + 0.02 * (sd * abs(w)).sum(1) ** 2))
    annual_nom = 100 * np.sqrt(ann * nom)
    bound = stress if arm in ("cov", "both") else annual_nom
    assert bound.max() < 10.01
    ret = account.returns
    dd[arm] = pd.Series(100 * (1 - nav / np.maximum.accumulate(nav)), index=d)
    rolling[arm] = ret.rolling(252).std() * np.sqrt(ann) * 100
    years[arm] = ret.groupby(ret.index.year).std().loc[2007:2022] * np.sqrt(ann) * 100
    rows.append(
        dict(
            arm=arm,
            **dict(zip(cols, account.metrics, strict=True)),
            nav_error=account.nav_error,
            metric_error=account.metric_error,
            avg_nominal=annual_nom.mean(),
            avg_stress=stress.mean(),
            max_bound=bound.max(),
            spread_pct=100 * ann * (cost / nav).mean(),
            short_fee_pct=100 * ann * (-borrow / nav).mean(),
            rolling_above_10=(rolling[arm].dropna() > 10).mean(),
            rolling_mae=(rolling[arm] - 10).abs().mean(),
            years_above_10=(years[arm] > 10).sum(),
            peak_dd_date=dd[arm].idxmax().date(),
        )
    )
a = pd.DataFrame(rows).set_index("arm")
for key, data in [
    ("summary", a),
    ("rolling", pd.DataFrame(rolling).dropna()),
    ("years", pd.DataFrame(years)),
    ("drawdowns", pd.DataFrame(dd)),
]:
    out = E / (key + ".csv")
    if "--check" in sys.argv:
        old = pd.read_csv(out, index_col=0, parse_dates=key in ("rolling", "drawdowns"))
        assert list(old.columns) == list(data.columns) and list(
            map(str, old.index)
        ) == list(map(str, data.index))
        for col in data:
            if col == "peak_dd_date":
                assert old[col].tolist() == list(map(str, data[col]))
            else:
                np.testing.assert_allclose(old[col], data[col], atol=1e-8, rtol=1e-8)
    else:
        data.to_csv(out)
print(a.T.to_string())
