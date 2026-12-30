"""Shared vector illustrations. Render to Beamer panels or editable Office objects."""

import csv
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INK, GRAY, LIGHT = "1B2141", "465378", "DFE5F6"
BLUE, INDIGO, VIOLET = "23609C", "343589", "784189"
PALE, LILAC, WHITE = "EBEFFC", "F4EAF7", "FFFFFF"


def data(name):
    with (ROOT.parent / "evidence" / f"{name}.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


def baseline():
    return {r["arm"]: r for r in data("scaling") if r["seed"] == "1"}


def frontier(c):
    """Decorative contour lines on the title page, without numerical axes."""
    for k in range(8):
        points = []
        for x in range(0, 901, 6):
            z = x / 900
            points.append(
                (
                    x,
                    60
                    + (k - 3.5) * 9 * math.sin(math.pi * z)
                    - 25 * math.sin(2 * math.pi * z),
                )
            )
        c.line(
            points,
            (
                "343589",
                "686CB0",
                "9397C9",
                "B9BCDE",
                "DBBFDE",
                "C092C2",
                "9860A2",
                "784189",
            )[k],
            2.5,
        )
        if k in (0, 7):
            for j in [19, 60, 133] if k == 0 else [40, 93, 118]:
                c.dot(*points[j], 6, INDIGO if k == 0 else VIOLET)


def cone(c):
    # A cross-section of the norm constraint, in units of the risk limit.
    x, y, r = 48, 137, 115
    c.line([(x, y - r - 12), (x, y), (x + r + 35, y)], GRAY, 2)
    c.line(
        [(x + r * math.cos(a / 50), y - r * math.sin(a / 50)) for a in range(80)],
        INDIGO,
        3,
    )
    c.line([(x, y), (x + 0.8 * r, y)], BLUE, 6)
    c.line([(x + 0.8 * r, y), (x + 0.8 * r, y - 0.6 * r)], VIOLET, 6)
    c.line([(x, y), (x + 0.8 * r, y - 0.6 * r)], INDIGO, 3)
    c.dot(x + 0.8 * r, y - 0.6 * r, 6, INDIGO)
    for n, (color, label, val) in enumerate(
        [
            (BLUE, "Nominal risk", "8%"),
            (VIOLET, "Uncertainty term", "6%"),
            (INDIGO, "Stressed risk", "10%"),
        ]
    ):
        xp = 225 + 222 * n
        c.rect(xp, 24, 35, 5, color)
        c.label(xp, 56, label, 20, color, True, "left")
        c.label(xp, 101, val, 34, INK, True, "left")
    c.label(
        225,
        142,
        "Illustration in percentage points     8² + 6² = 10²",
        18,
        GRAY,
        False,
        "left",
    )


def resize(c):
    for n, (label, risk, parts) in enumerate(
        [("Original", "20%", (60, 40, 0)), ("Scaled", "10%", (30, 20, 50))]
    ):
        y = 44 + n * 53
        c.label(6, y, label, 22, INK, True, "left")
        x = 148
        for stock, value, color in zip(
            ("A", "B", "Cash"), parts, (INDIGO, VIOLET, LIGHT), strict=True
        ):
            if value:
                c.rect(x, y - 21, value * 6, 42, color)
                c.label(
                    x + value * 3,
                    y,
                    f"{stock}  {value}%",
                    20,
                    INK if color == LIGHT else WHITE,
                    True,
                )
                x += value * 6
        c.label(836, y, risk, 24, INDIGO, True)
    c.label(836, 8, "Stressed risk", 16, GRAY)


def timeline(c):
    c.rect(18, 63, 432, 22, PALE)
    c.rect(450, 63, 430, 22, LILAC)
    c.label(200, 25, "Estimate covariance through t", 21, INDIGO, True)
    c.label(670, 25, "Forecast uses five future returns", 21, VIOLET, True)
    c.line([(18, 74), (450, 74)], INDIGO, 3)
    c.line([(450, 74), (880, 74)], VIOLET, 3)
    c.line([(450, 41), (450, 95)], INK, 2)
    for j, x in enumerate([36, 116, 196, 276, 356, 450, 532, 614, 696, 778, 860]):
        c.dot(x, 74, 8 if j == 5 else 5, INDIGO if j < 5 else INK if j == 5 else VIOLET)
        if j >= 5:
            c.label(
                x,
                113,
                "t" if j == 5 else f"t + {j - 5}",
                19,
                INK if j == 5 else VIOLET,
                True,
            )
    c.label(193, 113, "125-row half-life", 19, GRAY)


def replication(c):
    table = data("replication")
    columns = ["Return", "Volatility", "Sharpe", "Turnover", "Leverage", "Drawdown"]
    rows = {
        "Equal weight": "Equal weight",
        "Basic Markowitz": "Basic",
        "Weight-limited": "Weight limit",
        "Leverage-limited": "Leverage limit",
        "Turnover-limited": "Turnover limit",
        "Robust": "Joint protection",
        "Markowitz++": "Markowitz++",
        "Tuned Markowitz++": "Annual replay",
    }
    matches = {
        (r["strategy"], r["metric"]): r["display_match"] == "True" for r in table
    }
    for col, metric in enumerate(columns):
        c.label(260 + col * 115, 18, metric, 18, INK, True)
    for i, (key, title) in enumerate(rows.items()):
        y = 52 + i * 32
        c.label(5, y, title, 20, INK, False, "left")
        for col, metric in enumerate(columns):
            x = 260 + col * 115
            ok = matches[key, metric]
            c.rect(x - 55, y - 14, 110, 28, PALE if ok else VIOLET)
            if ok:
                c.line([(x - 8, y), (x - 2, y + 6), (x + 8, y - 6)], BLUE, 3.4)
            else:
                c.line([(x - 6, y - 6), (x + 6, y + 6)], WHITE, 3.5)
                c.line([(x - 6, y + 6), (x + 6, y - 6)], WHITE, 3.5)
    c.label(245, 315, f"{sum(matches.values())} match after rounding", 20, INDIGO, True)
    c.label(
        665,
        315,
        f"{len(matches) - sum(matches.values())} differ at printed precision",
        20,
        VIOLET,
        True,
    )


def design(c):
    rows = baseline()
    for x, col, desc in [
        (365, "Covariance off", "Nominal risk"),
        (726, "Covariance on", "Stressed risk"),
    ]:
        c.label(x, 23, col, 23, INDIGO, True)
        c.label(x, 53, desc, 19, GRAY)
    for y, label, amount in [
        (126, "Mean off", "Zero penalty"),
        (249, "Mean on", "20th percentile"),
    ]:
        c.label(6, y - 14, label, 22, INDIGO, True, "left")
        c.label(6, y + 16, amount, 18, GRAY, False, "left")
    for x, y, key, title, col in [
        (365, 126, "none", "Neither", GRAY),
        (726, 126, "cov", "Covariance only", BLUE),
        (365, 249, "mean", "Mean only", INDIGO),
        (726, 249, "both", "Both", VIOLET),
    ]:
        c.rect(x - 170, y - 54, 340, 108, LILAC if key == "both" else PALE)
        c.rect(x - 170, y - 54, 6, 108, col)
        c.label(x, y - 23, title, 21, col, True)
        c.label(x, y + 16, f"{float(rows[key]['vol_pct']):.2f}%", 34, INK, True)


def month_ticks(rows):
    """Date anchors for both formats, including the end of the sample."""
    for idx in [*range(0, len(rows) - 1, 36), len(rows) - 1]:
        yield idx / (len(rows) - 1), rows[idx]["month"]


def drawdown(c):
    rows = data("drawdown")
    x0, x1 = 66, 854
    for loss in (0, 25, 50):
        y = 45 + loss * 2.16
        c.line([(x0, y), (x1, y)], LIGHT, 1.6)
        c.label(x0 - 10, y, f"{loss}%", 18, INK, False, "right")
    for fraction, date in month_ticks(rows):
        x = x0 + (x1 - x0) * fraction
        c.line([(x, 153), (x, 160)], GRAY, 1.5)
        c.label(x, 178, date, 18, INK)
    for key, label, col, x in (
        ("scaled_none", "Scaled basic", VIOLET, 45),
        ("cov", "Covariance only", BLUE, 450),
    ):
        values = [float(r[key]) for r in rows]
        j = values.index(max(values))
        pts = [
            (x0 + (x1 - x0) * k / (len(rows) - 1), 45 + v * 2.16)
            for k, v in enumerate(values)
        ]
        dashed = key == "cov"
        c.line(pts, col, 3.1, dashed=dashed)
        c.dot(*pts[j], 7, WHITE)
        c.dot(*pts[j], 5.6, col)
        c.line([(x, 16), (x + 36, 16)], col, 4, dashed=dashed)
        c.label(
            x + 46,
            16,
            f"{label}   {values[j]:.2f}% ({rows[j]['month']})",
            19,
            col,
            True,
            "left",
        )


def split_bars(c, *, budget):
    rows = baseline()
    start, span = 194, 522
    name1, name2 = (
        ("Nominal variance", "Uncertainty")
        if budget
        else ("Below target (U)", "Above target (O)")
    )
    for x, label, col in [(189, name1, BLUE), (480, name2, VIOLET)]:
        c.rect(x, 9, 19, 16, col)
        c.label(x + 28, 17, label, 18, col, True, "left")
    c.label(813, 17, "Nominal risk" if budget else "Total gap", 18, GRAY, True)
    for idx, (key, name) in enumerate(
        [("cov", "Covariance only"), ("both", "Joint protection")]
    ):
        r = rows[key]
        y = 60 + idx * 54
        c.label(1, y, name, 19, INK, True, "left")
        values = (
            ["nominal_variance_share_pct", "stress_addon_share_pct"]
            if budget
            else ["under_pp", "over_pp"]
        )
        x = start
        for field, color in zip(values, [BLUE, VIOLET], strict=True):
            v = float(r[field])
            width = span * v / (100 if budget else 2.1)
            c.rect(x, y - 21, width, 42, color)
            c.label(
                x + width / 2, y, f"{v:.2f}%" if budget else f"{v:.3f}", 19, WHITE, True
            )
            x += width
        total = (
            f"{float(r['nominal_pct']):.2f}%" if budget else f"{float(r['mae_pp']):.3f}"
        )
        c.label(813, y, total, 24, INK, True)


def repeat(c):
    c.line([(75, 43), (825, 43)], LIGHT, 5)
    for x, caption, detail, color in [
        (128, "Prior close", "Trade", INDIGO),
        (450, "Same prices and volumes", "Hold shares", VIOLET),
        (772, "Next distinct row", "Rebalance", INDIGO),
    ]:
        c.label(x, 15, caption, 19, color, True)
        c.dot(x, 43, 8, color)
        c.label(x, 74, detail, 19, INK)


def choice(c):
    seeds = sorted(data("scaling_mechanism"), key=lambda row: int(row["seed"]))
    c.label(450, 27, "What should the 10% budget achieve?", 28, INK, True)
    c.line([(450, 52), (450, 66), (218, 66), (218, 88)], INDIGO, 2.5)
    c.line([(450, 66), (682, 66), (682, 88)], VIOLET, 2.5)
    for x, caption, answer, detail, color in [
        (
            218,
            "Avoid overshoots",
            "Scaled basic",
            "No exceedances across ten seeds",
            INDIGO,
        ),
        (
            682,
            "Stay near the target",
            "Reoptimize",
            "Smaller gaps in both pairs",
            VIOLET,
        ),
    ]:
        c.dot(x, 88, 6, color)
        c.label(x, 116, caption, 21, color, True)
        c.label(x, 160, answer, 31, color, True)
        c.label(x, 197, detail, 19, GRAY)
    c.line([(15, 227), (885, 227)], LIGHT, 2)
    c.label(15, 255, "Joint protection vs. covariance only", 21, INK, True, "left")
    c.dot(512, 255, 9, VIOLET)
    c.label(529, 255, "Joint wins", 19, VIOLET, True, "left")
    c.dot(671, 255, 9, BLUE)
    c.dot(671, 255, 5.5, WHITE)
    c.label(688, 255, "Covariance wins", 19, BLUE, True, "left")
    for y, weight, label in [(300, 1, "Equal cost"), (349, 2, "Double excess cost")]:
        c.label(15, y, label, 21, INK, False, "left")
        wins = [float(row[f"net_saving_lambda{weight}_pp"]) > 0 for row in seeds]
        for j, winner in enumerate(wins):
            x = 287 + j * 41
            c.dot(x, y, 17, VIOLET if winner else BLUE)
            if not winner:
                c.dot(x, y, 13.5, WHITE)
            c.label(x, y, str(j + 1), 17, WHITE if winner else BLUE, True)
        c.label(891, y, f"Joint wins {sum(wins)}/10", 19, VIOLET, True, "right")


# The PDF index (1-based) is also the argument of the corresponding TeX macro.
PANELS = [
    (1, 120, frontier),
    (6, 160, cone),
    (7, 126, resize),
    (8, 133, timeline),
    (9, 336, replication),
    (10, 308, design),
    (12, 194, drawdown),
    (13, 142, lambda c: split_bars(c, budget=True)),
    (14, 142, lambda c: split_bars(c, budget=False)),
    (17, 94, repeat),
    (18, 378, choice),
]


class PdfCanvas:
    """Coordinates in slide points, with the origin at the upper left."""

    def __init__(self, ax):
        self.ax = ax

    def label(self, x, y, text, size, color=INK, bold=False, align="center"):
        self.ax.text(
            x,
            y,
            text,
            fontsize=size,
            ha=align,
            va="center",
            color="#" + color,
            fontweight="bold" if bold else "normal",
            zorder=4,
        )

    def line(self, points, color, width, *, dashed=False):
        x, y = zip(*points, strict=True)
        self.ax.plot(
            x,
            y,
            color="#" + color,
            lw=width,
            solid_capstyle="round",
            zorder=2,
            linestyle=(0, (3, 1.1)) if dashed else "-",
        )

    def dot(self, x, y, r, color):
        from matplotlib.patches import Circle

        self.ax.add_patch(Circle((x, y), r, fc="#" + color, ec="none", zorder=3))

    def rect(self, x, y, w, h, color):
        from matplotlib.patches import Rectangle

        self.ax.add_patch(Rectangle((x, y), w, h, fc="#" + color, ec="none"))


def export_pdf():
    import matplotlib as mpl
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.figure import Figure

    with (
        mpl.rc_context(
            {
                "pdf.fonttype": 42,
                "pdf.use14corefonts": False,
                "font.family": "DejaVu Sans",
                "path.simplify": False,
                "svg.fonttype": "path",
                "svg.hashsalt": "markowitz",
            }
        ),
        PdfPages(ROOT / "panels.pdf", metadata={"CreationDate": None}) as pdf,
    ):
        for page, height, render in PANELS:
            fig = Figure(figsize=(900 / 72, height / 72))
            ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 900), ylim=(height, 0))
            ax.set_axis_off()
            render(PdfCanvas(ax))
            pdf.savefig(fig)
            exports = {9: "replication.svg", 12: "drawdown.svg", 18: "risk-choice.svg"}
            if page in exports:
                path = ROOT.parent / "docs" / exports[page]
                fig.savefig(path, metadata={"Date": None})
                # Keep SVG paths on one line each for reviewable diffs.
                path.write_text(
                    re.sub(
                        r' d="([^"]+)"',
                        lambda m: ' d="' + " ".join(m[1].split()) + '"',
                        path.read_text(),
                    )
                )


if __name__ == "__main__":
    export_pdf()
