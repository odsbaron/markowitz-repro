import collections
import json
import sys

from common import R, b, cols, cp, g0, gamma, metrics, np, params, ta, target, tu

i = int(sys.argv[1])
orig = cp.Problem.solve
counts = collections.Counter()


def solve(self, *a, **kw):
    try:
        val = orig(
            self,
            solver="CLARABEL",
            tol_gap_abs=1e-10,
            tol_gap_rel=1e-10,
            tol_feas=1e-10,
            max_iter=350,
        )
    except cp.SolverError:
        counts["retry"] += 1
        val = orig(self, solver="CLARABEL")
    counts[self.status] += 1
    return val


cp.Problem.solve = solve
if i in [4, 5]:
    idx = b.load_data()[0].index[1750:-5]
    annual = len(idx) * 365.25 / (idx[-1] - idx[0]).days
    a = b.run_backtest(
        [ta.turnover_limit_markowitz, ta.robust_markowitz][i - 4],
        0.10 / np.sqrt(annual),
    )
else:
    a = tu.run_soft_backtest(
        tu.full_markowitz, target, gamma(g0 if i == 6 else params())
    )
print(counts, metrics(a))
(R / f"tight{i}.json").write_text(
    json.dumps(dict(status=dict(counts), **dict(zip(cols, metrics(a)))), indent=2)
)
