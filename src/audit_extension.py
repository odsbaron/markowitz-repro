"""Cash, risk, positions and paired diagnostics, computed independently of optimizer."""

from common import *

E = ROOT / "extension"
p, sp, rf, _ = b.load_data()
p = p.iloc[1250:]
d = p.index[500:-5]
ann = len(d) * 365.25 / (d[-1] - d[0]).days
P = p.loc[d].to_numpy()
prev = p.shift().loc[d].to_numpy()
S = (
    p.pct_change()
    .dropna()
    .ewm(halflife=125)
    .cov()
    .values.reshape((-1, p.shape[1], p.shape[1]))[499:-5]
)
sd = np.sqrt(np.diagonal(S, axis1=1, axis2=2))
nights = np.diff(p.index.values[499:-5]) / np.timedelta64(1, "D")
r = rf.shift().loc[d].to_numpy().reshape(-1)
rows = []
rolling = {}
years = {}
dd = {}
for arm in ["none", "mean", "cov", "both"]:
    folder = E / arm
    u = pd.read_csv(folder / "daily0.csv", index_col=0, parse_dates=True)
    q = pd.read_csv(folder / "positions0.csv.gz", index_col=0, parse_dates=True)
    meta = json.loads((folder / "m0.json").read_text())
    assert (
        len(d) == 4436
        and q.index.equals(d)
        and u.index.equals(d)
        and q.columns.equals(p.columns)
    )
    assert sum(
        meta["status"].get(k, 0) for k in ["optimal", "optimal_inaccurate"]
    ) == len(d)
    before = q.shift(fill_value=0).values
    tr = (q.values - before) * P
    cost = (abs(tr) * sp.loc[d].values * 0.5).sum(1)
    borrow = (np.minimum(before, 0) * prev).sum(1) * (
        (1 + r + 0.05 / 360) ** nights - 1
    )
    cash = (
        np.r_[1e6, u.cash.values[:-1]] * (1 + r) ** nights + borrow - tr.sum(1) - cost
    )
    gross = q.values * P
    nav = cash + gross.sum(1)
    e = np.max(abs(nav / u.nav.values - 1))
    assert min(nav) > 0 and e < 1e-10
    w = gross / (nav + cost)[:, None]
    nom = np.einsum("ti,tij,tj->t", w, S, w)
    stress = 100 * np.sqrt(ann * (nom + 0.02 * (sd * abs(w)).sum(1) ** 2))
    annual_nom = 100 * np.sqrt(ann * nom)
    bound = stress if arm in ("cov", "both") else annual_nom
    assert bound.max() < 10.01
    ret = pd.Series(nav, index=d).pct_change().iloc[1:]
    excess = ret - rf.loc[ret.index].to_numpy().reshape(-1)
    dd[arm] = pd.Series(100 * (1 - nav / np.maximum.accumulate(nav)), index=d)
    rolling[arm] = ret.rolling(252).std() * np.sqrt(ann) * 100
    years[arm] = ret.groupby(ret.index.year).std().loc[2007:2022] * np.sqrt(ann) * 100
    vals = [
        100 * ret.mean() * ann,
        100 * ret.std() * np.sqrt(ann),
        excess.mean() / excess.std() * np.sqrt(ann),
        (abs(tr).sum(1) / 2 / nav)[1:].sum() / len(nav) * ann,
        (abs(gross).sum(1) / nav).max(),
        dd[arm].max(),
    ]
    diff = max(abs(meta[k] - v) for k, v in zip(cols, vals))
    assert diff < 1e-8
    rows.append(
        dict(
            arm=arm,
            **dict(zip(cols, vals)),
            nav_error=e,
            metric_error=diff,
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
