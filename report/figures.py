"""Recreate the three monochrome report figures from extension/*.csv."""

from pathlib import Path
import sys
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt, dates as md
import pandas as pd

E = Path(sys.argv[1]) / "extension"
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
plt.rcParams.update(
    {
        "font.size": 10,
        "font.family": "DejaVu Sans",
        "pdf.fonttype": 42,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.linewidth": 0.65,
        "axes.axisbelow": True,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "legend.frameon": False,
        "lines.linewidth": 1.05,
    }
)


def finish(name):
    plt.savefig(out / (name + ".pdf"), bbox_inches="tight", pad_inches=0.05)
    plt.close()


a = pd.read_csv(E / "summary.csv", index_col=0)
fig, axes = plt.subplots(1, 2, figsize=(6.36, 2.4))
for j, (ax, k, lab, lim) in enumerate(
    zip(
        axes,
        ["Volatility", "Leverage"],
        ["(a) Annualized volatility (%)", "(b) Peak gross leverage (×)"],
        [(7, 16), (1, 11)],
    )
):
    ax.set_title(lab, fontsize=10, pad=10)
    for left, right, color, m, ls, label in [
        ("none", "cov", "black", "o", "-", "Without mean protection"),
        ("mean", "both", ".38", "s", "--", "With mean protection"),
    ]:
        v = a.loc[[left, right], k].values
        ax.plot(
            [0, 1],
            v,
            marker=m,
            ms=5,
            markerfacecolor="white" if left == "mean" else "black",
            color=color,
            ls=ls,
            label=label,
        )
        for x, y in enumerate(v):
            dy = (
                (6 if left == "none" else -13)
                if k == "Leverage" or not x
                else (-13 if left == "none" else 6)
            )
            ax.annotate(
                f"{y:.2f}",
                (x, y),
                xytext=(0, dy),
                textcoords="offset points",
                fontsize=9,
                ha="center",
            )
    ax.set_xlim(-0.27, 1.27)
    ax.set_ylim(*lim)
    ax.set_xticks([0, 1], ["Off", "On"])
    ax.set_xlabel("Covariance protection", labelpad=5)
    ax.set_yticks(range(8, 17, 2) if not j else range(2, 11, 2))
    ax.grid(axis="y", lw=0.4, color=".82")
fig.subplots_adjust(wspace=0.32, top=0.91, bottom=0.28, left=0.06, right=0.99)
fig.legend(
    *axes[0].get_legend_handles_labels(),
    loc="upper center",
    bbox_to_anchor=(0.5, 0.04),
    ncol=2,
    fontsize=9,
)
finish("profiles")
for key in ["drawdowns", "rolling"]:
    a = pd.read_csv(E / (key + ".csv"), index_col=0, parse_dates=True)
    flag = key == "rolling"
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(6.43, 3.65))
    for j, (ax, keys, title) in enumerate(
        zip(
            axes,
            [["none", "mean"], ["cov", "both"]],
            ["(a) Without covariance protection", "(b) With covariance protection"],
        )
    ):
        ax.set_title(title, loc="left", fontsize=10, pad=4)
        ax.set_ylim((3, 27) if flag else (-85, 4))
        ax.set_yticks([5, 10, 15, 20, 25] if flag else [-80, -60, -40, -20, 0])
        ax.set_ylabel("Volatility (%)" if flag else "Drawdown (%)", fontsize=9)
        ax.grid(axis="y", lw=0.4, color=".82")
        if flag:
            ax.axhline(10, lw=1.1, ls=":", color=".12", label="10% target")
        for k, ls, col, label in zip(
            keys,
            ["-", "--"],
            [".05", ".46"],
            ["Without mean protection", "With mean protection"],
        ):
            ax.plot(
                a.index,
                a[k] * (1 if flag else -1),
                ls=ls,
                color=col,
                lw=0.94,
                label=label,
            )
        ax.xaxis.set_major_locator(md.YearLocator(2))
        ax.xaxis.set_major_formatter(md.DateFormatter("%Y"))
        ax.margins(x=0.002)
        ax.tick_params(labelsize=9)
    fig.subplots_adjust(top=0.93, bottom=0.13, hspace=0.39, left=0.1, right=0.99)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.054),
        ncol=3,
        fontsize=8.7,
        handlelength=2.4,
        columnspacing=1.3,
    )
    finish(key)
