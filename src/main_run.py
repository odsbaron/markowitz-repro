import collections
import sys
import time

from common import R, b, cp, g0, gamma, names, np, params, pd, record, ta, target, tu

i = int(sys.argv[1])
start = time.monotonic()
original = cp.Problem.solve
cnt = collections.Counter()


def solve(self, *args, **kw):
    if args:
        args = args[1:]
    kw["solver"] = "CLARABEL"
    try:
        val = original(self, *args, **kw)
    except cp.SolverError:
        cnt["retry"] += 1
        val = original(
            self,
            *args,
            **kw,
            tol_gap_abs=1e-7,
            tol_gap_rel=1e-7,
            tol_feas=1e-7,
            max_iter=400,
        )
    cnt[self.status] += 1
    if sum(cnt.values()) % 500 == 0:
        print(i, cnt, round(time.monotonic() - start, 1), flush=True)
    return val


cp.Problem.solve = solve
if i <= 5:
    fs = [
        ta.equal_weights,
        ta.basic_markowitz,
        ta.weight_limits_markowitz,
        ta.leverage_limit_markowitz,
        ta.turnover_limit_markowitz,
        ta.robust_markowitz,
    ]
    idx = b.load_data()[0].index[1750:-5]
    annual = len(idx) * 365.25 / (idx[-1] - idx[0]).days
    a = b.run_backtest(fs[i], 0.10 / np.sqrt(annual) if i else 0)
elif i == 11:
    names.append("Paper gamma")
    a = tu.run_soft_backtest(
        tu.full_markowitz, target, gamma([1, 1, 0.0025, 0.0005, 0.05])
    )
elif i in (6, 7, 8):
    g = (
        [g0, params(), None][i - 6]
        if i != 8
        else pd.read_csv(R / "refit.csv", index_col=0, parse_dates=True)
    )
    a = tu.run_soft_backtest(tu.full_markowitz, target, gamma(g))
elif i == 9:
    p, s, rf, v = b.load_data()
    a = tu.run_hard_backtest(
        tu.solve_hard_markowitz,
        target,
        gamma([1, 1, 0, 0, 0]),
        p.iloc[:1750],
        s.iloc[:1750],
        v.iloc[:1750],
        rf.iloc[:1750],
    )
elif i == 10:
    import scaling_small as sc

    sc.initialize_problem(74, target.risk_target)
    cnt.clear()
    a = b.run_backtest(sc.parameter_scaling_markowitz, target.risk_target)
record(a, i, cnt)
