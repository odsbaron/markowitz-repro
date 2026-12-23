"""Validate the short backtests, including post-trade accounting."""

from common import ROOT, b, pd, np, json

p = b.load_data()[0]
for arm in ("none", "mean", "cov", "both"):
    folder = ROOT / "extension" / arm
    run = json.loads((folder / "m0.json").read_text())
    assert run["n"] == 45 and run["status"].get("optimal", 0) == 45, run
    q = pd.read_csv(folder / "positions0.csv.gz", index_col=0, parse_dates=True)
    u = pd.read_csv(folder / "daily0.csv", index_col=0, parse_dates=True)
    assert q.index.equals(p.index[-50:-5]) and u.index.equals(q.index)
    assert q.columns.equals(p.columns) and q.shape == (45, 74)
    assert (
        np.isfinite(q.to_numpy()).all() and np.isfinite(u.nav).all() and u.nav.min() > 0
    )
    np.testing.assert_allclose(
        (q * p.loc[q.index]).sum(axis=1) + u.cash, u.nav, rtol=1e-10
    )
print("Smoke test passed: four arms, 180 optimal solves, NAV reconciled.")
