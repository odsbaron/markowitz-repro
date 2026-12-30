"""Generate vector plots and Office plot data from the same audited estimates."""

import json
import sys
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt

root = Path(__file__).resolve().parents[1]
src = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "evidence"
out = root / "report"
plots = {}
indigo, purple, blue, ink = "#343589", "#784189", "#23609c", "#25283f"
plt.rcParams.update(
    {
        "pdf.fonttype": 42,
        "font.size": 10,
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": "#b8bacb",
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.labelcolor": ink,
        "legend.frameon": False,
        "axes.axisbelow": True,
        "ytick.major.size": 0,
    }
)


def canvas(unit):
    fig, ax = plt.subplots(figsize=(6.95, 2.48))
    ax.grid(axis="y", lw=0.55, color="#dcdfeb")
    ax.set_ylabel(unit)
    return fig, ax


def save(name, categories, series):
    fig.savefig(
        out / (name + ".pdf"),
        bbox_inches="tight",
        pad_inches=0.055,
        metadata={"Title": name, "Subject": "Paired simulation, seed 1"},
    )
    plt.close(fig)
    plots[name] = {"categories": list(map(str, categories)), "series": series}


d = pd.read_csv(src / "contrasts.csv").query("seed == 1 and length == 252")
w = (
    pd.read_csv(src / "windows.csv")
    .query("seed == 1 and length == 252 and eta == 0.02 and percentile in (0,20)")
    .set_index("arm")
)
a = pd.read_csv(src / "annual.csv")
fig, ax = canvas("Weighted loss (pp)")
x = [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4]
series = {}
for i, (key, label, color) in enumerate(
    [("cov", "Covariance only", indigo), ("both", "Both", purple)]
):
    r = w.loc[key]
    series[label] = [r.under + v * r.over for v in x]
    ax.plot(x, series[label], color=color, ls="--" if i else "-", lw=1.8, label=label)
cross = d.query("percentile==20 and eta==0.02").lambda_star.item()
yc = w.loc["cov"].under + cross * w.loc["cov"].over
ax.plot(cross, yc, "o", ms=5, color=ink)
ax.annotate(
    r"$\lambda^* = $" + f"{cross:.3f}",
    xy=(cross, yc),
    xytext=(cross - 0.47, yc + 0.47),
    arrowprops={"arrowstyle": "-", "color": ink, "lw": 0.75},
    color=ink,
)
ax.set(
    xlim=(0, 4), ylim=(1.45, 3.35), xlabel=r"Relative cost of excess risk ($\lambda$)"
)
ax.legend(loc="upper left", fontsize=9)
save("asymmetric", x, series)

fig, ax = canvas("Interaction (pp)")
ax.vlines(a.year, 0, a.interaction, color="#b9c4db", lw=1.4)
for i, c in enumerate([indigo, purple]):
    block = a.iloc[i * 8 : i * 8 + 8]
    mean = block.interaction.mean()
    ax.scatter(block.year, block.interaction, color=c, s=23, zorder=3)
    ax.hlines(
        mean, block.year.min() - 0.38, block.year.max() + 0.38, color=c, ls="--", lw=1.2
    )
    ax.text(
        block.year.max() + 0.2,
        1.81,
        f"Mean {mean:.3f}",
        ha="right",
        color=c,
        fontsize=9.5,
    )
ax.set(
    xticks=list(a.year)[::2], ylim=(0, 2), xlim=(2006.5, 2022.5), xlabel="Calendar year"
)
save("annual", a.year, {"Interaction (pp)": a.interaction.tolist()})

if len(d) == 9:
    fig, ax = canvas("Interaction (pp)")
    series = {}
    for j, (pct, color) in enumerate(zip([10, 20, 30], [blue, indigo, purple])):
        grp = d[d.percentile == pct].sort_values("eta")
        label = f"{pct}th percentile"
        series[label] = grp.interaction.tolist()
        ax.plot(
            [0, 1, 2],
            grp.interaction,
            label=label,
            color=color,
            marker=["o", "s", "^"][j],
            lw=1.6,
            ms=5,
            ls=["--", "-", ":"][j],
            mfc="white" if j != 1 else color,
        )
    ax.set(
        xticks=[0, 1, 2],
        xticklabels=["0.01", "0.02", "0.04"],
        xlim=(-0.18, 2.18),
        xlabel="Covariance coefficient (η)",
    )
    ax.set_ylim(min(0, d.interaction.min() - 0.08), d.interaction.max() * 1.31)
    ax.legend(loc="upper left", ncol=3, fontsize=9)
    save("radii", ["0.01", "0.02", "0.04"], series)
(root / "presentation" / "series.json").write_text(
    json.dumps(plots, indent=2, ensure_ascii=False) + "\n"
)
