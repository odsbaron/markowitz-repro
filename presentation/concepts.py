"""Editable two-stock diagrams for the Madrid slides. Coordinates match concepts.tex."""

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt

BLUE, INDIGO, VIOLET = "23609C", "343589", "784189"
MUTED, AXIS, PALE = "474960", "9A9BAB", "EDF2F7"


def draw_concept(slide, page, x, y, w, h):
    """Add a grouped vector diagram for page 3, 4 or 5. Input bounds are in points."""
    names = {3: "Risk and return", 4: "Worst forecast errors", 5: "Rank-one shock"}
    if page not in names:
        raise ValueError(f"No concept diagram for slide {page}")
    group = slide.shapes.add_group_shape()
    group.name = names[page]
    shapes = group.shapes
    sx, sy = w / 900, h / 120
    factor = min(sx, sy)

    def rect(cx, cy, width, height):
        return (
            Pt(x + (cx - width / 2) * sx),
            Pt(y + (cy - height / 2) * sy),
            Pt(width * sx),
            Pt(height * sy),
        )

    def node(cx, cy, width, value, color, size=23, *, left=False, bold=False):
        box = shapes.add_textbox(*rect(cx, cy, width, 30))
        frame = box.text_frame
        frame.margin_left = frame.margin_right = 0
        frame.margin_top = frame.margin_bottom = 0
        frame.auto_size = MSO_AUTO_SIZE.NONE
        frame.word_wrap = False
        frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = frame.paragraphs[0]
        p.space_before = p.space_after = Pt(0)
        p.alignment = PP_ALIGN.LEFT if left else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = value
        r.font.name = "Calibri"
        r.font.size = Pt(size * factor)
        r.font.bold = bold
        r.font.color.rgb = RGBColor.from_string(color)

    def patch(cx, cy, width, height, fill, *, ellipse=False, edge=None):
        shape_type = MSO_SHAPE.OVAL if ellipse else MSO_SHAPE.RECTANGLE
        shape = shapes.add_shape(shape_type, *rect(cx, cy, width, height))
        shape._element.find(".//" + qn("a:effectRef")).set("idx", "0")
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor.from_string(fill)
        if edge:
            shape.line.color.rgb = RGBColor.from_string(edge)
            shape.line.width = Pt(2 * factor)
        else:
            shape.line.fill.background()

    def line(x1, y1, x2, y2, color=AXIS, width=1.25, *, arrow=False):
        shape = shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT,
            Pt(x + x1 * sx),
            Pt(y + y1 * sy),
            Pt(x + x2 * sx),
            Pt(y + y2 * sy),
        )
        shape._element.find(".//" + qn("a:effectRef")).set("idx", "0")
        shape.line.color.rgb = RGBColor.from_string(color)
        shape.line.width = Pt(width * factor)
        if arrow:
            tail = OxmlElement("a:tailEnd")
            tail.set("type", "triangle")
            shape._element.spPr.get_or_add_ln().append(tail)

    if page == 3:
        patch(170, 61, 260, 96, PALE, ellipse=True, edge=BLUE)
        line(16, 61, 335, 61)
        line(170, 6, 170, 114)
        node(352, 45, 48, "w₁", MUTED)
        node(144, 33, 48, "w₂", MUTED)
        # Tangent at the point (4/5, 3/5) in normalized weight coordinates.
        line(225, 8.08, 402, 95.22, VIOLET, 2.7)
        line(170, 61, 274, 32.2, INDIGO, 3.1, arrow=True)
        patch(170, 61, 6, 6, INDIGO, ellipse=True)
        patch(274, 32.2, 12, 12, VIOLET, ellipse=True)
        node(304, 17, 48, "w*", VIOLET, bold=True)
        patch(469, 22, 44, 18, PALE, ellipse=True, edge=BLUE)
        line(446, 61, 492, 61, INDIGO, 3.1, arrow=True)
        line(446, 100, 492, 100, VIOLET, 2.7)
        node(708, 22, 380, "Feasible stock weights", BLUE, left=True)
        node(708, 61, 380, "Optimal direction", INDIGO, left=True)
        node(708, 100, 380, "Highest feasible return line", VIOLET, left=True)
    elif page == 4:
        patch(228, 60, 228, 84, PALE, edge=BLUE)
        line(92, 60, 353, 60)
        line(228, 4, 228, 116)
        node(378, 60, 42, "δ₁", MUTED)
        node(254, 37, 42, "δ₂", MUTED)
        line(228, 60, 114, 18, VIOLET, 2.7, arrow=True)
        patch(114, 18, 13, 13, VIOLET, ellipse=True)
        node(58, 18, 82, "Worst", VIOLET, size=22)
        for cy, label, end, suffix in [
            (22, "Long 1", 578, "₁"),
            (83, "Short 2", 827, "₂"),
        ]:
            node(482, cy, 136, label, INDIGO, left=True, bold=True)
            line(578, cy, 827, cy)
            line(702.5, cy - 5, 702.5, cy + 5)
            line(702.5, cy, end, cy, VIOLET, 2.7, arrow=True)
            for pos in (578, 827):
                patch(pos, cy, 10, 10, "FFFFFF", ellipse=True, edge=AXIS)
            patch(end, cy, 12, 12, VIOLET, ellipse=True)
            node(578, cy + 20, 70, "−ρ" + suffix, MUTED, 21)
            node(702.5, cy + 20, 56, "0", MUTED, 21)
            node(827, cy + 20, 70, "+ρ" + suffix, MUTED, 21)
    else:
        node(74, 36, 114, "Long", BLUE, left=True, bold=True)
        node(74, 84, 114, "Short", VIOLET, left=True, bold=True)
        node(240, 60, 48, "×", INDIGO, 26)
        line(448, 60, 498, 60, INDIGO, 3.1, arrow=True)
        for cx, cy, val, color in (
            (165, 36, "+s₁", BLUE),
            (165, 84, "−s₂", VIOLET),
            (312, 60, "+s₁", BLUE),
            (380, 60, "−s₂", VIOLET),
        ):
            patch(cx, cy, 64, 44, "E7EEF6" if color == BLUE else "F0EAF2")
            node(cx, cy, 64, val, color, 24)
        for cx, cy, val in (
            (565, 36, "+"),
            (633, 36, "−"),
            (565, 84, "−"),
            (633, 84, "+"),
        ):
            patch(cx, cy, 64, 44, BLUE if val == "+" else VIOLET)
            node(cx, cy, 64, val, "FFFFFF", 27, bold=True)
        node(800, 42, 196, "Signs of vvᵀ", INDIGO, left=True)
        node(800, 80, 196, "Rank one", MUTED, left=True)
    return group
