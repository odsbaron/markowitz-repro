"""Render the study's LaTeX article as accessible HTML using Pandoc and native MathML."""

import re
import subprocess
import tempfile
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
ART = ROOT / "docs/site/figures"


def export_figures():
    """Keep the plots as vectors. Typeset the three TikZ panels with the report fonts."""
    ART.mkdir(exist_ok=True, parents=True)

    def export(page, name):
        if page.get_images():
            raise ValueError(f"Unexpected raster image in {name}")
        svg = page.get_svg_image(text_as_path=True)
        (ART / f"{name}.svg").write_text(svg)

    for name in ("profiles", "drawdowns", "rolling", "asymmetric", "annual", "radii"):
        with pymupdf.open(REPORT / f"{name}.pdf") as doc:
            export(doc[0], name)
    panels = ("summaryplot", "riskgeometry", "replicationgrid")
    source = (
        r"""\documentclass[tikz,border=2pt]{standalone}
\usepackage{fontspec,amsmath,unicode-math}
\setmathfont{texgyretermes-math.otf}
\input{illustrations.tex}
\begin{document}
"""
        + "\n".join("\\" + name for name in panels)
        + "\n"
        + r"\end{document}"
    )
    with tempfile.TemporaryDirectory() as folder:
        tex = Path(folder) / "panels.tex"
        tex.write_text(source)
        proc = subprocess.run(
            [
                "xelatex",
                "-halt-on-error",
                "-interaction=nonstopmode",
                f"-output-directory={folder}",
                str(tex),
            ],
            cwd=REPORT,
            capture_output=True,
            check=False,
            text=True,
        )
        if proc.returncode:
            raise ValueError(proc.stdout[-1000:])
        with pymupdf.open(tex.with_suffix(".pdf")) as doc:
            for name, page in zip(panels, doc, strict=True):
                export(page, name)


def convert(chunks):
    """Send all inline and display math, references, titles and cells through one converter."""
    sep = "ENDOFARTICLECHUNK"
    proc = subprocess.run(
        [
            "pandoc",
            "-f",
            "latex",
            "-t",
            "html5",
            "--wrap=none",
            "--mathml",
            "--fail-if-warnings",
        ],
        input=("\n\n" + sep + "\n\n").join(chunks),
        capture_output=True,
        check=False,
        text=True,
    )
    if proc.returncode:
        raise ValueError(proc.stderr[:1500])
    parts = proc.stdout.strip().split(f"<p>{sep}</p>")
    if len(parts) != len(chunks):
        raise ValueError(f"Conversion lost chunks: {len(parts)} vs {len(chunks)}")
    return [s.strip().removeprefix("<p>").removesuffix("</p>") for s in parts]


def render_article(source):
    """The article has a small explicit LaTeX vocabulary. Fail closed on missing references."""
    source = source.replace(r"\input{checks.tex}", (REPORT / "checks.tex").read_text())
    source = source[source.index(r"\levelone{Abstract}") :]
    source = source.replace(
        r"\pdfbookmark[1]{\papername}{intro}", r"\levelone{Introduction}{intro}"
    )
    source = source.replace(r"\centerlineapa{\papername}", "")
    source = source.replace(r"\begin{equation}", r"\[").replace(
        r"\end{equation}", r"\]"
    )
    source = source.replace(r"\noindent", "").replace(r"\par" + "\n", "\n")
    ref = {}
    for pattern, numbers in [
        (r"\\label\{([^}]+)\}", range(1, 16)),
        (r"\\tbl\{([^}]+)\}", [*range(1, 8), "C1", "D1", "D2", "D3", "D4"]),
        (r"\\figtitle\{([^}]+)\}", [*range(1, 7), "B1", "C1"]),
    ]:
        ref.update(zip(re.findall(pattern, source), numbers, strict=True))

    def replace_ref(m):
        ident = m[1]
        return r"\href{#" + ident + "}{" + str(ref[ident]) + "}"

    source = re.sub(r"\\ref\{([^}]+)\}", replace_ref, source)
    inline = []

    def put(s):
        inline.append(s.strip())
        return f"@@{len(inline) - 1}@@"

    body = []
    toc = []
    lines = iter(source.splitlines())
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith(
            (
                r"\begin{table}",
                r"\begin{figure}",
                r"\begin{apafloat}",
                r"\end{apafloat}",
                r"\end{document}",
                r"\vspace",
                r"\clearpage",
                r"\renewcommand",
                "%",
            )
        ):
            continue
        if m := re.fullmatch(r"\\levelone\{(.+)\}\{(.+)\}", line):
            title, anchor = m.groups()
            toc.append((anchor, title))
            if body:
                body.append("</section>")
            body.append(f'<section id="{anchor}"><h2>{title}</h2>')
        elif m := re.fullmatch(r"\\(leveltwo|centerlineapa|entry|tnote)\{(.+)\}", line):
            tag = {
                "leveltwo": "h3",
                "centerlineapa": "h3",
                "entry": "p",
                "tnote": "figcaption",
            }[m[1]]
            lead = "<i>Note.</i> " if m[1] == "tnote" else ""
            body.append(f"<{tag}>{lead}{put(m[2])}</{tag}>")
            if m[1] == "tnote":
                body.append("</figure>")
        elif line == r"\[":
            eq = []
            label = ""
            for part in lines:
                if part.strip() == r"\]":
                    break
                if m := re.fullmatch(r"\\label\{(.+)\}", part.strip()):
                    label = m[1]
                else:
                    eq.append(part.strip())
            math = put(r"\[" + "\n".join(eq) + r"\]")
            ident = f' id="{label}"' if label else ""
            number = f'<a href="#{label}">({ref[label]})</a>' if label else ""
            body.append(
                f'<div class="equation"{ident}><div tabindex="0">{math}</div>{number}</div>'
            )
        elif m := re.fullmatch(r"\\(tbl|figtitle)\{([^}]+)\}\{(.+)\}", line):
            kind, anchor, title = m.groups()
            title = put(title)
            noun = "Table" if kind == "tbl" else "Figure"
            body.append(
                f'<figure id="{anchor}"><div class="figure-head"><strong>{noun} {ref[anchor]}</strong> {title}</div>'
            )
        elif line.startswith(r"\begin{values}"):
            body.append('<div class="scroll" tabindex="0"><table>')
            headers = []
            for i, part in enumerate(lines):
                if part.strip() == r"\end{values}":
                    break
                cells = (
                    part.replace(r"\midrule", "").strip().removesuffix(r"\\").split("&")
                )
                if i == 0:
                    width = len(cells)
                if len(cells) != width:
                    raise ValueError(part)
                if not headers or r"\midrule" not in headers[-1][0]:
                    headers.append((part, cells))
                    if r"\midrule" in part:
                        columns = zip(*(row for _, row in headers), strict=True)
                        head = [
                            put(" ".join(s.strip() for s in col)) for col in columns
                        ]
                        body.append(
                            "<thead><tr>"
                            + "".join(f'<th scope="col">{s}</th>' for s in head)
                            + "</tr></thead><tbody>"
                        )
                else:
                    body.append(
                        "<tr>" + "".join(f"<td>{put(c)}</td>" for c in cells) + "</tr>"
                    )
            body.append("</tbody></table></div>")
        elif line in (
            r"\summaryplot",
            r"\riskgeometry",
            r"\replicationgrid",
        ) or line.startswith(r"\pic{"):
            name = line[5:-1] if line.startswith(r"\pic{") else line[1:]
            if name == "summaryplot":
                title = "Scaling and Reoptimization at a Common 10% Stressed Risk Limit"
                body.append(f'<figure><div class="figure-head">{title}</div>')
            path = f"docs/site/figures/{name}.svg"
            body.append(
                f'<a href="{path}" class="zoom"><img src="{path}" alt="{title}"><span>SVG ↗</span></a>'
            )
        elif line.startswith(r"\textit{Scaling and Reoptimization"):
            continue
        else:
            body.append("<p>" + put(line) + "</p>")
    body.append("</section>")
    converted = convert(inline)
    article = re.sub(r"@@(\d+)@@", lambda m: converted[int(m[1])], "\n".join(body))
    if (
        article.count("<figure") != article.count("</figure>")
        or '<span class="math' in article
    ):
        raise ValueError("Figure or math conversion error")
    return toc, article
