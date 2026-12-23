"""Build editable PowerPoint slides from Portfolio_Risk.tex, with English presenter notes.

Requires Pandoc (native Office Math) and python-pptx. No external inputs or network calls.
"""

import io
import json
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
frames = re.findall(r"\\begin\{frame\}(.*?)\\end\{frame\}", tex, re.DOTALL)[1:]
assert (
    len(frames) == 17 and len(notes) == 17 and sum(n["seconds"] for n in notes) == 900
)
C = RGBColor.from_string
ink = "101019"
indigo = "3333B2"
violet = "6840AB"
pale = "DFE7FF"
gray = "44516B"
lt = "D4D8E9"
white = "FFFFFF"
palette = {"Muted": gray, "Indigo": indigo, "Blue": "295AC5", "Violet": violet}
serif = "Calibri"
sans = "Arial"
left = PP_ALIGN.LEFT
center = PP_ALIGN.CENTER
right = PP_ALIGN.RIGHT
prs = Presentation()
prs.slide_width = Inches(40 / 3)
prs.slide_height = Inches(10)
prs.core_properties.title = re.search(r"\\title\[[^]]+\]\{(.+)\}", tex)[1]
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


def footer(i):
    for j, (label, col) in enumerate(
        zip(
            ["Group review draft", "Robust portfolio optimization", f"{i} / 18"],
            ["191959", "262686", indigo],
        )
    ):
        block(320 * j, 697, 320, 23, col)
        box(
            320 * j + 4,
            697,
            309,
            22,
            label,
            15,
            white,
            False,
            serif,
            right if j == 2 else center,
        )


def head(i, f):
    _, title, src = commands(f, "Head")[0]
    slide()
    block(0, 0, 960, 73, indigo)
    box(24, 1, 923, 68, title, 37, white)
    box(30, 637, 901, 49, src, 17, gray)
    footer(i)
    notes_for(i, plain(src))


def opening():
    slide()
    for x, y, col in [(25, 182, "C7C7CC"), (18, 175, indigo)]:
        panel = s.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Pt(x), Pt(y), Pt(924), Pt(165)
        )
        panel.adjustments[0] = 0.055
        panel.line.fill.background()
        fill(panel.fill, col)
    box(
        46,
        186,
        868,
        96,
        "Mean and Covariance Uncertainty\nin Robust Portfolio Optimization",
        39,
        white,
        align=center,
    )
    box(42, 282, 876, 43, "Optimization Methods in Finance", 29, white, align=center)
    for y, title, size in [
        (380, "Group review draft", 28),
        (440, "HSBC Business School, Peking University", 22),
        (498, "Module 2, 2026–2027", 25),
        (556, "AI-assisted research and writing", 20),
    ]:
        box(50, y, 860, 40, title, size, align=center)
    footer(1)
    notes_for(1, "Boyd et al. (2024)")


def table(f, page):
    i = {8: 1, 9: 2, 10: 3, 16: 4}[page]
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
    row_height = {1: 40, 2: 45, 3: 45, 4: 46}[i]
    tb = s.shapes.add_table(
        len(rows), len(widths), Pt(48), Pt(155), Pt(864), Pt(len(rows) * row_height)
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


def plot(f, i):
    line = i == 12
    d = CategoryChartData()
    if line:
        d.categories = [str(i) for i in range(2007, 2023)]
        for name, pts in zip(
            ["Mean only", "Covariance only", "Both"],
            commands(f, "YearPlot")[0],
            strict=True,
        ):
            vals = [float(y) for y in re.findall(r",([\d.]+)\)", pts)]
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
        Pt(166 if i != 2 else 195),
        Pt(871),
        Pt(222),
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


def equation(formula, key, w, h, cy):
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
    if key:
        box(
            854, cy - 32, 72, 64, "(" + numbers[key] + ")", 24, ink, False, serif, right
        )


# Text baselines and formula sizes in points on the 4:3 lecture layout.
point_tops = {
    2: [105, 434, 519],
    3: [100, 235, 431],
    4: [116, 253, 396, 536],
    5: [92, 193, 311, 490],
    6: [105, 370, 518],
    7: [108, 238, 506],
    8: [417, 517],
    9: [421, 516],
    10: [410, 519],
    11: [410, 510],
    12: [409, 502],
    13: [410, 518],
    14: [105, 250, 451, 554],
    15: [420, 517],
    16: [317, 411, 516],
    17: [112, 249, 374, 500],
}
math_boxes = {
    3: [(622, 46, 197), (453, 86, 362), (190, 75, 565)],
    4: [(443, 39, 195), (438, 41, 338), (469, 63, 472)],
    5: [(626, 43, 152), (483, 61, 257), (435, 38, 382), (448, 38, 441), (415, 54, 564)],
    6: [(467, 167, 263), (415, 40, 467)],
    7: [(517, 38, 198), (489, 70, 359), (688, 45, 458)],
    14: [(756, 45, 206), (441, 91, 383), (420, 44, 516)],
}


def lecture(f, i):
    points = commands(f, "Point")
    assert len(points) == len(point_tops[i])
    for (body,), y in zip(points, point_tops[i]):
        ball = s.shapes.add_shape(MSO_SHAPE.OVAL, Pt(41), Pt(y + 11), Pt(12), Pt(12))
        ball.line.fill.background()
        ball.fill.gradient()
        for stop, col in zip(ball.fill.gradient_stops, ("8080D5", "191959")):
            stop.color.rgb = C(col)
        box(
            68,
            y,
            854,
            110,
            body,
            24.5 if i in (11, 12, 16) else 25,
            anchor=MSO_ANCHOR.TOP,
        )
    maths = [args(l) for l in f.splitlines() if l.startswith((r"\Eq{", r"\Derive{"))]
    for fields, rect in zip(maths, math_boxes.get(i, []), strict=True):
        equation(fields[0], fields[1] if len(fields) > 1 else None, *rect)
    if commands(f, "Caption"):
        box(28, 94, 904, 48, commands(f, "Caption")[0][0], 25, indigo, align=center)
    if r"\Data{" in f:
        table(f, i)
    if r"\Bars{" in f or r"\YearPlot{" in f:
        plot(f, i)


def refs(f):
    for j, (auth, source, url) in enumerate(commands(f, "IrisRef")):
        p = box(48, 101 + 105 * j, 864, 103, anchor=MSO_ANCHOR.TOP)
        prop = p._p.get_or_add_pPr()
        prop.set("marL", str(Pt(24)))
        prop.set("indent", str(-Pt(24)))
        run(p, plain(auth) + " ", 19.2)
        journal, other = source.split(r"\textup")
        run(p, journal, 19.2, italic=True)
        run(p, other[1:-1].replace("--", "–") + ". ", 19.2)
        p.add_line_break()
        run(p, url, 17.6, indigo).hyperlink.address = url


opening()
for i, f in enumerate(frames, 2):
    head(i, f)
    if i == 18:
        refs(f)
    else:
        lecture(f, i)
prs.save(root / "Portfolio_Risk.pptx")
