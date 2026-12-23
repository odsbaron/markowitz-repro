"""Independently recompute each strategy's cash flows and all Table 1 cells."""

from common import *

p, s, rf, v = b.load_data()
P = p.iloc[1750:-5]
S = s.loc[P.index].values
d = np.diff(p.index.values[1749:-5]) / np.timedelta64(1, "D")
r = rf.iloc[1749:-6].values
prevpx = p.iloc[1749:-6].values
rows = []
for i in range(9):
    if not (R / f"m{i}.json").exists():
        continue
    u = pd.read_csv(R / f"daily{i}.csv", index_col=0, parse_dates=True)
    q = pd.read_csv(R / f"positions{i}.csv.gz", index_col=0, parse_dates=True)
    assert (
        P.index.equals(u.index)
        and P.columns.equals(q.columns)
        and P.index.equals(q.index)
    )
    before = q.shift(fill_value=0.0).values
    cq = np.r_[1e6, u.cash.values[:-1]]
    interest = cq * ((1 + r) ** d - 1)
    borrow = (np.minimum(before, 0) * prevpx).sum(1) * ((1 + r + 0.05 / 360) ** d - 1)
    tr = (q.values - before) * P.values
    cost = (np.abs(tr) * S / 2).sum(1)
    cash = cq + interest + borrow - tr.sum(1) - cost
    gross = q.values * P.values
    nav = cash + gross.sum(1)
    er = np.abs(nav - u.nav.values) / u.nav.values
    cnt = len(nav)
    annual = cnt * 365.25 / (P.index[-1] - P.index[0]).days
    ret = np.diff(nav) / nav[:-1]
    excess = ret - rf.loc[P.index[1:]].values
    tv = abs(tr).sum(1) / 2 / nav
    lev = np.abs(gross).sum(1) / nav
    vals = [
        100 * np.mean(ret) * annual,
        100 * np.std(ret, ddof=1) * np.sqrt(annual),
        np.mean(excess) / np.std(excess, ddof=1) * np.sqrt(annual),
        tv[1:].sum() / cnt * annual,
        max(lev),
        100 * np.max(1 - nav / np.maximum.accumulate(nav)),
    ]
    meta = json.loads((R / f"m{i}.json").read_text())
    dif = max(abs(vals[j] - meta[c]) for j, c in enumerate(cols))
    assert max(er) < 1e-10 and dif < 1e-8 and len(nav) == 4436 and np.all(nav > 0)
    rows.append(
        [
            names[i],
            max(er),
            dif,
            (cost / nav).mean() * annual * 100,
            (-borrow / nav).mean() * annual * 100,
            lev.mean(),
            max(lev),
            P.index[np.argmax(lev)],
            P.index[np.argmax(1 - nav / np.maximum.accumulate(nav))],
        ]
    )
A = pd.DataFrame(
    rows,
    columns=[
        "strategy",
        "max_nav_relative_error",
        "max_metric_error",
        "annualized_spread_pct",
        "annualized_short_pct",
        "mean_gross",
        "max_gross",
        "max_gross_date",
        "trough_date",
    ],
)
if "--check" in sys.argv:
    old = pd.read_csv(R / "ledger.csv")
    assert list(old.strategy) == list(A.strategy)
    np.testing.assert_allclose(old.iloc[:, 1:7], A.iloc[:, 1:7], atol=1e-8, rtol=1e-8)
else:
    A.to_csv(R / "ledger.csv", index=False)
print(A.round(6).to_string(index=False))
