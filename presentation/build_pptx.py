"""Build editable PowerPoint slides from Portfolio_Risk.tex, with English presenter notes.

Requires Pandoc (native Office Math) and python-pptx. No external inputs or network calls.
"""

import io
import json
import math
import re
import subprocess
import zipfile
from pathlib import Path

from lxml import etree as ET
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import (
    XL_CHART_TYPE,
    XL_LABEL_POSITION,
    XL_LEGEND_POSITION,
    XL_MARKER_STYLE,
    XL_TICK_MARK,
)
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

root = Path(__file__).resolve().parent
tex = (root / "Portfolio_Risk.tex").read_text()
notes = json.loads((root / "notes.json").read_text())
frames = re.findall(r"\\begin\{frame\}(.*?)\\end\{frame\}", tex, re.DOTALL)
assert (
    len(frames) == 17 and len(notes) == 17 and sum(n["seconds"] for n in notes) == 900
)
C = RGBColor.from_string
ink = "18223C"
indigo = "243B96"
violet = "6339AD"
pale = "DFE7FF"
gray = "44516B"
lt = "D4D8E9"
white = "FFFFFF"
palette = {"Muted": gray, "Indigo": indigo, "Blue": "295AC5", "Violet": violet}
serif = "Times New Roman"
sans = "Arial"
left = PP_ALIGN.LEFT
center = PP_ALIGN.CENTER
right = PP_ALIGN.RIGHT
prs = Presentation()
prs.slide_width = Inches(40 / 3)
prs.slide_height = Inches(7.5)
prs.core_properties.title = re.search(r"\\title\{(.+)\}", tex)[1]
prs.core_properties.author = "Optimization Methods in Finance | Group review draft"
prs.core_properties.last_modified_by = "Group review"


def args(text):
    result = []
    level = 0
    for i, ch in enumerate(text):
        if ch == "{":
            if level == 0:
                start = i + 1
            level += 1
        elif ch == "}":
            level -= 1
            if level == 0:
                result.append(text[start:i])
    assert level == 0
    return result


def commands(frame, cmd):
    return [args(l) for l in frame.splitlines() if l.startswith("\\" + cmd + "{")]


numbers = {label: str(i) for i, (_, label) in enumerate(commands(tex, "Eq"), 1)}
assert len(numbers) == len(commands(tex, "Eq")) == 8


def plain(t):
    t = re.sub(r"\\eqref\{eq:(\w+)\}", lambda x: "(" + numbers[x[1]] + ")", t)
    t = re.sub(r"\\(?:textup|bld)\{([^{}]+)\}", r"\1", t)
    return (
        t.replace(r"\%", "%")
        .replace(r"\&", "&")
        .replace("--", "–")
        .replace(r"\(\times\)", "×")
    )


def fill(f, c):
    f.solid()
    f.fore_color.rgb = C(c)


def block(x, y, w, h, c=None):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(x), Pt(y), Pt(w), Pt(h))
    sh.line.fill.background()
    sh.shadow.inherit = False
    if c:
        fill(sh.fill, c)
    else:
        sh.fill.gradient()
        sh.fill.gradient_angle = 0
        stops = sh.fill.gradient_stops
        stops[0].color.rgb = C(indigo)
        stops[1].color.rgb = C(violet)
    return sh


def run(p, t, sz, color=ink, bold=False, font=serif, italic=False):
    r = p.add_run()
    r.text = t
    r.font.name = font
    r.font.size = Pt(sz)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = C(color)
    ea = OxmlElement("a:ea")
    ea.set("typeface", "Kaiti SC")
    r._r.get_or_add_rPr().append(ea)
    return r


def box(
    x,
    y,
    w,
    h,
    t="",
    sz=21,
    c=ink,
    bold=False,
    font=serif,
    align=left,
    italic=False,
    anchor=MSO_ANCHOR.MIDDLE,
):
    sh = s.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    f = sh.text_frame
    f.margin_top = f.margin_bottom = f.margin_left = f.margin_right = 0
    f.word_wrap = True
    f.auto_size = MSO_AUTO_SIZE.NONE
    f.vertical_anchor = anchor
    p = f.paragraphs[0]
    p.alignment = align
    p.space_after = p.space_before = Pt(0)
    p.line_spacing = 1.03
    if t:
        run(p, plain(t), sz, c, bold, font, italic)
    return p


def notes_for(i, src):
    if i <= len(notes):
        a = notes[i - 1]
        s.notes_slide.notes_text_frame.text = (
            f"Speaker {a['speaker']}  /  {a['seconds']} seconds\n\n{a['text']}\n\n{src}"
        )
    else:
        s.notes_slide.notes_text_frame.text = (
            "References for questions. The timed presentation ends on slide 17."
        )


def slide():
    global s
    s = prs.slides.add_slide(prs.slide_layouts[6])
    fill(s.background.fill, white)


def head(i, f):
    section, title, src = commands(f, "Head")[0]
    slide()
    block(0, 0, 960, 96.6)
    for j, (x, lab) in enumerate(
        zip(
            [48, 193, 377, 561, 745],
            ["Theory", "Replication", "Experiment", "Discussion", "References"],
        ),
        1,
    ):
        active = j == int(section)
        box(x, 7, 140, 24, lab, 14, white if active else pale, active, sans)
        if active:
            block(x, 34, 31, 1.7, white)
    box(46, 43, 888, 43, title, 32, white, True)
    block(48, 496, 864, 0.8, lt)
    box(48, 501, 833, 28, src, 13.4, gray, False, sans)
    box(859, 500, 53, 30, str(i), 15, indigo, True, sans, right)
    notes_for(i, plain(src))


def opening():
    slide()
    block(0, 0, 960, 540)
    for j in range(16):
        radius = 96 + j * 21
        pts = []
        for k in range(1025):
            a = k * 2 * math.pi / 1024
            u, v = radius * math.cos(a), 0.48 * radius * math.sin(a)
            x = 954 + 0.559 * u - 0.829 * v
            y = 312 - 0.829 * u - 0.559 * v
            if 1 < x < 959 and 1 < y < 539:
                pts.append((x, y))
            elif pts:
                if len(pts) > 3:
                    path = s.shapes.build_freeform(*[Pt(n) for n in pts[0]])
                    path.add_line_segments(
                        [(Pt(x), Pt(y)) for x, y in pts[1:]], close=False
                    )
                    arc = path.convert_to_shape()
                    arc.fill.background()
                    arc.line.width = Pt(0.55)
                    arc.line.color.rgb = C("8565B8")
                pts = []
    box(58, 49, 840, 29, "OPTIMIZATION METHODS IN FINANCE", 16, pale, True, sans)
    block(58, 90, 842, 1, "B4B7E6")
    box(
        56,
        117,
        848,
        144,
        "Mean and Covariance Uncertainty\nin Robust Portfolio Optimization",
        44,
        white,
        True,
    )
    box(
        58,
        265,
        843,
        55,
        "A replication of Boyd et al. (2024) and a four-condition experiment",
        24,
        pale,
    )
    box(
        58,
        376,
        815,
        74,
        "HSBC Business School, Peking University\nModule 2, 2026–2027",
        19,
        white,
        False,
        sans,
    )
    box(
        58,
        479,
        820,
        30,
        "Group review draft    ·    AI-assisted research and writing",
        14,
        pale,
        False,
        sans,
    )
    notes_for(1, "Boyd et al. (2024)")


def cap(f):
    n, t = commands(f, "IrisCap")[0]
    p = box(48, 113, 878, 32)
    run(p, n + "    ", 17, indigo, True, sans)
    run(p, plain(t), 21, italic=True)


def finding(f):
    box(48, 424, 866, 64, commands(f, "Finding")[0][0], 21, indigo, True)


def note(f, y):
    p = box(48, y, 864, 44 if y < 376 else 38, anchor=MSO_ANCHOR.TOP)
    run(p, "Note. ", 17.2, gray, italic=True)
    run(p, plain(commands(f, "Note")[0][0]), 17.2, gray)


def table(f):
    i = int(commands(f, "IrisCap")[0][0].split()[-1])
    cap(f)
    body = f.split("\\Data{", 1)[1].split("\n}", 1)[0].split("\n", 1)[1]
    rows = [
        [plain(z.strip()) for z in v.split("&")]
        for v in body.replace("\\midrule", "").split("\\\\")
        if v.strip()
    ]
    widths = {
        1: [206, 219, 164, 132, 143],
        2: [204, 131, 193, 168, 168],
        3: [202, 229, 244, 189],
        4: [220, 220, 235, 189],
    }[i]
    row_height = {1: 34, 2: 39, 3: 39, 4: 32}[i]
    tb = s.shapes.add_table(
        len(rows), len(widths), Pt(48), Pt(154), Pt(864), Pt(len(rows) * row_height)
    ).table
    tb.first_row = tb.horz_banding = False
    for a, w in enumerate(widths):
        tb.columns[a].width = Pt(w)
    for k, row in enumerate(rows):
        assert len(row) == len(widths)
        for j, t in enumerate(row):
            cell = tb.cell(k, j)
            cell.margin_left = cell.margin_right = Pt(2)
            cell.margin_top = cell.margin_bottom = 0
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            fill(cell.fill, white)
            tc = cell._tc.get_or_add_tcPr()
            for side, show in [
                ("L", False),
                ("R", False),
                ("T", k == 0),
                ("B", k in (0, len(rows) - 1)),
            ]:
                line = OxmlElement("a:ln" + side)
                line.set("w", str(int(Pt(1.6 if (k > 0 or side == "T") else 1))))
                if show:
                    fll = OxmlElement("a:solidFill")
                    color = OxmlElement("a:srgbClr")
                    color.set("val", ink)
                    fll.append(color)
                    line.append(fll)
                else:
                    line.append(OxmlElement("a:noFill"))
                tc.insert(0, line)
            p = cell.text_frame.paragraphs[0]
            p.alignment = (
                left
                if j == 0 or (j == 1 and i in (1, 3))
                else center
                if i == 1 and j == 4
                else right
            )
            run(p, t, 19 if i == 3 else 20, indigo if not k else ink, not k)
    note(f, 161 + len(rows) * row_height)


def plot(f, i):
    cap(f)
    line = i == 12
    d = CategoryChartData()
    if line:
        d.categories = [str(i) for i in range(2007, 2023)]
        for name, pts in zip(
            ["Mean only", "Covariance only", "Both"], commands(f, "YearPlot")[0]
        ):
            vals = [
                round((float(y) - 0.57) / 0.129 + 5, 4)
                for y in re.findall(r",([\d.]+)\)", pts)
            ]
            assert len(vals) == 16
            d.add_series(name, vals)
        d.add_series("Target", [10] * 16)
        top = 25
        step = 5
        unit = "%"
    else:
        top, step, unit, bars = commands(f, "Bars")[0]
        unit = plain(unit)
        items = [v.split("/") for v in bars.split(",")]
        d.categories = [v[2] for v in items]
        d.add_series(
            "Annual turnover"
            if i == 15
            else "Maximum drawdown"
            if i == 13
            else "Annualized volatility",
            [float(v[1]) for v in items],
        )
    chart = s.shapes.add_chart(
        XL_CHART_TYPE.LINE if line else XL_CHART_TYPE.COLUMN_CLUSTERED,
        Pt(43),
        Pt(149),
        Pt(871),
        Pt(221),
        d,
    ).chart
    chart.has_title = False
    chart.has_legend = line
    ax = chart.value_axis
    ax.minimum_scale = 5 if line else 0
    ax.maximum_scale = float(top)
    ax.major_unit = float(step)
    ax.tick_labels.number_format = '0"' + unit + '"'
    ax.has_major_gridlines = True
    ax.major_gridlines.format.line.color.rgb = C(lt)
    ax.major_gridlines.format.line.width = Pt(0.7)
    for axis in [ax, chart.category_axis]:
        axis.tick_labels.font.name = sans
        axis.tick_labels.font.size = Pt(13 if line else 15)
        axis.tick_labels.font.color.rgb = C(ink)
        axis.major_tick_mark = axis.minor_tick_mark = XL_TICK_MARK.NONE
        axis.format.line.fill.background()
    if line:
        chart.legend.position = XL_LEGEND_POSITION.TOP
        chart.legend.include_in_layout = False
        chart.legend.font.name = sans
        chart.legend.font.size = Pt(14)
        for j, ser in enumerate(chart.series):
            ser.format.line.color.rgb = C([gray, palette["Blue"], violet, ink][j])
            ser.format.line.width = Pt(1.9)
            ser.smooth = False
            if j in (0, 3):
                ser.format.line.dash_style = (
                    MSO_LINE_DASH_STYLE.DASH if not j else MSO_LINE_DASH_STYLE.ROUND_DOT
                )
            if j == 2:
                ser.marker.style = XL_MARKER_STYLE.CIRCLE
                ser.marker.size = 6
                fill(ser.marker.format.fill, violet)
                ser.marker.format.line.color.rgb = C(violet)
    else:
        pl = chart.plots[0]
        pl.gap_width = 115 if len(items) > 2 else 185
        pl.has_data_labels = True
        dl = pl.data_labels
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.number_format = '0.00"' + unit + '"'
        dl.font.size = Pt(17)
        dl.font.bold = True
        dl.font.name = sans
        dl.font.color.rgb = C(ink)
        for point, item in zip(chart.series[0].points, items):
            fill(point.format.fill, palette[item[3]])
    note(f, 375)


def equation(formula, key):
    num = numbers[key]
    # Remove TeX alignment markers so other Office readers cannot print them.
    formula = formula.replace("&", "").replace(r"\bar r", r"\overline{r}")
    data = subprocess.check_output(
        ["pandoc", "-f", "markdown", "-t", "pptx", "-o", "-"],
        input=("$" + formula + "$").encode(),
    )
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        xml = ET.fromstring(z.read("ppt/slides/slide1.xml"))
    m = xml.find(".//{http://schemas.microsoft.com/office/drawing/2010/main}m")
    assert m is not None
    w, h, cy = {
        "basic": (635, 46, 207),
        "weights": (356, 69, 365),
        "mean": (470, 96, 248),
        "bound": (605, 54, 205),
        "risk": (532, 52, 369),
        "joint": (477, 151, 260),
        "forecast": (485, 87, 245),
        "soft": (475, 90, 245),
    }[key]
    p = box(480 - w / 2, cy - h / 2, w, h, align=center)
    p._p.getparent().find(qn("a:bodyPr")).set("wrap", "none")
    p.font.size = Pt(23)
    for el in m.iter("{http://schemas.openxmlformats.org/officeDocument/2006/math}r"):
        prop = el.find(qn("a:rPr"))
        if prop is None:
            prop = OxmlElement("a:rPr")
            el.insert(len(el) - 1, prop)
        prop.set("sz", "2300")
    p._p.append(m)
    box(860, cy - 35, 52, 70, f"({num})", 19, ink, False, serif, right)


def theory(f, i):
    for j, (name, body) in enumerate(commands(f, "Claim")):
        y = 112 if j == 0 else {3: 238, 4: 307, 5: 245, 6: 341, 7: 307, 14: 307}[i]
        box(48, y, 864, 26, name, 18, violet, True, sans)
        h = 33 if (i in (3, 5, 6) and j == 0) or (i == 6 and j == 1) else 54
        box(48, y + 27, 864, h, body, 20.5)
    for formula, key in commands(f, "Eq"):
        equation(formula, key)


def pairs(f, i):
    for j, (name, body) in enumerate(commands(f, "Pair")):
        y = 285 + 64 * j if i == 16 else 110 + 78 * j
        box(48, y, 179, 66, name, 17 if i == 16 else 18, violet, True, sans)
        box(232, y, 680, 66, body, 19.4 if i == 16 else 20.5)


def refs(f):
    for j, (auth, source, url) in enumerate(commands(f, "IrisRef")):
        p = box(48, 109 + 76 * j, 864, 74, anchor=MSO_ANCHOR.TOP)
        prop = p._p.get_or_add_pPr()
        prop.set("marL", str(Pt(24)))
        prop.set("indent", str(-Pt(24)))
        run(p, plain(auth) + " ", 17.1)
        journal, other = source.split(r"\textup")
        run(p, journal, 17.1, italic=True)
        run(p, other[1:-1].replace("--", "–") + ". ", 17.1)
        p.add_line_break()
        run(p, url, 16.6, indigo).hyperlink.address = url


opening()
for i, f in enumerate(frames, 2):
    head(i, f)
    if commands(f, "Eq"):
        theory(f, i)
    if commands(f, "Pair"):
        pairs(f, i)
    if commands(f, "IrisCap"):
        if r"\Data{" in f:
            table(f)
        else:
            plot(f, i)
    if i == 18:
        refs(f)
    else:
        finding(f)
prs.save(root / "Portfolio_Risk.pptx")
