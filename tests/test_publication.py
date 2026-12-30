"""Compare the published estimates with the CSVs, including row and column identity."""

import csv
import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pymupdf

from src.table1_audit import check_replication

ROOT = Path(__file__).resolve().parents[1]
DECK = ROOT / "presentation" / "Portfolio_Risk"
ARMS = {
    "scaled_none": ("Scaled basic", "基础组合缩仓"),
    "cov": ("Covariance only", "协方差保护"),
    "scaled_mean": ("Scaled mean only", "均值组合缩仓"),
    "both": ("Joint protection", "联合保护"),
}


def pdf_page(path, number):
    with pymupdf.open(path) as doc:
        return " ".join(doc[number - 1].get_text().split())


def slide(number):
    with ZipFile(DECK.with_suffix(".pptx")) as deck:
        return ET.fromstring(deck.read(f"ppt/slides/slide{number}.xml"))


def html_rows(source, anchor):
    # Only the generated table, excluding summary text, alt text and embedded JSON.
    start = source.index("<thead>", source.index(f'id="{anchor}"'))
    table = ET.fromstring(
        "<table>" + source[start : source.index("</table>", start)] + "</table>"
    )
    return [
        ["".join(cell.itertext()).strip() for cell in row] for row in table.iter("tr")
    ]


class PublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = ROOT / "report" / "Report.pdf"
        cls.zh = (ROOT / "zh.html").read_text(encoding="utf-8")
        cls.zh_readme = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
        cls.overview = (ROOT / "overview.html").read_text(encoding="utf-8")
        cls.article = (ROOT / "article.html").read_text(encoding="utf-8")
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_replication_headlines(self):
        path = ROOT / "evidence" / "replication.csv"
        matches = check_replication(path)
        with path.open(encoding="utf-8-sig", newline="") as stream:
            total = sum(1 for _ in csv.DictReader(stream))
        for name, text in {
            "English overview": self.overview,
            "README": self.readme,
            "report": pdf_page(self.report, 2),
            "article": self.article.partition('id="abs"')[2].partition("</section>")[0],
            "slides": pdf_page(DECK.with_suffix(".pdf"), 9),
            "pptx": " ".join(node.text or "" for node in slide(9).findall(".//{*}t")),
        }.items():
            with self.subTest(document=name):
                self.assertRegex(text, rf"\b{matches} of {total}\b")
        for name, text in {
            "Chinese README": self.zh_readme,
            "Chinese overview": self.zh,
        }.items():
            with self.subTest(document=name):
                self.assertRegex(
                    text, rf"(?<!\d){total}\s*项[^。\n]*?(?<!\d){matches}\s*项一致"
                )

    def test_scaling_pairs(self):
        with (ROOT / "evidence/scaling.csv").open(newline="") as stream:
            data = {r["arm"]: r for r in csv.DictReader(stream) if r["seed"] == "1"}
        full = [["Portfolio", "Nominal", "Realized", "Max DD", "Gap (pp)", "Above"]]
        slides = [
            ["Portfolio", "Volatility", "Max drawdown", "Gap (pp)", "Above target"]
        ]
        chinese = [["策略", "年化波动率", "最大回撤", "平均偏差¹", "超标窗口占比"]]
        for arm, (label, zh) in ARMS.items():
            r = data[arm]
            values = [
                f"{float(r['vol_pct']):.2f}%",
                f"{float(r['dd_pct']):.2f}%",
                f"{float(r['mae_pp']):.3f}",
                f"{float(r['exceed_pct']):.2f}%",
            ]
            full.append([label, f"{float(r['nominal_pct']):.2f}%", *values])
            slides.append([label, *values])
            chinese.append([zh, *values])

        with self.subTest(document="article"):
            self.assertEqual(html_rows(self.article, "tab:scaling"), full)
        with self.subTest(document="English overview"):
            self.assertEqual(html_rows(self.overview, "scaling"), slides)
        with self.subTest(document="Chinese overview"):
            self.assertEqual(html_rows(self.zh, "scaling"), chinese)
        # Read native cells so values elsewhere on the slide cannot mask a swap.
        with self.subTest(document="pptx"):
            table = slide(12).findall(".//{*}tbl/{*}tr")
            self.assertEqual(
                [
                    ["".join(c.itertext()).strip() for c in row.findall("{*}tc")]
                    for row in table
                ],
                slides,
            )
        for path, number, rows in [
            (self.report, 14, full),
            (DECK.with_suffix(".pdf"), 12, slides),
        ]:
            page = pdf_page(path, number)
            for row in rows:
                with self.subTest(pdf=path.name, arm=row[0]):
                    self.assertIn(" ".join(row), page)

        # README presents the first pair as columns instead of rows.
        lines = [line for line in self.readme.splitlines() if line.startswith("|")]
        cells = [[s.strip() for s in line.strip("|").split("|")] for line in lines]
        self.assertEqual(cells[0][1:], [slides[1][0], slides[2][0]])
        for metric, col in [
            ("Annualized volatility", 1),
            ("Maximum drawdown", 2),
            ("Windows above 10%", 4),
        ]:
            self.assertIn([metric, slides[1][col], slides[2][col]], cells)
        lines = [line for line in self.zh_readme.splitlines() if line.startswith("|")]
        cells = [[s.strip() for s in line.strip("|").split("|")] for line in lines]
        self.assertEqual(cells[0][1:], ["等比例缩仓", "重新优化"])
        for metric, col in [("年化波动率", 1), ("最大回撤", 2), ("超标窗口占比", 4)]:
            self.assertIn([metric, slides[1][col], slides[2][col]], cells)

    def test_interactive_data(self):
        with (ROOT / "evidence/drawdown.csv").open(newline="") as stream:
            monthly = [
                [row["month"], float(row["scaled_none"]), float(row["cov"])]
                for row in csv.DictReader(stream)
            ]
        with (ROOT / "evidence/windows.csv").open(newline="") as stream:
            windows = {
                (r["length"], r["seed"], r["arm"]): [
                    float(r["under"]),
                    float(r["over"]),
                ]
                for r in csv.DictReader(stream)
                if float(r["eta"]) == 0.02
                and float(r["percentile"]) == {"both": 20, "cov": 0}.get(r["arm"])
            }
        expected = {
            f"{length}-{seed}": {
                arm: windows[str(length), str(seed), arm] for arm in ("both", "cov")
            }
            for length in (126, 252, 504)
            for seed in range(1, 11)
        }
        self.assertEqual(len(monthly), 205)
        for overview in (self.overview, self.zh):
            embedded = overview.split('id="observations">')[1].split("</script>")[0]
            self.assertEqual(
                json.loads(embedded), {"costs": expected, "months": monthly}
            )
            self.assertEqual(overview.count("<td data-label="), (4 + 9) * 4)

    def test_collection_includes_current_editions(self):
        with pymupdf.open(ROOT / "report/Markowitz-Collection.pdf") as combined:
            self.assertEqual(len(combined), 50)
            self.assertEqual(len(combined[3].get_links()), 36)
            position = 0
            size = pymupdf.Matrix(0.5, 0.5)
            for path in (
                ROOT / "report/Guide-zh.pdf",
                self.report,
                DECK.with_suffix(".pdf"),
            ):
                with pymupdf.open(path) as original:
                    for page in original:
                        with self.subTest(source=path.name, page=page.number + 1):
                            source = page.get_pixmap(matrix=size, annots=False)
                            bound = combined[position].get_pixmap(
                                matrix=size, annots=False
                            )
                            self.assertTrue(source.samples == bound.samples)
                        position += 1
            self.assertEqual(position, len(combined))

    def test_web_presentation(self):
        html = (ROOT / "index.html").read_text()
        pages = re.findall(
            r'<section id="slide-(\d+)"[^>]*>(.*?)</section>', html, re.DOTALL
        )
        self.assertEqual([int(key) for key, _ in pages], list(range(1, 21)))
        by_id = dict(pages)
        self.assertEqual(by_id["9"].count('class="match"'), 39)
        self.assertEqual(by_id["9"].count('class="miss"'), 9)
        self.assertIn("23.02 pp", by_id["12"])
        self.assertIn("49.70%", by_id["12"])
        self.assertIn("26.68%", by_id["12"])
        for target in re.findall(r'href="article\.html#([^"]+)"', html):
            self.assertIn(f'id="{target}"', self.article)

        def embedded(source, name):
            return json.loads(source.split(f'id="{name}">')[1].split("</script>")[0])

        payload = embedded(html, "deck-data")
        overview = embedded(self.overview, "observations")
        self.assertEqual(payload["months"], overview["months"])
        self.assertEqual(payload["windows"], overview["costs"])
        self.assertEqual(len(payload["notes"]), 18)
        self.assertEqual(
            set(embedded(html, "old-anchors")),
            set(re.findall(r'\bid="([^"]+)"', self.overview)),
        )
