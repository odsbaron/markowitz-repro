"""Build the report's three vector figures from the four-condition simulation."""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import pandas as pd
from matplotlib import dates as md
from matplotlib import pyplot as plt

E = Path(sys.argv[1]) / "extension"
out = (
    Path(sys.argv[2])
    if len(sys.argv) > 2
    else Path(__file__).resolve().parent
)
plt.rcParams.update(
    {
        "font.size": 9.5,
        "font.family": "DejaVu Sans",
        "pdf.fonttype": 42,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.spines.left": False,
        "axes.edgecolor": ".6",
        "axes.linewidth": 0.55,
        "axes.axisbelow": True,
        "xtick.major.size": 2.6,
        "ytick.major.size": 0,
        "legend.frameon": False,
        "lines.linewidth": 1.15,
    }
)


def finish(fig, name, description):
    fig.savefig(
        out / (name + ".pdf"),
        bbox_inches="tight",
        pad_inches=0.05,
        metadata={
            "Title": name.title(),
            "Subject": description
            + " Source: simulation, extension/"
            + ("summary" if name == "profiles" else name)
            + ".csv.",
        },
    )
    plt.close(fig)


a = pd.read_csv(E / "summary.csv", index_col=0)
fig, axes = plt.subplots(1, 2, figsize=(6.42, 2.56))
for j, (ax, k, title, lim) in enumerate(
    zip(
        axes,
        ["Volatility", "Leverage"],
        ["(a) Annualized volatility (%)", "(b) Peak gross leverage (×)"],
        [(6.8, 16.3), (1, 11)],
    )
):
    ax.set_title(title, fontsize=9.8, loc="left", pad=8)
    for left, right, color, m, ls, label in [
        ("none", "cov", ".09", "o", "-", "No mean protection"),
        ("mean", "both", ".36", "s", "--", "Mean protection"),
    ]:
        v = a.loc[[left, right], k].values
        ax.plot(
            [0, 1],
            v,
            marker=m,
            ms=4.6,
            markerfacecolor="white" if left == "mean" else color,
            color=color,
            ls=ls,
            label=label,
        )
        for x, y in enumerate(v):
            high = (left == "none") != (k == "Volatility" and x == 1)
            ax.annotate(
                f"{y:.2f}",
                (x, y),
                xytext=(0, 6 if high else -6),
                textcoords="offset points",
                fontsize=8.8,
                ha="center",
                va="bottom" if high else "top",
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.35},
            )
    ax.set_xlim(-0.25, 1.25)
    ax.set_ylim(*lim)
    ax.set_xticks([0, 1], ["Off", "On"])
    ax.set_xlabel("Covariance protection", labelpad=3)
    ax.set_yticks(range(8, 17, 2) if not j else range(2, 11, 2))
    ax.grid(axis="y", lw=0.45, color=".86")
fig.subplots_adjust(wspace=0.27, top=0.91, bottom=0.30, left=0.055, right=0.99)
fig.legend(
    *axes[0].get_legend_handles_labels(),
    loc="lower center",
    bbox_to_anchor=(0.5, -0.045),
    ncol=2,
    fontsize=9,
)
finish(
    fig,
    "profiles",
    "Covariance protection reduces both realized volatility and peak leverage for each mean specification.",
)
for key in ["drawdowns", "rolling"]:
    a = pd.read_csv(E / (key + ".csv"), index_col=0, parse_dates=True)
    flag = key == "rolling"
    assert len(a) == (4184 if flag else 4436)
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(6.43, 3.7))
    for j, (ax, keys, title) in enumerate(
        zip(
            axes,
            [["none", "mean"], ["cov", "both"]],
            ["(a) Without covariance protection", "(b) With covariance protection"],
        )
    ):
        ax.set_title(title, loc="left", fontsize=9.8, pad=5)
        ax.set_ylim((3, 26) if flag else (-85, 4))
        ax.set_yticks([5, 10, 15, 20, 25] if flag else [-80, -60, -40, -20, 0])
        ax.set_ylabel("Volatility (%)" if flag else "Drawdown (%)", fontsize=9)
        ax.grid(axis="y", lw=0.4, color=".85")
        for idx, (k, ls, col, label) in enumerate(
            zip(
                keys,
                ["-", "--"],
                [".09", ".42"],
                ["No mean protection", "Mean protection"],
            )
        ):
            series = a[k] * (1 if flag else -1)
            ax.plot(a.index, series, ls=ls, color=col, lw=0.91, label=label)
            if not flag:
                peak = series.idxmin()
                loss = series.min()
                ax.plot(
                    peak,
                    loss,
                    marker="o",
                    ms=3.8,
                    color=col,
                    markeredgecolor="white",
                    markeredgewidth=0.45,
                )
                offset = [[(38, 18), (-24, 20)], [(47, -19), (-2, -19)]][j][idx]
                ax.annotate(
                    f"{loss:.2f}%",
                    (peak, loss),
                    xytext=offset,
                    textcoords="offset points",
                    fontsize=8.4,
                    ha="center",
                    va="center",
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5},
                    arrowprops={"arrowstyle": "-", "lw": 0.6, "color": ".2"},
                )
        if flag:
            ax.axhline(10, lw=1, ls=":", color=".18", label="10% target")
        ax.xaxis.set_major_locator(md.YearLocator(2))
        ax.xaxis.set_major_formatter(md.DateFormatter("%Y"))
        ax.margins(x=0.002)
        ax.tick_params(labelsize=8.6)
    fig.subplots_adjust(top=0.93, bottom=0.16, hspace=0.39, left=0.1, right=0.99)
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="lower center",
        bbox_to_anchor=(0.5, -0.016),
        ncol=3,
        fontsize=8.8,
        handlelength=2.4,
        columnspacing=1.3,
    )
    finish(
        fig,
        key,
        "Annualized trailing volatility with a 10% target, overlapping 252-return windows."
        if flag
        else "Daily drawdown relative to peak NAV. Dots identify each series minimum.",
    )
