from common import R, b, g0, np, params, pd

index = b.load_data()[0].index
keys = ["gamma_hold", "gamma_trade", "gamma_turn", "gamma_leverage", "gamma_risk"]
g = pd.DataFrame(index=index, columns=keys, dtype=float)
g.iloc[0] = g0
rows = []
for i in range(21):
    t = pd.read_csv(R / f"fit{i}.csv")
    h = t[t.best].iloc[0]
    date = index[999 + i * 250]
    assert str(date.date()) == h["asof"]
    g.loc[date] = h[keys].astype(float)
    rows.append([i, date, len(t), h.trial, *h[keys], h.sharpe_train])
g = g.ffill()
g.to_csv(R / "refit.csv")
f = pd.DataFrame(rows, columns=["window", "date", "trials", "best", *keys, "SR_train"])
f.to_csv(R / "windows.csv", index=False)
print(f.to_string(index=False))
print("parameter equality count", np.isclose(g.loc[f.date], params().loc[f.date]).sum())
