"""Vector graphics for the talk. Coordinates are in SVG view-box units."""

from datetime import date
from html import escape
from math import cos, sin, tau

BLUE = "#143dff"
PLUM = "#a32874"
INK = "#0b163b"
SLATE = "#485570"
GRID = "#c6d1e6"


def bowl():
    """Project a unit-disk paraboloid. A meridian is exactly a quadratic Bézier."""
    paths = []
    for i in range(21):
        x = 240 + 35 * i
        paths.append(f"M{x} 505l-218 174")
    for i in range(11):
        paths.append(f"M{240 - 21.8 * i:.1f} {505 + 17.4 * i:.1f}h700")
    floor = f'<path d="{"".join(paths)}" opacity=".20"/>'
    floor += "".join(
        f'<ellipse cx="481" cy="592" rx="{r}" ry="{r * 0.175:g}" opacity=".45"/>'
        for r in range(40, 321, 55)
    )
    # x = 481 + 60r² + 400r cos(t), y = 585 - 400r² + r(110sin(t) - 130cos(t)).
    rings = []
    for i in range(1, 29):
        r = i / 28
        rings.append(
            f'<ellipse transform="matrix(1 -.325 0 1 {481 + 60 * r * r:.1f} {585 - 400 * r * r:.1f})" '
            f'rx="{400 * r:.1f}" ry="{110 * r:.1f}" opacity="{0.36 if i < 28 else 0.86}"/>'
        )
    lines = []
    for i in range(96):
        t = i * tau / 96
        x, y = 400 * cos(t), 110 * sin(t) - 130 * cos(t)
        opacity = 0.6 if sin(t) >= 0 else 0.28
        lines.append(
            f'<path d="M481 585q{x / 2:.1f} {y / 2:.1f} {60 + x:.1f} {y - 400:.1f}" opacity="{opacity}"/>'
        )
    # Cross-section at a fixed second coordinate of -0.28, marking the point at 0.455.
    return f"""<svg viewBox="0 0 960 700" class="bowl" aria-hidden="true" fill="none" stroke="currentColor">
    <g class="floor">{floor}</g>
    <g class="meridians">{"".join(lines)}</g>
    <g class="rings">{"".join(rings)}</g>
    <path class="orbit trace" pathLength="1" d="M400.61 532.08Q621.04 559.22 924.99 29.4" stroke-width="4.5" stroke-linecap="round"/>
    <g class="marker appear" style="--delay:1.2s">
    <path d="M680.13 380.88V592H481" stroke-dasharray="3 4" stroke-width="2"/>
    <circle cx="680.13" cy="380.88" r="18" fill="currentColor" opacity=".09" stroke="none"/>
    <circle cx="680.13" cy="380.88" r="9" fill="currentColor"/></g></svg>"""


def svg(title, parts):
    return (
        f'<svg viewBox="0 0 820 350" role="img" aria-label="{escape(title)}" '
        f'fill="{INK}" font-size="21">{"".join(parts)}</svg>'
    )


def txt(x, y, label, anchor="start", color=INK, size=22, weight=400, step=1):
    return (
        f'<text data-from="{step}" x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" '
        f'fill="{color}" font-size="{size}" font-weight="{weight}">{escape(str(label))}</text>'
    )


def line(x1, y1, x2, y2, color=GRID, width=1, dash="none", step=1):
    return f'<line data-from="{step}" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>'


def group(parts, effect="appear", delay=0, step=1):
    return f'<g data-from="{step}" class="{effect}" style="--delay:{delay:.2f}s">{"".join(parts)}</g>'


def rect(x, y, width, height, color):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height}" fill="{color}"/>'


def dot(x, y, color):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="7" fill="{color}" stroke="white" stroke-width="2"/>'


def vol_bars(d):
    parts = []
    for v in (0, 5, 10, 15):
        x = 216 + 34 * v
        parts.extend((line(x, 48, x, 294), txt(x, 327, f"{v}%", "middle", SLATE)))
    for i, (label, value, color) in enumerate(
        [
            ("Forecast limit", 10, SLATE),
            ("Basic portfolio", d["vol"]["none"], BLUE),
            ("Joint protection", d["vol"]["both"], PLUM),
        ]
    ):
        y = 80 + 89 * i
        end = 216 + 34 * value
        parts.append(txt(195, y + 8, label, "end", size=24, step=i + 1))
        parts.append(
            group([rect(216, y - 23, end - 216, 46, color)], "bar-x", step=i + 1)
        )
        parts.append(
            group(
                [
                    txt(
                        max(end + 12, 568),
                        y + 8,
                        f"{value:.2f}%",
                        "start",
                        color,
                        24,
                        600,
                    )
                ],
                delay=0.42,
                step=i + 1,
            )
        )
    parts.append(line(556, 36, 556, 294, INK, 2, "6 5"))
    return svg(
        "10% annual forecast limit versus realized volatility for the basic and jointly protected portfolios.",
        parts,
    )


def slope(d):
    v = d["vol"]

    def y(value):
        return 278 - 33 * (value - 8)

    parts = []
    for val in (8, 10, 12, 14):
        parts.extend(
            (
                txt(68, y(val) + 7, f"{val}%", "end", SLATE, 20),
                line(79, y(val), 760, y(val)),
            )
        )
    for x, label in [(185, "No covariance penalty"), (675, "Covariance protection")]:
        parts.extend((line(x, 26, x, 284), txt(x, 329, label, "middle", size=23)))
    for i, (start, end, label, color) in enumerate(
        [
            ("none", "cov", "No mean penalty", BLUE),
            ("mean", "both", "Mean penalty", PLUM),
        ]
    ):
        a, b = y(v[start]), y(v[end])
        parts.append(
            group(
                [line(185, a, 675, b, color, 4, "10 6" if i else "none")],
                "wipe",
                step=i + 1,
            )
        )
        tags = []
        for x, key, py, dy in [
            (185, start, a, 34 if i else -14),
            (675, end, b, -17 if i else 35),
        ]:
            tags.extend(
                (
                    dot(x, py, color),
                    txt(x, py + dy, f"{v[key]:.2f}%", "middle", color, 24, 700),
                )
            )
        tags.append(txt(436, 243 if i else 70, label, "middle", color, 23, 600))
        parts.append(group(tags, delay=0.45, step=i + 1))
    return svg(
        "Realized volatility declines as covariance protection is added. The lines cross.",
        parts,
    )


def drawdown(d):
    rows = d["months"]

    def x(i):
        return 65 + 731 * i / (len(rows) - 1)

    def y(val):
        return 15 + 5.42 * val

    parts = [
        '<defs><linearGradient id="shade" x2="0" y2="1"><stop stop-color="#143dff" stop-opacity=".12"/><stop offset="1" stop-color="#143dff" stop-opacity=".01"/></linearGradient></defs>'
    ]
    for val in range(0, 51, 10):
        parts.extend(
            (
                line(65, y(val), 796, y(val)),
                txt(54, y(val) + 7, f"{val}%", "end", SLATE, 19),
            )
        )
    for i in (0, 28, 64, 100, 136, 172, 204):
        parts.append(txt(x(i), 335, rows[i][0][:4], "middle", SLATE, 19))
    labels = []
    for k, color, key in [(2, BLUE, "Covariance only"), (1, PLUM, "Scaled basic")]:
        path = "M" + "L".join(
            f"{x(i):.2f} {y(row[k]):.2f}" for i, row in enumerate(rows)
        )
        solid = k == 2
        fill = f'<path d="{path}V15H65Z" fill="url(#shade)"/>' if solid else ""
        dash = "none" if solid else "8 5"
        parts.append(
            group(
                [
                    fill,
                    f'<path d="{path}" fill="none" stroke="{color}" stroke-width="3.1" stroke-linejoin="round" stroke-dasharray="{dash}"/>',
                ],
                "wipe",
                step=k,
            )
        )
        i = max(range(len(rows)), key=lambda idx: rows[idx][k])
        px, py = x(i), y(rows[i][k])
        tx, ty = (px + 39, py + 7) if solid else (px + 12, py - 91)
        dm = rows[i][0]
        stamp = date.fromisoformat(dm + "-01").strftime("%b %Y")
        anchor = "start"
        labels.append(
            group(
                [
                    line(px, py, tx - 6, ty - 6, color, 1.5),
                    dot(px, py, color),
                    txt(tx, ty, f"{rows[i][k]:.2f}%", anchor, color, 23, 700),
                    txt(tx, ty + 22, stamp, anchor, color, 18),
                ],
                delay=0.68,
                step=k,
            )
        )
        ly = 244 if solid else 277
        parts.extend(
            (
                line(562, ly, 615, ly, color, 3.5, dash, step=k),
                txt(629, ly + 7, key, size=20, step=k),
            )
        )
    parts.extend(labels)
    return svg(
        f"Monthly drawdowns from September 2006 to September 2023. Losses increase downward. Covariance only reached {max(r[2] for r in rows):.2f}% and scaled basic reached {max(r[1] for r in rows):.2f}%.",
        parts,
    )


def contributions(d, risk):
    parts = []
    labels = ["Nominal variance", "Uncertainty"] if risk else ["Shortfall", "Overshoot"]
    for x, c, label in zip([40, 409], [BLUE, PLUM], labels, strict=True):
        parts.extend((rect(x, 18, 22, 22, c), txt(x + 33, 37, label, size=23)))
    for i, arm in enumerate(("cov", "both")):
        y = 116 + i * 136
        if risk:
            nominal, share = d["mechanism"][arm]
            a, b = 100 - share, share
            legend = f"{nominal:.2f}% nominal risk"
            scale = 7.42
        else:
            a, b = d["windows"]["252-1"][arm]
            legend = f"{a + b:.3f} pp total"
            scale = 742 / 2.1
        parts.extend(
            (
                txt(
                    39,
                    y - 15,
                    ["Covariance only", "Joint protection"][i],
                    size=24,
                    weight=600,
                    step=i + 1,
                ),
                txt(782, y - 15, legend, "end", SLATE, 22, step=i + 1),
            )
        )
        offset = 39
        for j, (value, c) in enumerate(((a, BLUE), (b, PLUM))):
            w = value * scale
            number = f"{value:.2f}%" if risk else f"{value:.3f}"
            parts.append(
                group(
                    [
                        rect(offset, y, w, 61, c),
                        txt(offset + w / 2, y + 40, number, "middle", "white", 25, 700),
                    ],
                    "wipe",
                    j * 0.22,
                    step=i + 1,
                )
            )
            offset += w
    return svg(
        "Variance shares and nominal risk"
        if risk
        else "Mean shortfall and overshoot in percentage points",
        parts,
    )


def execution(d):
    def x(value):
        return 303 + (value - 1.8) * 2160

    parts = []
    for t in (1.8, 1.85, 1.9, 1.95, 2):
        parts.extend(
            (
                line(
                    x(t),
                    28,
                    x(t),
                    295,
                    BLUE if t == 2 else GRID,
                    2 if t == 2 else 1,
                    "5 5",
                ),
                txt(x(t), 329, f"{t:.2f}", "middle", SLATE, 21),
            )
        )
    for i, (key, value) in enumerate(
        zip(
            (
                "Centered · Trade",
                "Centered · Hold",
                "Second moment · Trade",
                "Second moment · Hold",
            ),
            d["execution"],
            strict=True,
        )
    ):
        y = 58 + i * 69
        parts.append(txt(278, y + 7, key, "end", size=23, step=1 + i // 2))
        parts.append(
            group(
                [
                    line(x(value), y, x(2), y, "#b6c5ff", 6),
                    dot(x(value), y, BLUE),
                    txt(x(value) - 14, y + 7, f"{value:.3f}", "end", BLUE, 22, 700),
                ],
                delay=0.22 * (i % 2),
                step=1 + i // 2,
            )
        )
    return svg(
        "Four break-even penalties below the double-cost threshold at two.", parts
    )
