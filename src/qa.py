from common import *


def table(n):
    return pd.read_csv(ROOT / "comparison" / (n + ".csv"))


for p, h in json.loads((ROOT / "reference/sources.json").read_text()).items():
    assert hashlib.sha256((INPUTS / p).read_bytes()).hexdigest() == h, p
t = table("T1")
assert len(t) == 48 and t.groupby("strategy").size().eq(6).all()
assert t[["paper", "local", "delta"]].notna().all().all()
assert np.allclose(t.local - t.paper, t.delta)
for j in [*range(1, 9), 10, 11, 14]:
    d = json.loads((R / f"m{j}.json").read_text())
    assert (
        d["n"] == 4436
        and d["status"].get("optimal", 0) + d["status"].get("optimal_inaccurate", 0)
        == 4436
    )
a = table("F1")
assert len(a) == 105 and a.paper_graph.count() == 100 and a.refit.count() == 105
win = pd.read_csv(R / "windows.csv")
assert len(win) == 21 and win.trials.sum() == sum(
    len(pd.read_csv(R / f"fit{i}.csv")) for i in range(21)
)
f = table("F2")
assert f[["paper_graph", "saved", "replay", "cvxpy_check"]].count().eq(360).all()
for k, file in [("independent_cvxpy", "direct_fit21"), ("independent_cone", "fit21")]:
    d = pd.read_csv(R / (file + ".csv"))
    assert f[k].count() == 8 * len(d) and d.best.sum() == 1
assert table("F3").query("strategy!='Refit'").delta.count() == 162
assert table("F4").shape[0] == 4436 and not table("F4").isna().any().any()
a = table("T2")
assert (
    a.repeats.tolist() == [30] * 7 + [1, 1]
    and a.optimal.sum() == 212
    and (a.local_s > 0).all()
)
assert len(table("T2_fit")) == 3
assert len(table("T1_config")) == 7
assert len(pd.read_csv(R / "ledger.csv")) == 9
assert len(table("risk_check")) == 9
print(
    "Source checksums OK. T1",
    t.display_match.sum(),
    "/ 48. F1-F4 checked. T2 n =",
    a.optimal.sum(),
)
