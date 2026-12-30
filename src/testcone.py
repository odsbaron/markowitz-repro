from unittest.mock import patch

from common import R, b, cp, g0, gamma, np, pd, target, tu
from refit import Window

W = Window(*[a[15] for a in tu.yearly_data()])  # single calibration sample
# verify one-day weights on a range of fixed states and objectives
original_solve = cp.Problem.solve


def solve_clarabel(self, *args, **kwargs):
    return original_solve(self, solver="CLARABEL")


def objective(w, j, t, g, wprev):
    gh, gt, gu, gl, gr = g
    c = 1 - w.sum()
    risk = np.hypot(np.linalg.norm(W.L[j].T @ w), np.sqrt(0.02) * W.sd[j] @ abs(w))
    return (
        w @ W.means[t]
        + c * W.rf[t]
        - abs(w).sum() * W.rho[t]
        - gh * (0.0003 * np.maximum(-w, 0).sum() + W.rf[t] * max(-c, 0))
        - gt * W.sprev[t] @ abs(w - wprev) / 2
        - gu * max(abs(w - wprev).sum() / 2 - 25 / 252, 0)
        - gl * max(abs(w).sum() - 1.6, 0)
        - gr * max(risk - target.risk_target, 0)
    )


rows = []
for j in [0, 1, 117, 244, 482]:
    t = 500 + j
    n = 74
    wprev = np.random.default_rng(2 + j).normal(1 / n, 0.02, n)
    x = b.OptimizationInput(
        W.prices.iloc[t - 500 : t + 1],
        pd.Series(W.means[t]),
        W.L[j],
        W.sd[j],
        b.load_data()[1].loc[W.prices.index[t - 500 : t + 1]],
        wprev / W.price[t],
        1 - wprev.sum(),
        target.risk_target,
        W.rf[t],
    )
    for g in (g0, [0.64, 0.64, 0.0032, 0.0005, 0.04]):
        with patch.object(cp.Problem, "solve", solve_clarabel):
            a, c, prob, _ = tu.full_markowitz(x, gamma(g), target)
        v = W.solver.run(
            W.L[j], W.sd[j], W.means[t], W.rho[t], wprev, W.sprev[t], W.rf[t], g
        )

        author_value = objective(a, j, t, g, wprev)
        cone_value = objective(v, j, t, g, wprev)
        assert abs(author_value - prob.value) < 1e-10
        rows.append(
            [
                j,
                g[0],
                author_value,
                cone_value,
                abs(author_value - cone_value),
                abs(a - v).max(),
            ]
        )
D = pd.DataFrame(
    rows, columns=["j", "gamma_hold", "author_obj", "fast_obj", "gap", "max_w_diff"]
)
D.to_csv(R / "cone_check.csv", index=False)
print(D)
assert D.gap.max() < 2e-6
