from common import REPO, ROOT, R, b, np, params, pd, utils

p, s, rf, v = b.load_data()
print("rowcount", len(p), p.index[[0, -1]], p.shape)
Y = pd.read_csv(ROOT / "reference/fig1.csv", index_col=0, parse_dates=True)
A = params().loc[Y.index]
print(Y[(Y.gamma_leverage / A.gamma_leverage - 1).abs() > 1e-3].iloc[::249])
a = pd.read_csv(R / "duals.csv", index_col=0)
print(a.quantile(0.7), a.max() * 0.25)
rows = []
for start in [0, 1250]:
    x = p.iloc[start:]
    signal = utils.synthetic_returns(x, 0.15, 5).shift(-1)
    for burn in [0, 500]:
        for k in [1, 5]:
            r = (
                x.pct_change(k).shift(-k)
                if k == 1
                else x.pct_change().rolling(k).mean().shift(-k)
            )
            match = signal.iloc[burn:-5] * r.iloc[burn:-5] > 0
            m = match.mean() * 100
            rows.append(
                [
                    start,
                    burn,
                    k,
                    m.mean(),
                    m.min(),
                    m.max(),
                    r.iloc[burn:-5].corrwith(signal.iloc[burn:-5]).mean(),
                ]
            )
z = pd.DataFrame(rows, columns=["start", "burn", "days", "mean", "min", "max", "corr"])
print(z)
z.to_csv(R / "signal.csv", index=False)
details = []
for start in [0, 1250]:
    x = p.iloc[start:]
    pred = utils.synthetic_returns(x, 0.15, 5).shift(-1)
    for burn in [0, 500]:
        A = pred.iloc[burn:-5]
        r = x.pct_change().shift(-1).loc[A.index]
        for rule, d in [
            ("nonnegative", (A >= 0) == (r >= 0)),
            ("positive", (A > 0) == (r > 0)),
            ("omit0", (A * r > 0).where(r != 0)),
        ]:
            m = d.mean() * 100
            details.append(
                (start, burn, rule, m.mean(), m.min(), m.max(), (r == 0).mean().mean())
            )
print(pd.DataFrame(details))
pd.DataFrame(
    details, columns=["start", "burn", "rule", "mean", "min", "max", "zero_fraction"]
).to_csv(R / "direction.csv", index=False)
# Match the exact diagnostic at the end of the authors' utils.py, including edge NaNs.
x = pd.read_csv(REPO / "data/prices.csv", index_col=0, parse_dates=True)
pred = utils.synthetic_returns(x, 0.15, 5)
real = x.pct_change()
valid = real.notna() & pred.notna()
hits = np.sign(pred - real.mean()) == np.sign(real - real.mean())
audit = pd.DataFrame(
    {"script_pct": hits.mean() * 100, "valid_only_pct": hits.where(valid).mean() * 100}
)
print(audit.describe())
audit.to_csv(R / "direction_author.csv")
x = x.loc[:"2023-09-22"]
real = x.pct_change()
pred = utils.synthetic_returns(x, 0.15, 5)
audit["paper_end_pct"] = (
    np.sign(pred - real.mean()) == np.sign(real - real.mean())
).mean() * 100
audit = audit.astype(float)
print(audit.describe())
audit.to_csv(R / "direction_author.csv")
