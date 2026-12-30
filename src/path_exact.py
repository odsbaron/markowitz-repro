"""Replay every distinct parameter vector with original CVXPY expressions."""

import collections
import json
import sys

from common import R, T, b, cp, gamma, pd, target, tu

o = pd.read_csv(T / "tuning_results.csv", index_col=0)
path = o.iloc[:, :5]
unique = path.drop_duplicates()
if len(sys.argv) == 1:
    memo = {
        tuple(g): json.loads((R / f"candidate{i}.json").read_text())
        for i, g in unique.iterrows()
    }
    out = pd.DataFrame([memo[tuple(g)] for _, g in path.iterrows()], index=path.index)
    print("unique", len(unique), "max deviations", (out - o[out.columns]).abs().max())
    out.to_csv(R / "direct_example.csv")
elif sys.argv[1] == "list":
    print(*unique.index, sep="\n")
else:
    i = int(sys.argv[1])
    g = unique.loc[i]
    orig = cp.Problem.solve
    counts = collections.Counter()

    def solve(self, *args, **kw):
        val = orig(self, solver="CLARABEL")
        counts[self.status] += 1
        return val

    cp.Problem.solve = solve
    p, s, rf, v = b.load_data()
    ix = slice(3750, 5000)
    a = tu.run_soft_backtest(
        tu.full_markowitz,
        target,
        gamma(g.values),
        p.iloc[ix],
        s.iloc[ix],
        v.iloc[ix],
        rf.iloc[ix],
    )
    row = {}
    for name, func in [
        ("sharpe", tu.sharpes),
        ("vola", tu.risks),
        ("lev", tu.leverages),
        ("turn", lambda a, n: tu.turnovers(a, p, n)),
    ]:
        row[name + "_train"], row[name + "_test"] = func(a, 250)
    print(i, row, counts)
    (R / f"candidate{i}.json").write_text(json.dumps(row))
