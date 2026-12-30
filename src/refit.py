"""Independent annual calibration. No author fit parameters are loaded."""

import collections
import sys
import time

from common import R, b, np, pd, target, tu, utils

# Initialize paths and thread limits before loading the numerical backend.
# isort: split
import clarabel as cl
import scipy.sparse as sp


class Cone:
    # variable order: w, abs(w), abs(trade), risk slack, turnover slack, leverage slack, neg cash
    def __init__(self, n):
        d = 3 * n + 4
        self.n = n
        w, x, z = np.split(np.eye(d)[: 3 * n], 3)
        r, t, l, c = np.eye(d)[-4:]
        u = w.sum(0)
        self.lin = np.vstack(
            [
                w,
                -w,
                u,
                -u,
                w - x,
                -w - x,
                w - z,
                -w - z,
                u - c,
                -c,
                -r,
                -t,
                -l,
                x.sum(0) - l,
                0.5 * z.sum(0) - t,
            ]
        )
        self.m = len(self.lin)
        self.b = np.r_[
            np.full(2 * n + 2, 0.0),
            np.zeros(4 * n),
            1.0,
            0.0,
            0.0,
            0.0,
            0.0,
            1.6,
            25 / 252,
            0.1 / np.sqrt(252),
            np.zeros(n + 1),
        ]
        self.b[2 * n : 2 * n + 2] = 1.05, 0
        self.A = sp.csc_matrix(
            np.vstack([self.lin, -r, np.triu(np.ones((n, n))) @ w, x.sum(0)])
        )
        self.ii = np.where((self.A.indices > self.m) & (self.A.indices <= self.m + n))[
            0
        ]
        self.jj = np.where(self.A.indices == self.m + n + 1)[0]
        self.idx = np.tril_indices(n)
        self.solver = None
        self.P = sp.csc_matrix((d, d))
        self.opts = cl.DefaultSettings()
        self.opts.verbose = False
        self.opts.max_threads = 1
        self.opts.presolve_enable = False
        self.opts.input_sparse_dropzeros = False
        self.cones = [cl.NonnegativeConeT(self.m), cl.SecondOrderConeT(n + 2)]
        self.counts = collections.Counter()

    def run(self, L, sig, m, rho, wp, spread, rf, g):
        n = self.n
        hold, trade, turn, lev, risk = g
        fee = hold * 0.00015
        q = np.r_[
            rf - m - fee,
            np.full(n, rho + fee),
            trade * spread / 2,
            risk,
            turn,
            lev,
            hold * rf,
        ]
        self.b[:n] = np.minimum(0.10, wp + 0.10)
        self.b[n : n * 2] = np.minimum(0.05, 0.1 - wp)
        self.b[4 * n + 2 : 5 * n + 2] = wp
        self.b[5 * n + 2 : 6 * n + 2] = -wp
        self.A.data[self.ii] = L[self.idx]
        self.A.data[self.jj] = np.sqrt(0.02) * sig
        if not self.solver:
            self.solver = cl.DefaultSolver(
                self.P, q, self.A, self.b, self.cones, self.opts
            )
        else:
            self.solver.update(q=q, A=self.A, b=self.b)
        sol = self.solver.solve()
        if str(sol.status) not in ["Solved", "AlmostSolved"]:
            self.solver = cl.DefaultSolver(
                self.P, q, self.A, self.b, self.cones, self.opts
            )
            sol = self.solver.solve()
        self.counts[str(sol.status)] += 1
        assert str(sol.status) in ["Solved", "AlmostSolved"], sol.status
        return np.array(sol.x[:n])


class Window:
    def __init__(self, p, s, v, rf):
        self.prices = p
        rets = p.pct_change().dropna()
        self.means = utils.synthetic_returns(p, 0.15, 5).shift(-1).values
        self.rho = np.quantile(abs(self.means), 0.20, axis=1)
        self.idx = p.index[500:-5]
        cov = (
            rets.ewm(halflife=125)
            .cov()
            .values.reshape((-1, p.shape[1], p.shape[1]))[499:-5]
        )
        self.L = np.linalg.cholesky(cov)
        self.sd = np.sqrt(np.diagonal(cov, axis1=1, axis2=2))
        self.price = p.values
        self.spread = s.values
        self.sprev = s.rolling(5).mean().shift().values
        self.days = p.index.to_series().diff().dt.days.values
        self.rf = rf.values
        self.solver = Cone(p.shape[1])

    def run(self, g):
        q = np.zeros(self.price.shape[1])
        cash = 1e6
        cc = []
        qq = []
        for j, t in enumerate(range(500, len(self.price) - 5)):
            p = self.price[t]
            v = cash + q @ p
            wp = q * p / v
            w = self.solver.run(
                self.L[j],
                self.sd[j],
                self.means[t],
                self.rho[t],
                wp,
                self.sprev[t],
                self.rf[t],
                g,
            )
            r = self.rf[t - 1]
            short = np.minimum(q, 0) @ self.price[t - 1]
            cash = cash * (1 + r) ** self.days[t] + short * (
                (1 + r + 0.05 / 360) ** self.days[t] - 1
            )
            dq = (w * (cash + q @ p) - q * p) / p
            cash -= dq @ p + abs(dq) @ (p * self.spread[t]) / 2
            q += dq
            cc.append(cash)
            qq.append(q.copy())
        return b.BacktestResult(
            pd.Series(cc, index=self.idx),
            pd.DataFrame(qq, index=self.idx, columns=self.prices.columns),
            target.risk_target,
            [],
        )


def fit(j):
    p, s, rf, v = b.load_data()
    start = 3750 if j == 21 else j * 250
    ix = slice(start, start + (1250 if j == 21 else 1000))
    P, S, V, F = [x.iloc[ix] for x in (p, s, v, rf)]
    W = Window(P, S, V, F)
    t = time.monotonic()
    k = 0

    def fast(*args, **kw):
        nonlocal k
        k += 1
        a = W.run(list(vars(kw["hyperparameters"]).values()))
        print(
            j,
            k,
            round(time.monotonic() - t, 2),
            tu.sharpes(a, 250 if j == 21 else 0),
            flush=True,
        )
        return a

    tu.run_soft_backtest = fast
    dic, best = tu.tune_parameters(
        tu.full_markowitz, P, S, V, F, train_len=500 if j == 21 else None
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
            row[name + "_train"], row[name + "_test"] = f(a, 250 if j == 21 else 0)
        row.update(
            trial=i,
            best=i == best,
            asof=P.index[-1],
            trial_SR=tu.sharpes(attempt, 250 if j == 21 else 0)[0],
        )
        rows.append(row)
    pd.DataFrame(rows).to_csv(R / f"fit{j}.csv", index=False)
    print(
        W.idx[0],
        W.idx[-1],
        W.idx[-251],
        W.idx[-250],
        best,
        vars(dic[best][0]),
        W.solver.counts,
    )


if __name__ == "__main__":
    fit(int(sys.argv[1]))
