from common import R, T, b, pd, tu
from refit import Window

p, s, rf, v = b.load_data()
o = pd.read_csv(T / "tuning_results.csv", index_col=0)
path = o.iloc[:, :5]


def extract(a, n):
    out = {}
    for name, func in [
        ("sharpe", tu.sharpes),
        ("vola", tu.risks),
        ("lev", tu.leverages),
        ("turn", lambda a, n: tu.turnovers(a, p, n)),
    ]:
        out[name + "_train"], out[name + "_test"] = func(a, n)
    return out


def window(N):
    ix = slice(3750, 3750 + N)
    return Window(p.iloc[ix], s.iloc[ix], v.iloc[ix], rf.iloc[ix])


W = window(1250)
memo = {}
for step, g in path.iterrows():
    key = tuple(g)
    if key not in memo:
        a = W.run(key)
        memo[key] = extract(a, 250)
        print(step, memo[key], flush=True)
        if step == 1:
            print("245", extract(a, 245))
out = pd.DataFrame([memo[tuple(g)] for _, g in path.iterrows()], index=path.index)
out.to_csv(R / "path2.csv")
print((out - o[out.columns]).abs().max())
W = window(1255)
d = []
for j in [1, 45]:
    a = W.run(tuple(path.loc[j]))
    d.append(extract(a, 250))
print("paper dates", W.idx[[0, -251, -250, -1]], d)
pd.DataFrame(d, index=[1, 45]).to_csv(R / "paperdates2.csv")
