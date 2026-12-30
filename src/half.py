import collections

from common import cp, gamma, names, params, record, target, tu

orig = cp.Problem.solve
counts = collections.Counter()


def solve(self, *args, **kw):
    val = orig(self, solver="CLARABEL")
    counts[self.status] += 1
    return val


cp.Problem.solve = solve
g = params()
g.gamma_turn *= 0.5
a = tu.run_soft_backtest(tu.full_markowitz, target, gamma(g))
names.extend(
    ["Paper gamma", "Saved half (cone)", "Default (cone)", "Saved half (CVXPY)"]
)
record(a, 14, counts)
