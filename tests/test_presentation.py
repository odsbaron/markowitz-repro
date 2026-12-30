"""Check the released slides and report against the script and numerical evidence."""

import csv
import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
DECK = ROOT / "presentation"
DRAWING = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def text(node):
    return "\n".join(t.text or "" for t in node.iter(DRAWING + "t"))


def evidence(name):
    with (ROOT / "evidence" / name).open(newline="") as f:
        return list(csv.DictReader(f))


def pdf_pages(path):
    with pymupdf.open(path) as doc:
        return [" ".join(page.get_text().split()) for page in doc]


class PresentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tex = (DECK / "Portfolio_Risk.tex").read_text()
        cls.pdf = pdf_pages(DECK / "Portfolio_Risk.pdf")
        cls.report = pdf_pages(ROOT / "report" / "Report.pdf")
        cls.notes = json.loads((DECK / "notes.json").read_text())
        cls.roster = re.findall(r"\\Member\{([^}]+)\}\{(\d{10})\}", cls.tex)
        with ZipFile(DECK / "Portfolio_Risk.pptx") as z:
            cls.slides = [
                ET.fromstring(z.read(f"ppt/slides/slide{i}.xml")) for i in range(1, 21)
            ]
            cls.ppt_notes = [
                text(ET.fromstring(z.read(f"ppt/notesSlides/notesSlide{i}.xml")))
                for i in range(1, 19)
            ]
            cls.charts = [
                ET.fromstring(z.read(n))
                for n in z.namelist()
                if re.fullmatch(r"ppt/charts/chart\d+\.xml", n)
            ]
            cls.page_count = len(
                ET.fromstring(z.read("ppt/presentation.xml")).find("{*}sldIdLst")
            )

    def test_pages_titles_and_roster(self):
        self.assertEqual(self.page_count, 20)
        self.assertEqual(len(self.pdf), 20)
        self.assertEqual(self.tex.count(r"\begin{frame}"), 20)
        self.assertEqual(len(self.roster), 3)
        for cover in [self.pdf[0], text(self.slides[0]), self.report[0]]:
            for name, number in self.roster:
                self.assertIn(name, cover)
                self.assertIn(number, cover)
        heads = re.findall(r"\\Head\{\d+\}\{([^}]+)\}", self.tex)
        self.assertEqual(len(heads), 19)
        for i, head in enumerate(heads, 2):
            for page in [self.pdf[i - 1], text(self.slides[i - 1])]:
                self.assertIn(head.replace(r"\%", "%"), page)
                self.assertIn(f"{i} / 20", page)

    def test_presenter_notes_and_timing(self):
        script = (DECK / "Speaker_Notes.md").read_text()
        self.assertEqual(
            "".join(n["speaker"] for n in self.notes), "A" * 7 + "B" * 5 + "C" * 6
        )
        for who in "ABC":
            self.assertEqual(
                sum(n["seconds"] for n in self.notes if n["speaker"] == who), 300
            )
        for i, (note, actual) in enumerate(
            zip(self.notes, self.ppt_notes, strict=True), 1
        ):
            speaker, seconds = note["speaker"], note["seconds"]
            name = self.roster["ABC".index(speaker)][0]
            self.assertIn(f"{name}  /  {seconds} seconds", actual)
            start = f"## {i} · {speaker} · {seconds} 秒 · "
            title = script.split(start, 1)[1].splitlines()[0]
            self.assertIn(title, self.pdf[i - 1])
            for key in ("cue", "text"):
                self.assertIn(note[key], actual)
            self.assertIn(f"{start}{title}\n\n{note['cue']}\n\n{note['text']}", script)

    def test_native_charts_tables_and_equations(self):
        self.assertEqual(len(self.charts), 5)
        self.assertEqual(sum(len(s.findall(".//{*}tbl")) for s in self.slides), 2)
        equations = sum(len(s.findall(".//{*}oMath")) for s in self.slides)
        self.assertEqual(
            equations, self.tex.count(r"\Eq{") + self.tex.count(r"\Derive{")
        )
        ids = [
            int(t.text[1:-1])
            for s in self.slides
            for t in s.iter(DRAWING + "t")
            if re.fullmatch(r"\(\d+\)", t.text or "")
        ]
        self.assertEqual(ids, [*range(1, 11), 12, 13, 15])

    def test_editable_illustrations(self):
        for page in (1, 3, 4, 5, 6, 7, 8, 9, 10, 13, 14, 17, 18):
            tree = self.slides[page - 1]
            self.assertIsNotNone(
                tree.find(".//{*}grpSp"), f"Slide {page} lost editable shapes"
            )
            self.assertIsNone(
                tree.find(".//{*}pic"), f"Unexpected raster on slide {page}"
            )
        with pymupdf.open(DECK / "panels.pdf") as panels:
            self.assertEqual(len(panels), 11)
            for i in (6, 7, 8, 9, 10, 12, 13, 14, 17, 18):
                number = int(
                    re.findall(
                        r"\\Visual\{(\d+)\}", self.tex.split(r"\begin{frame}")[i]
                    )[0]
                )
                slide_text = " ".join(text(self.slides[i - 1]).split())
                for line in panels[number - 1].get_text().splitlines():
                    value = " ".join(line.split())
                    self.assertIn(value, self.pdf[i - 1])
                    if i != 12:
                        self.assertIn(value, slide_text)

    def test_running_peak_chart(self):
        rows = evidence("drawdown.csv")
        (chart,) = [
            c
            for c in self.charts
            if c.find(".//{*}cat//{*}ptCount[@val='205']") is not None
        ]
        for series, key in zip(
            chart.findall(".//{*}ser"), ("scaled_none", "cov"), strict=True
        ):
            months = [v.text for v in series.findall(".//{*}cat//{*}pt/{*}v")]
            losses = [-float(v.text) for v in series.findall(".//{*}val//{*}pt/{*}v")]
            self.assertEqual(months, [r["month"] for r in rows])
            self.assertEqual(losses, [float(r[key]) for r in rows])
            peak = max(losses)
            label = f"{peak:.2f}% ({months[losses.index(peak)]})"
            self.assertIn(label, self.pdf[11])

    def test_matrix_cells(self):
        # In reading order each colored rectangle and its two strokes form a cell.
        elements = self.slides[8].find(".//{*}grpSp").findall("./{*}sp")
        fills = [
            e.find("./{*}spPr/{*}solidFill/{*}srgbClr").get("val")
            for e in elements
            if e.find("./{*}spPr/{*}solidFill/{*}srgbClr") is not None
        ]
        expected = [
            "EBEFFC" if row["display_match"] == "True" else "784189"
            for row in evidence("replication.csv")
        ]
        self.assertEqual(fills, expected)

    def test_break_even_chart(self):
        seeds = sorted(evidence("scaling_mechanism.csv"), key=lambda r: int(r["seed"]))
        expected = [f"{float(r['crossing']):.3f}" for r in seeds]
        self.assertIn(r"\Crossings{" + ",".join(expected) + "}", self.tex)
        for value in expected:
            self.assertIn(value, self.pdf[15])
        (chart,) = [
            c for c in self.charts if c.find(".//{*}barDir[@val='col']") is not None
        ]
        self.assertEqual(
            [float(e.text) for e in chart.findall(".//{*}val//{*}pt/{*}v")],
            list(map(float, expected)),
        )

    def test_execution_table(self):
        data = {
            (r["estimator"], r["policy"], r["arm"]): r
            for r in evidence("execution.csv")
        }
        table = self.slides[16].find(".//{*}tbl")
        rows = table.findall("{*}tr")[1:]
        cases = [(e, p) for e in ("centered", "second") for p in ("all", "hold")]
        for row, case in zip(rows, cases, strict=True):
            c, j = (data[(*case, arm)] for arm in ("cov", "both"))
            du = float(c["under_pp"]) - float(j["under_pp"])
            do = float(j["over_pp"]) - float(c["over_pp"])
            expected = [f"{du / do:.3f}", f"{du - do:+.5f}", f"{du - 2 * do:+.5f}"]
            actual = [text(cell).replace("−", "-") for cell in row.findall("{*}tc")[2:]]
            self.assertEqual(actual, expected)
            for page in (self.pdf[16], " ".join(self.report)):
                self.assertIn(
                    " ".join(expected), page.replace("−", "-").replace("–", "-")
                )
