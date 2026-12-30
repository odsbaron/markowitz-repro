from common import R, b, cols, g0, metrics, names, params, pd
from refit import Window

p, s, rf, v = b.load_data()
w = Window(p.iloc[1250:], s.iloc[1250:], v.iloc[1250:], rf.iloc[1250:])
for i in [12, 13]:
    names.extend(["Graph gamma", "Full default check"] if i == 12 else [])
    g = params()
    g.gamma_turn *= 0.5
    if i == 12:
        # half the repository turnover penalty, matching Figure 1 in the evaluation sample
        values = g.loc[w.idx].values
        orig = w.solver.run

        def run(*args, original=orig):
            j = args[-1]
            return original(*args[:-1], next(j))

        w.solver.run = run
        try:
            res = w.run(iter(values))
        finally:
            w.solver.run = orig
    else:
        res = w.run(g0)
    print(i, metrics(res))
    pd.DataFrame(
        {
            "nav": res.portfolio_value,
            "cash": res.cash,
            "returns": res.portfolio_returns,
            "leverage": res.asset_weights.abs().sum(axis=1),
            "turnover": res.daily_turnover,
            "rf": rf.loc[res.history],
        }
    ).to_csv(R / f"daily{i}.csv")
    pd.Series(metrics(res), index=cols).to_csv(R / f"alt{i}.csv")
