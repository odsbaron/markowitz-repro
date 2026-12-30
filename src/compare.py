import json

from common import ROOT, R, T, cols, names, np, params, pd

D = ROOT / "reference"
C = ROOT / "comparison"
C.mkdir(exist_ok=True)


def read(path):
    return pd.read_csv(path, index_col=0)


def ds(path):
    return pd.read_csv(path, index_col=0, parse_dates=True)


def dump(d, name):
    d.to_csv(C / (name + ".csv"), encoding="utf-8-sig", index=False)


def obj(i):
    return json.loads((R / f"m{i}.json").read_text())


def metric(i):
    return [obj(i)[c] for c in cols]


def same(x, y, j):
    return f"{x:.{2 if j == 2 else 1}f}" == f"{y:.{2 if j == 2 else 1}f}"


def positions():
    ref = read(D / "table1.csv")
    rows = []
    for i in range(8):
        for j, c in enumerate(cols):
            x = ref.iloc[i, j]
            y = metric(i)[j]
            line = {
                "strategy": names[i],
                "metric": c,
                "unit": "%" if j in [0, 1, 5] else "ratio",
                "paper": x,
                "local": y,
                "delta": y - x,
                "display_match": same(x, y, j),
            }
            if i in [4, 5, 6, 7] and (R / f"tight{i}.json").exists():
                u = json.loads((R / f"tight{i}.json").read_text())[c]
                line.update(tight=u, tight_delta=u - x)
            if i == 7 and (R / "m8.json").exists():
                z = metric(8)[j]
                line.update(refit=z, refit_delta=z - x, refit_match=same(x, z, j))
            rows.append(line)
    tab = pd.DataFrame(rows)
    dump(tab, "T1")
    print("Table 1 matches:", int(tab.display_match.sum()))
    alts = []
    for i in [6, 7, 8, 11, 12, 13, 14]:
        if i not in [12, 13] and (R / f"m{i}.json").exists():
            a = metric(i)
        elif i in [12, 13]:
            a = read(R / f"alt{i}.csv").iloc[:, 0].values
        else:
            continue
        label = {
            6: "fixed repo",
            7: "saved repo",
            8: "independent annual calibration",
            11: "fixed paper",
            12: "saved repo with half turnover penalty",
            13: "fixed repo reduced cone",
            14: "saved half turnover penalty CVXPY",
        }[i]
        alts.append([i, label, *a])
    dump(pd.DataFrame(alts, columns=["id", "case", *cols]), "T1_config")
    z = ds(R / "duals.csv")
    dump(
        pd.DataFrame(
            [
                ["risk", z.Risk.quantile(0.7), 0.05, 0.05],
                ["leverage", z.Leverage.max() * 0.25, 0.0005, 0.0005],
                ["turnover", z.Turnover.quantile(0.7), 0.0025, 0.005],
            ],
            columns=["gamma", "from_duals", "paper", "script"],
        ),
        "calibration",
    )


def graph1():
    p = ds(D / "fig1.csv")
    u = ds(R / "refit.csv")
    a = params()
    dates = pd.DatetimeIndex(pd.to_datetime(pd.read_csv(R / "windows.csv").date))
    rows = []
    for dt in dates:
        for col in a:
            x = p.loc[max(dt, p.index[0]), col] if dt != dates[0] else np.nan
            y = a.loc[dt, col]
            z = u.loc[dt, col]
            rows.append(
                [
                    dt,
                    col,
                    x,
                    y,
                    z,
                    y - x,
                    z - x,
                    z - y,
                    np.isclose(y, z),
                    np.isclose(y, x, rtol=0.0001, atol=1e-9)
                    if np.isfinite(x)
                    else None,
                ]
            )
    f = pd.DataFrame(
        rows,
        columns=[
            "date",
            "parameter",
            "paper_graph",
            "saved",
            "refit",
            "saved_minus_graph",
            "refit_minus_graph",
            "refit_minus_saved",
            "equal_saved_refit",
            "equal_saved_graph",
        ],
    )
    print("Fig1", f.equal_saved_refit.sum(), f.equal_saved_graph.sum())
    dump(f, "F1")


def graph2():
    orig = read(D / "fig2.csv")
    path = read(R / "path2.csv")
    code = read(T / "tuning_results.csv")
    run = pd.read_csv(R / "fit21.csv").set_index("trial")
    direct = read(R / "direct_example.csv")
    exact = (
        run.iloc[:0]
        if not (R / "direct_fit21.csv").exists()
        else pd.read_csv(R / "direct_fit21.csv").set_index("trial")
    )
    rows = []
    for j in range(1, max(45, len(exact), len(run)) + 1):
        for col in orig:
            x, y, z, v, bv, cv = (
                frame.at[j, col] if j in frame.index else np.nan
                for frame in (orig, code, path, run, direct, exact)
            )
            rows.append(
                [j, col, x, y, z, v, bv, cv, y - x, z - x, v - x, bv - x, cv - x]
            )
    out = pd.DataFrame(
        rows,
        columns=[
            "step",
            "metric",
            "paper_graph",
            "saved",
            "replay",
            "independent_cone",
            "cvxpy_check",
            "independent_cvxpy",
            "saved_delta",
            "replay_delta",
            "cone_delta",
            "cvxpy_check_delta",
            "cvxpy_delta",
        ],
    )
    dump(out, "F2")
    print("Fig2 paper vs saved path and metric replay, max abs")
    print(
        out.groupby("metric")[["saved_delta", "replay_delta"]]
        .agg(lambda s: abs(s).max())
        .round(6)
    )


def graph3():
    f = read(D / "fig3.csv")
    rows = []
    for i in [0, 1, 7, 8]:
        if not (R / f"daily{i}.csv").exists():
            continue
        d = ds(R / f"daily{i}.csv")
        year = len(d) * 365.25 / (d.index[-1] - d.index[0]).days
        for yr, x in d.groupby(d.index.year):
            annual = len(x) * 365.25 / (x.index[-1] - x.index[0]).days
            a = x.nav.pct_change().dropna()
            e = a - x.rf.loc[a.index]
            common = [
                100 * a.mean() * annual,
                100 * a.std() * np.sqrt(annual),
                e.mean() / e.std() * np.sqrt(annual),
            ]
            y = x.returns.dropna()
            # Author plotting code computes a raw-return Sharpe for the tuned series only.
            v = (
                common
                if i < 2
                else [
                    y.mean() * year * 100,
                    y.std() * np.sqrt(year) * 100,
                    y.mean() / y.std() * np.sqrt(year),
                ]
            )
            for k in range(3):
                o = f.loc[yr, str(min(i, 7)) + "_" + cols[k]]
                rows.append(
                    [yr, names[i], cols[k], o, v[k], v[k] - o, common[k], common[k] - o]
                )
    g = pd.DataFrame(
        rows,
        columns=[
            "year",
            "strategy",
            "metric",
            "paper_graph",
            "local_graph_method",
            "delta",
            "common_excess_method",
            "common_delta",
        ],
    )
    dump(g, "F3")
    print(
        "Fig3 max abs",
        g.groupby(["strategy", "metric"])
        .delta.apply(lambda x: x.abs().max())
        .unstack(),
    )


def graph4():
    if not (R / "wall.csv").exists():
        return
    r = read(D / "fig4.csv")
    a = ds(R / "timing10.csv")
    w = ds(R / "wall.csv")
    r.index = a.index
    d = pd.DataFrame(index=a.index)
    sums = []
    for label, df in [
        ("paper", r),
        ("native", a),
        ("wall", w[["cvxpy", "solver", "other"]]),
    ]:
        for c in ["cvxpy", "solver", "other", "total"]:
            v = df.sum(axis=1) if c == "total" else df[c]
            d[label + "_" + c] = v
            sums.append(
                [
                    label,
                    c,
                    v.sum(),
                    v.mean() * 1000,
                    v.median() * 1000,
                    v.quantile(0.95) * 1000,
                    v.sum() / df.sum().sum() * 100,
                    (v < 0).sum(),
                ]
            )
    for c in ["cvxpy", "solver", "other", "total"]:
        d["delta_" + c] = d["wall_" + c] - d["paper_" + c]
    dump(d.rename_axis("date").reset_index(), "F4")
    u = pd.DataFrame(
        sums,
        columns=[
            "source",
            "component",
            "total_s",
            "mean_ms",
            "median_ms",
            "p95_ms",
            "share_pct",
            "negative_days",
        ],
    )
    dump(u, "F4_summary")
    print(u.round(3).to_string(index=False))


def bench():
    rows = []
    for row in pd.read_csv(D / "table2.csv").itertuples():
        n, k, o = row.n, row.k, row.seconds
        f = R / (f"scale_{n}_{k}.csv" if k != 500 else "big_50000_500_faer_4.csv")
        d = pd.read_csv(f)
        assert len(d) <= 30
        v = d.solver_sec.mean()
        rows.append(
            [
                n,
                k,
                o,
                len(d),
                v,
                v - o,
                v / o,
                d.solver_sec.median(),
                d.solver_sec.std(),
                d.wall_sec.mean(),
                (d.status == "optimal").sum(),
            ]
        )
    a = pd.DataFrame(
        rows,
        columns=[
            "n",
            "k",
            "paper_s",
            "repeats",
            "local_s",
            "delta_s",
            "ratio",
            "median_s",
            "std_s",
            "wall_s",
            "optimal",
        ],
    )
    dump(a, "T2")
    if list(a.repeats) == [30] * 7 + [1, 1]:
        X = np.column_stack([np.ones(len(a)), np.log(a.n), np.log(a.k)])

        def ols(v):
            y = np.log(v)
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            return [
                np.exp(b[0]),
                *b[1:],
                1 - np.sum((X @ b - y) ** 2) / np.sum((y - y.mean()) ** 2),
            ]

        fit = pd.DataFrame(
            [
                ["paper_full_grid", None, 0.79, 1.72, None],
                ["paper_9", *ols(a.paper_s)],
                ["local_9", *ols(a.local_s)],
            ],
            columns=["source", "a", "b", "c", "R2"],
        )
        dump(fit, "T2_fit")
        print(fit)


if __name__ == "__main__":
    positions()
    graph1()
    graph2()
    graph3()
    graph4()
    bench()
