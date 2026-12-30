import hashlib
import json
import subprocess

import pymupdf as pdf

from common import INPUTS, REPO, ROOT, T, cols, names, np, params, pd

D = ROOT / "reference"
paper = INPUTS / "paper.pdf"
doc = pdf.open(paper)


def lines(page, sz):
    page = doc[page - 1]
    return [
        np.array([a["items"][0][1]] + [i[2] for i in a["items"]])
        for a in page.get_drawings()
        if sz(len(a["items"]))
    ]


def translate(y, base, last, v1, v2):
    return v1 + (v2 - v1) * (y - base) / (last - base)


# End ticks measured from PDF vector strokes, coordinates in PDF points from upper left.
fig1 = lines(36, lambda n: n > 20)
refs = params()
# Published graph covers indices [1250,6190]. The graph is a simplified path with one plateau per calibration.
fig1dates = refs.index[1250:]
f1 = pd.DataFrame(index=fig1dates)
for line, c, y in zip(
    fig1,
    ["gamma_risk", "gamma_hold", "gamma_trade", "gamma_leverage", "gamma_turn"],
    [
        (228.20229, 113.77214, 0.04, 0.12),
        (240.71808, 106.62025, 0.4, 1.6),
        (428.15564, 288.49765, 0.6, 1.6),
        (422.56931, 296.98480, 0.0004, 0.0012),
        (594.70093, 472.05978, 0.0015, 0.004),
    ],
):
    xs = (line[:, 0] - line[0, 0]) / (line[-1, 0] - line[0, 0])
    # Sample in the middle of each fixed 250-session interval, away from vertical edges.
    codes = (np.arange(1250, len(refs)) + 1) // 250
    ix = np.minimum(6190, codes * 250 + 110)
    xx = (refs.index[ix] - fig1dates[0]).days / (fig1dates[-1] - fig1dates[0]).days
    f1[c] = translate(np.interp(xx, xs, line[:, 1]), *y)
f1 = f1[refs.columns]
f1.to_csv(D / "fig1.csv")
print("fig1 ratios vs repo", f1.div(refs.loc[f1.index]).agg(["min", "max"]))
fig2 = lines(37, lambda n: n == 44)
f2 = pd.DataFrame(index=range(1, 46))
for i, c in enumerate(["sharpe", "turn", "lev", "vola"]):
    y = [
        (331.57056, 194.24345, 3, 7),
        (331.41812, 193.01060, 20, 50),
        (512.87653, 375.54944, 1, 2),
        (513.17389, 377.95438, 0, 0.12),
    ][i]
    for j, z in enumerate(["train", "test"]):
        f2[c + "_" + z] = translate(fig2[i * 2 + j][:, 1], *y)
f2.to_csv(D / "fig2.csv")
print(
    "fig2 max disagreement with csv",
    (f2 - pd.read_csv(T / "tuning_results.csv", index_col=0)[f2.columns]).abs().max(),
)
fig3 = lines(38, lambda n: n == 17)
f3 = pd.DataFrame(index=range(2006, 2024))
for i, c in enumerate(["Return", "Volatility", "Sharpe"]):
    y = [
        (222.58359, 114.23813, -60, 80),
        (400.10083, 283.60150, 5, 40),
        (565.31366, 459.44116, -4, 6),
    ][i]
    for j, z in enumerate([7, 0, 1]):
        f3[str(z) + "_" + c] = translate(fig3[i * 3 + j][:, 1], *y)
print(f3.iloc[[0, -1]].T)
f3.to_csv(D / "fig3.csv")
fig4 = lines(39, lambda n: n == 8872)
f4 = pd.DataFrame(index=range(4436))
for a, c in zip(fig4, ["cvxpy", "solver", "other"]):
    f4[c] = translate(a[1:4437, 1] - a[:4436:-1, 1], 0, 321.92511 - 126.77347, 0, 0.06)
print("timing", f4.sum(), f4.min(), f4.sum().sum())
f4.to_csv(D / "fig4.csv")
# The two tables contain no OCR. Read the exact typeset cells using the supplied PDF.

txt = subprocess.check_output(["pdftotext", "-layout", str(paper), "-"]).decode()
raw = txt.split("Table 1: Back-test results")[0].rstrip().splitlines()[-8:]
df = pd.DataFrame(
    [[float(x.rstrip("%")) for x in row.split()[-6:]] for row in raw],
    columns=cols,
    index=names[:8],
)
print(df)
df.to_csv(D / "table1.csv")
raw = txt.split("Table 2: Average solve times")[0].rstrip().splitlines()[-9:]
pd.DataFrame(
    [row.replace(",", "").split() for row in raw], columns=["n", "k", "seconds"]
).to_csv(D / "table2.csv", index=False)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


(D / "sources.json").write_text(
    json.dumps(
        {
            str(p.relative_to(INPUTS)): digest(p)
            for p in [
                paper,
                *sorted(REPO.glob("data/*.csv")),
                *sorted(REPO.glob("experiments/*.py")),
                *sorted(T.glob("*.csv")),
            ]
        },
        ensure_ascii=False,
        indent=1,
    )
)
