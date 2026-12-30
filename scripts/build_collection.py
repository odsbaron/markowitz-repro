"""Rebuild the four-page Chinese guide and the bookmarked reading copy."""

import re
from pathlib import Path

import pymupdf as pdf
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs/guide-zh.html"
REPORT = ROOT / "report"


def print_guide():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(offline=True)
        page.goto(GUIDE.as_uri())
        page.emulate_media(media="print")
        page.evaluate("document.fonts.ready")
        page.evaluate("Promise.all([...document.images].map(i => i.decode()))")
        margins = page.evaluate("""[...document.querySelectorAll('footer')].map(
            f => f.getBoundingClientRect().top - f.previousElementSibling.getBoundingClientRect().bottom)""")
        if len(margins) != 4 or min(margins) < 4:
            raise ValueError(f"Review guide footer spacing: {margins}")
        data = page.pdf(prefer_css_page_size=True, print_background=True)
        browser.close()
    guide = pdf.open(stream=data, filetype="pdf")
    fonts = " ".join(font[3] for pg in guide for font in pg.get_fonts())
    if len(guide) != 4 or not all(
        "STKaitiSC-" + face in fonts for face in ["Regular", "Bold"]
    ):
        raise ValueError(
            "Use Chrome with Kaiti SC Regular and Bold installed to print the four-page guide."
        )
    titles = ["同一预算下的回撤", "论文九项差异", "超标成本与选择", "页码与证据索引"]
    guide.set_toc([[1, title, i] for i, title in enumerate(titles, 1)])
    guide.set_metadata(
        {"title": "鲁棒投资组合｜四页中文导读", "subject": "金融优化期末项目"}
    )
    return guide


def index_links(page):
    table = GUIDE.read_text().split('<table class="map">')[1].split("</table>")[0]
    rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td>", table)
    blocks = page.get_text("rawdict")["blocks"]

    def chars(line):
        return [ch for span in line["spans"] for ch in span["chars"]]

    def text(line):
        return "".join(c["c"] for c in chars(line))

    if len(rows) != 10:
        raise ValueError("Check the guide's page index")
    for label, report, slides in rows:
        candidates = [
            b["lines"]
            for b in blocks
            if b.get("lines") and text(b["lines"][0]).strip() == label
        ]
        if len(candidates) != 1:
            raise ValueError(f"Missing or ambiguous page index row: {label}")
        for col, ref, offset, size in [(1, report, 4, 26), (2, slides, 30, 20)]:
            if ref == "仅报告":
                continue
            line = candidates[0][col]
            if text(line).strip() != ref:
                raise ValueError(f"Check page reference {label} {ref}")
            for num in re.finditer(r"\d+", text(line)):
                if not 1 <= int(num[0]) <= size:
                    raise ValueError(ref)
                rect = pdf.Rect()
                for ch in chars(line)[num.start() : num.end()]:
                    rect |= pdf.Rect(ch["bbox"])
                page.insert_link(
                    {
                        "kind": pdf.LINK_GOTO,
                        "from": rect + (-1.4, -3, 1.4, 3),
                        "page": offset + int(num[0]) - 1,
                        "to": pdf.Point(0, 0),
                    }
                )


def main():
    with (
        print_guide() as guide,
        pdf.open(REPORT / "Report.pdf") as report,
        pdf.open(ROOT / "presentation/Portfolio_Risk.pdf") as slides,
        pdf.open() as doc,
    ):
        if [len(report), len(slides)] != [26, 20]:
            raise ValueError("Recheck index offsets")
        for d in (guide, report, slides):
            doc.insert_pdf(d)
        toc = [[1, "01　中文导读与索引", 1]] + [
            [2, t, n] for _, t, n in guide.get_toc()
        ]
        toc.append([1, "02　英文研究报告　·　26 页", 5])
        toc.extend([2, t, n + 4] for _, t, n in report.get_toc())
        toc.append([1, "03　课堂汇报　·　20 页", 31])
        for i, page in enumerate(slides, 1):
            title = "Title Page" if i == 1 else page.get_text().strip().splitlines()[0]
            toc.append([2, f"{i:02d}   {title}", 30 + i])
        doc.set_toc(toc, collapse=1)
        doc.set_page_labels(
            [
                {"startpage": n, "prefix": prefix, "style": "D", "firstpagenum": 1}
                for n, prefix in [(0, "G-"), (4, "R-"), (30, "S-")]
            ]
        )
        doc.set_metadata(
            {"title": "金融优化｜鲁棒投资组合 · 中文导读、研究报告与课堂汇报"}
        )
        index_links(doc[3])
        guide.save(REPORT / "Guide-zh.pdf", garbage=4, deflate=True)
        doc.save(REPORT / "Markowitz-Collection.pdf", garbage=4, deflate=True)
        print(
            f"{len(doc)} pages, {len(toc)} bookmarks, {len(doc[3].get_links())} internal links"
        )


if __name__ == "__main__":
    main()
