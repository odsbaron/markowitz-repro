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
    len(frames) == 19
    and "".join(n["speaker"] for n in notes) == "A" * 7 + "B" * 5 + "C" * 6
    and all(n["seconds"] > 0 and n["cue"].strip() and n["text"].strip() for n in notes)
    and all(
        sum(n["seconds"] for n in notes if n["speaker"] == who) == 300 for who in "ABC"
    )
)
C = RGBColor.from_string
ink = "101019"
indigo = "343589"
violet = "784189"
pale = "DFE7FF"
gray = "44516B"
lt = "D4D8E9"
white = "FFFFFF"
palette = {"Muted": gray, "Indigo": indigo, "Blue": "23609C", "Violet": violet}
serif = "Calibri"
sans = "Arial"
left = PP_ALIGN.LEFT
center = PP_ALIGN.CENTER
right = PP_ALIGN.RIGHT
prs = Presentation()
prs.slide_width = Inches(40 / 3)
prs.slide_height = Inches(10)
prs.core_properties.title = re.search(r"\\title\[[^]]+\]\{(.+)\}", tex)[1]
members = re.findall(r"\\Member\{([^}]+)\}\{(\d{10}|)\}", tex)
assert len(members) == 3
prs.core_properties.author = ", ".join(person for person, _ in members)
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


order = [
    "basic",
    "weights",
    "mean",
    "bound",
    "risk",
    "joint",
    "scale",
    "forecast",
    "gross",
    "balance",
    "soft",
    "loss",
    "cross",
    "interaction",
    "kkt",
]
numbers = {key: str(i) for i, key in enumerate(order, 1)}
# Keep the report's equation numbers even when a derivation is report-only.
assert [key for _, key in commands(tex, "Eq")] == [
    key for key in order if key not in {"soft", "interaction"}
]


def plain(t):
    t = re.sub(r"\\eqref\{eq:(\w+)\}", lambda x: "(" + numbers[x[1]] + ")", t)
    t = re.sub(r"\\(?:textup|bld)\{([^{}]+)\}", r"\1", t)
    t = re.sub(r"\\\(-(\d+\.\d+)\\\)", r"−\1", t)
    return (
        t.replace(r"\(x_t\)", "xₜ")
        .replace(r"\(\lambda\)", "λ")
        .replace(r"\(\lambda=1\)", "λ = 1")
        .replace(r"\(\lambda=2\)", "λ = 2")
        .replace(r"\(\lambda\geq0\)", "λ ≥ 0")
        .replace(r"\%", "%")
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
    sh._element.find(".//" + qn("a:effectRef")).set("idx", "0")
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
        s.notes_slide.notes_text_frame.text = f"{members[ord(a['speaker']) - 65][0]}  /  {a['seconds']} seconds\n\n{a['cue']}\n\n{a['text']}\n\n{src}"
    else:
        s.notes_slide.notes_text_frame.text = (
            f"For discussion after slide {len(notes)}.\n"
            + "\n".join(plain(v[0]) for v in commands(frames[i - 2], "Point"))
            + "\n"
            + src
        )
    for p in s.notes_slide.notes_text_frame.paragraphs:
        for r in p.runs:
            prop = r._r.get_or_add_rPr()
            east = OxmlElement("a:ea")
            east.set("typeface", "Kaiti SC")
            prop.append(east)


def slide():
    global s
    s = prs.slides.add_slide(prs.slide_layouts[6])
    fill(s.background.fill, white)


def footer(i):
    for j, (label, col) in enumerate(
        zip(
            [
                "Ou, Wang & Guo",
                "Robust portfolio optimization",
                f"{i} / {len(frames) + 1}",
            ],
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
    box(24, 1, 923, 68, title, 33 if len(title) > 43 else 37, white)
    box(30, 637, 901, 49, src, 17, gray)
    footer(i)
    notes_for(i, plain(src))


def opening():
    slide()
    box(46, 72, 868, 42, "Optimization Methods in Finance", 25, indigo, align=center)
    block(68, 141, 824, 1.3, indigo)
    box(
        46,
        163,
        868,
        124,
        "Mean and Covariance Uncertainty\nin Robust Portfolio Optimization",
        41,
        indigo,
        True,
        align=center,
    )
    for idx, (person, student_id) in enumerate(members):
        box(36 + idx * 296, 323, 296, 44, person, 30, ink, align=center)
        if student_id:
            box(36 + idx * 296, 369, 296, 41, student_id, 24, gray, align=center)
    box(42, 459, 876, 40, "HSBC Business School, Peking University", 25, align=center)
    box(42, 501, 876, 39, "Module 2, 2026–2027", 24, align=center)
    box(
        42,
        573,
        876,
        40,
        "Research presentation    ·    AI-assisted analysis and writing",
        19,
        gray,
        align=center,
    )
    footer(1)
    notes_for(1, "Boyd et al. (2024)")


def table(f, page):
    body = f.split("\\Data{", 1)[1].split("\n}", 1)[0].split("\n", 1)[1]
    rows = [
        [plain(z.strip()) for z in v.split("&")]
        for v in body.replace("\\midrule", "").split("\\\\")
        if v.strip()
    ]
    widths, row_height = {
        9: ([206, 219, 164, 132, 143], 40),
        10: ([202, 229, 244, 189], 45),
        12: ([212, 121, 202, 136, 193], 43),
        14: ([196, 175, 153, 160, 180], 45),
        17: ([193, 185, 155, 160, 171], 43),
        18: ([251, 244, 369], 43),
    }[page]
    alignments = re.search(r"\\Data\{[^}]+\}\{([lcr]+)\}", f)[1]
    assert len(alignments) == len(widths) and sum(widths) == 864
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
            fill(cell.fill, "F0F1FA" if page in (12, 17) and k in (1, 2) else white)
            tc = cell._tc.get_or_add_tcPr()
            for side, show in [
                ("L", False),
                ("R", False),
                ("T", k == 0),
                ("B", k in (0, len(rows) - 1) or (page in (12, 17) and k == 2)),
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
            p.alignment = {"l": left, "c": center, "r": right}[alignments[j]]
            run(p, t, 19 if page == 10 else 20, indigo if not k else ink, not k)


def plot(f, i):
    line = i == 11
    d = CategoryChartData()
    if i == 11:
        basic, cov, mean, both = map(float, commands(f, "Interaction")[0])
        d.categories = ["No covariance protection", "Covariance protection"]
        d.add_series("No mean protection", [basic, cov])
        d.add_series("Mean protection", [mean, both])
        top, step, unit = 16, 2, "%"
    elif i == 16:
        values = [float(v) for v in commands(f, "Crossings")[0][0].split(",")]
        d.categories = [str(seed) for seed in range(1, len(values) + 1)]
        d.add_series("Break-even cost", values)
        colors = [violet if v > 2 else indigo for v in values]
        top, step, unit = 5, 1, ""
    else:
        top, step, unit, bars = commands(f, "Bars")[0]
        unit = plain(unit)
        items = [v.split("/") for v in bars.split(",")][::-1]
        d.categories = [v[2] for v in items]
        d.add_series("Annualized volatility", [float(v[1]) for v in items])
        colors = [palette[item[3]] for item in items]
    shape = s.shapes.add_chart(
        {
            2: XL_CHART_TYPE.BAR_CLUSTERED,
            11: XL_CHART_TYPE.LINE,
            16: XL_CHART_TYPE.COLUMN_CLUSTERED,
        }[i],
        Pt(43),
        Pt(166 if i != 2 else 195),
        Pt(871),
        Pt(222),
        d,
    )
    chart = shape.chart
    title = commands(f, "Caption")[0][0] if i != 2 else "Target and realized volatility"
    alt = title + ". " + " ".join(plain(t[0]) for t in commands(f, "Point"))
    shape._element.find(".//" + qn("p:cNvPr")).set("descr", alt)
    chart.has_title = False
    chart.has_legend = line
    ax = chart.value_axis
    ax.minimum_scale = 6 if line else 0
    ax.maximum_scale = float(top)
    ax.major_unit = float(step)
    ax.tick_labels.number_format = '0"%"' if unit else "0"
    ax.has_major_gridlines = True
    ax.major_gridlines.format.line.color.rgb = C(lt)
    ax.major_gridlines.format.line.width = Pt(0.7)
    for axis in [ax, chart.category_axis]:
        axis.tick_labels.font.name = sans
        axis.tick_labels.font.size = Pt(16)
        axis.tick_labels.font.color.rgb = C(ink)
        axis.major_tick_mark = axis.minor_tick_mark = XL_TICK_MARK.NONE
        axis.format.line.fill.background()
    if line:
        chart.legend.position = XL_LEGEND_POSITION.TOP
        chart.legend.include_in_layout = False
        chart.legend.font.name = sans
        chart.legend.font.size = Pt(16)
        for j, ser in enumerate(chart.series):
            col = violet if j else indigo
            ser.format.line.color.rgb = C(col)
            ser.format.line.width = Pt(2.3)
            ser.smooth = False
            ser.marker.style = XL_MARKER_STYLE.SQUARE if j else XL_MARKER_STYLE.CIRCLE
            ser.marker.size = 8
            fill(ser.marker.format.fill, white if j else col)
            ser.marker.format.line.color.rgb = C(col)
            if j:
                ser.format.line.dash_style = MSO_LINE_DASH_STYLE.DASH
            ser.has_data_labels = True
            labels = ser.data_labels
            labels.show_value = True
            labels.number_format = '0.00"%"'
            labels.font.size = Pt(16)
            labels.font.color.rgb = C(col)
            for k, point in enumerate(ser.points):
                point.data_label.position = (
                    XL_LABEL_POSITION.ABOVE if k == j else XL_LABEL_POSITION.BELOW
                )
    else:
        pl = chart.plots[0]
        pl.gap_width = 72 if i == 16 else 110
        pl.has_data_labels = True
        dl = pl.data_labels
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.number_format = '0.00"%"' if unit else "0.000"
        dl.font.size = Pt(17)
        dl.font.bold = True
        dl.font.name = sans
        dl.font.color.rgb = C(ink)
        for point, color in zip(chart.series[0].points, colors, strict=True):
            fill(point.format.fill, color)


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
    size = 21 if key == "loss" else 23
    p.font.size = Pt(size)
    for el in m.iter("{http://schemas.openxmlformats.org/officeDocument/2006/math}r"):
        prop = el.find(qn("a:rPr"))
        if prop is None:
            prop = OxmlElement("a:rPr")
            el.insert(len(el) - 1, prop)
        prop.set("sz", str(size * 100))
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
    7: [96, 246, 448, 548],
    8: [108, 238, 506],
    9: [417, 517],
    10: [410, 519],
    11: [410, 510],
    12: [402, 506],
    13: [90, 302, 515],
    14: [322, 430, 530],
    15: [94, 546],
    16: [414, 514],
    17: [394, 513],
    18: [406, 514],
    19: [93, 202, 375, 511],
}
math_boxes = {
    3: [(622, 46, 197), (453, 86, 362), (190, 75, 565)],
    4: [(443, 39, 195), (438, 41, 338), (469, 63, 472)],
    5: [(626, 43, 152), (483, 61, 257), (435, 38, 382), (448, 38, 441), (415, 54, 564)],
    6: [(467, 167, 263), (415, 40, 467)],
    7: [(760, 55, 201), (435, 48, 313), (617, 88, 389)],
    8: [(517, 38, 198), (489, 70, 359), (688, 45, 458)],
    13: [(800, 47, 195), (614, 44, 255), (458, 42, 400), (606, 45, 461)],
    15: [(800, 76, 201), (265, 74, 494)],
    19: [(800, 50, 161), (540, 96, 303), (386, 44, 467), (370, 44, 585)],
}


def research(f):
    key = commands(f, "Research")[0][0]
    data = json.loads((root / "series.json").read_text())[key]
    d = CategoryChartData()
    d.categories = data["categories"]
    for label, values in data["series"].items():
        d.add_series(label + " · loss (pp)", values)
    shape = s.shapes.add_chart(
        XL_CHART_TYPE.LINE,
        Pt(53),
        Pt(242),
        Pt(850),
        Pt(208),
        d,
    )
    chart = shape.chart
    chart.has_title = False
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.font.size = Pt(15)
    ax = chart.value_axis
    chart.category_axis.has_title = True
    title = chart.category_axis.axis_title.text_frame
    title.text = "Relative cost of excess risk (λ)"
    title.paragraphs[0].font.size = Pt(14)
    ax.minimum_scale = 1.4
    ax.maximum_scale = 3.4
    ax.major_unit = 0.5
    ax.tick_labels.number_format = "0.0"
    ax.has_major_gridlines = True
    ax.major_gridlines.format.line.color.rgb = C(lt)
    for axis in (ax, chart.category_axis):
        axis.tick_labels.font.size = Pt(14)
        axis.tick_labels.font.color.rgb = C(ink)
        axis.major_tick_mark = axis.minor_tick_mark = XL_TICK_MARK.NONE
        axis.format.line.fill.background()
    for j, ser in enumerate(chart.series):
        color = [indigo, violet][j]
        ser.format.line.color.rgb = C(color)
        ser.format.line.width = Pt(2.3)
        ser.smooth = False
        if j == 1:
            ser.format.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        ser.marker.style = [
            XL_MARKER_STYLE.CIRCLE,
            XL_MARKER_STYLE.SQUARE,
        ][j]
        ser.marker.size = 6
        fill(ser.marker.format.fill, color)
        ser.marker.format.line.color.rgb = C(color)
    shape._element.find(".//" + qn("p:cNvPr")).set("descr", commands(f, "Head")[0][1])


def lecture(f, i):
    points = commands(f, "Point")
    assert len(points) == len(point_tops[i])
    for (body,), y in zip(points, point_tops[i]):
        bullet = s.shapes.add_shape(MSO_SHAPE.OVAL, Pt(41), Pt(y + 13), Pt(9), Pt(9))
        bullet.shadow.inherit = False
        bullet._element.find(".//" + qn("a:effectRef")).set("idx", "0")
        bullet.line.fill.background()
        fill(bullet.fill, indigo)
        box(
            68,
            y,
            854,
            110,
            body,
            23.5 if i in (7, 11, 12, 13, 14, 15, 16, 17, 18, 19) else 25,
            anchor=MSO_ANCHOR.TOP,
        )
    maths = [args(l) for l in f.splitlines() if l.startswith((r"\Eq{", r"\Derive{"))]
    for fields, rect in zip(maths, math_boxes.get(i, []), strict=True):
        equation(fields[0], fields[1] if len(fields) > 1 else None, *rect)
    if commands(f, "Research"):
        research(f)
    if commands(f, "Caption"):
        box(28, 94, 904, 48, commands(f, "Caption")[0][0], 25, indigo, align=center)
    if r"\Data{" in f:
        table(f, i)
    if r"\Bars{" in f or r"\Crossings{" in f or r"\Interaction{" in f:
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
    if commands(f, "IrisRef"):
        refs(f)
    else:
        lecture(f, i)
prs.save(root / "Portfolio_Risk.pptx")
