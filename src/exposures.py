"""New diagnostic. Recover pre-spread target weights from holdings; compute both risk definitions."""

from common import ROOT, R, b, names, np, pd, utils

p, s, rf, v = b.load_data()
p = p.iloc[1250:]
dates = p.index[500:-5]
h = len(dates) * 365.25 / (dates[-1] - dates[0]).days
mu = utils.synthetic_returns(p, 0.15, 5).shift(-1).loc[dates].values
S = (
    p.pct_change()
    .dropna()
    .ewm(halflife=125)
    .cov()
    .values.reshape((-1, p.shape[1], p.shape[1]))[499:-5]
)
sd = np.sqrt(np.diagonal(S, axis1=1, axis2=2))
x = np.linalg.solve(S, mu[..., None])[:, :, 0]
basic = x * 0.1 / np.sqrt(h * (x * mu).sum(1, keepdims=True))
rows = []
for i in range(9):
    q = pd.read_csv(R / f"positions{i}.csv.gz", index_col=0, parse_dates=True)
    a = pd.read_csv(R / f"daily{i}.csv", index_col=0, parse_dates=True)
    premkt = q.shift(fill_value=0).values * p.loc[dates].values
    before = a.cash.shift(fill_value=1e6).values + premkt.sum(1)
    cost = (
        abs(q.values - q.shift(fill_value=0).values)
        * p.loc[dates].values
        * s.loc[dates].values
        / 2
    ).sum(1)
    w = q.values * p.loc[dates].values / (a.nav.values + cost)[:, None]
    z = w - premkt / before[:, None]
    annual = h if i < 6 else 252
    var = np.einsum("ti,tij,tj->t", w, S, w) * annual
    extra = 0.02 * ((sd * abs(w)).sum(1)) ** 2 * annual
    wc = np.sqrt(var + extra) * 100
    risk = np.sqrt(var) * 100
    L = abs(w).sum(1)
    T = abs(z).sum(1) / 2
    d = pd.DataFrame(
        {
            "nominal_pct": risk,
            "worst_pct": wc,
            "gross": L,
            "turnover": T,
            "peak_trade": np.max(abs(z), axis=1),
            "min_weight": w.min(1),
            "max_weight": w.max(1),
            "cash": 1 - w.sum(1),
        },
        index=dates,
    )
    if i == 1:
        d["closed_form_max_abs_error"] = np.max(abs(w - basic), axis=1)
        print(
            "Basic max abs deviation, median/maximum",
            d.closed_form_max_abs_error.median(),
            d.closed_form_max_abs_error.max(),
        )
    d.to_csv(R / f"exposures{i}.csv")
    rows.append(
        [
            names[i],
            risk.mean(),
            wc.mean(),
            wc.max(),
            (wc > 10.01).sum(),
            (L > 1.6001).sum(),
            (T > 25 / 252 + 0.0001).sum(),
            risk.max(),
            L.max(),
            T.max(),
        ]
    )
df = pd.DataFrame(
    rows,
    columns=[
        "strategy",
        "mean_nominal_pct",
        "mean_worst_pct",
        "max_worst_pct",
        "days_wc_gt_10_01pct",
        "days_L_gt_1_6001",
        "days_T_gt_target_plus_1bp",
        "max_nominal_pct",
        "max_L",
        "max_T",
    ],
)
df.to_csv(ROOT / "comparison" / "risk_check.csv", index=False, encoding="utf-8-sig")
print(df.round(5).to_string(index=False))
