from common import R, T, b, cp, gamma, pd, target, tu

# Fully retain the authors' CVXPY model and year selection. This cross-check
# holds the data fixed and replaces MOSEK with Clarabel only.
orig = cp.Problem.solve


def solve(self, *a, **kw):
    return orig(self, solver="CLARABEL")


cp.Problem.solve = solve
p, s, rf, v = b.load_data()
ix = slice(3750, 5000)
rows = []
for i in [1, 3, 45]:
    g = pd.read_csv(T / "tuning_results.csv", index_col=0).loc[i].values[:5]
    a = tu.run_soft_backtest(
        tu.full_markowitz,
        target,
        gamma(g),
        p.iloc[ix],
        s.iloc[ix],
        v.iloc[ix],
        rf.iloc[ix],
    )
    row = {"i": i}
    for name, func in [
        ("sharpe", tu.sharpes),
        ("vola", tu.risks),
        ("lev", tu.leverages),
        ("turn", lambda a, n: tu.turnovers(a, p, n)),
    ]:
        row[name + "_train"], row[name + "_test"] = func(a, 250)
    rows.append(row)
    print(row, flush=True)
    pd.DataFrame(rows).set_index("i").to_csv(R / "direct_example.csv")
