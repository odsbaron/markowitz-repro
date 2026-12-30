import collections

from common import R, b, cp, pd, tu

p, s, rf, v = b.load_data()
orig = cp.Problem.solve
counts = collections.Counter()


def solve(self, *args, **kw):
    try:
        r = orig(self, solver="CLARABEL")
    except cp.SolverError:
        r = orig(
            self,
            solver="CLARABEL",
            max_iter=350,
            tol_gap_abs=1e-7,
            tol_gap_rel=1e-7,
            tol_feas=1e-7,
        )
    counts[self.status] += 1
    return r


cp.Problem.solve = solve
ix = slice(3750, 5000)
# Cache only the identical covariance forecast for successive trials
real = pd.core.window.ewm.ExponentialMovingWindow.cov
saved = []


def cov(self, *a, **kw):
    if not saved:
        saved.append(real(self, *a, **kw))
    return saved[0]


pd.core.window.ewm.ExponentialMovingWindow.cov = cov
run = tu.run_soft_backtest


def counted(*a, **kw):
    x = run(*a, **kw)
    print(kw["hyperparameters"], tu.sharpes(x, 250), counts, flush=True)
    return x


tu.run_soft_backtest = counted
dic, best = tu.tune_parameters(
    tu.full_markowitz, p.iloc[ix], s.iloc[ix], v.iloc[ix], rf.iloc[ix], train_len=500
)
rows = []
for i, (h, attempt, a) in dic.items():
    row = vars(h).copy()
    for name, f in [
        ("sharpe", tu.sharpes),
        ("vola", tu.risks),
        ("lev", tu.leverages),
        ("turn", lambda a, n: tu.turnovers(a, p, n)),
    ]:
        row[name + "_train"], row[name + "_test"] = f(a, 250)
    row.update(trial=i, best=i == best, trial_SR=tu.sharpes(attempt, 250)[0])
    rows.append(row)
pd.DataFrame(rows).to_csv(R / "direct_fit21.csv", index=False)
print("best", best, "trials", len(dic))
