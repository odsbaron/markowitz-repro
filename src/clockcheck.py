import time

from common import R, b, cp, np, pd, target

# Initialize paths and thread limits before loading the numerical backend.
# isort: split
import scaling_small as sc
from cvxpy.reductions.solvers.conic_solvers.clarabel_conif import CLARABEL
from cvxpy.reductions.solvers.solving_chain import SolvingChain

# solver_stats may include cached setup on every call. Instrument two disjoint regions.
raw = CLARABEL.solve_via_data
apply = SolvingChain.apply
marks = []
dispatch = cp.Problem.get_problem_data


def measured(self, *a, **kw):
    t = time.perf_counter()
    out = raw(self, *a, **kw)
    marks[-1][1] = time.perf_counter() - t
    return out


def compile_measured(self, *a, **kw):
    t = time.perf_counter()
    out = dispatch(self, *a, **kw)
    marks.append([time.perf_counter() - t, 0.0])
    return out


CLARABEL.solve_via_data = measured
cp.Problem.get_problem_data = compile_measured
sc.initialize_problem(74, target.risk_target)
marks.clear()
a = b.run_backtest(sc.parameter_scaling_markowitz, target.risk_target)
z = pd.DataFrame(marks, columns=["cvxpy", "solver"], index=a.history)
z["other"] = np.array([t.total for t in a.timings]) - z.cvxpy - z.solver
z["stats_solver"] = [t.solver for t in a.timings]
z["stats_cvxpy"] = [t.cvxpy for t in a.timings]
print(z.agg(["sum", "min", "mean", "max"]))
assert z.shape[0] == 4436 and np.min(z.other) >= 0
z.to_csv(R / "wall.csv")
print(
    "nav rel difference",
    np.max(
        np.abs(a.portfolio_value.values / pd.read_csv(R / "daily10.csv").nav.values - 1)
    ),
)
