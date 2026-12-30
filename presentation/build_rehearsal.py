"""Build both offline rehearsal pages from the local PDF, speaker notes and Q&A."""

import base64
import html
import json
import re
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent
PARTS = [("A", 1, 7), ("B", 8, 12), ("C", 13, 18), ("附页", 19, 20)]


def clean(text):
    """Keep link labels while avoiding any external files in the reader."""
    return html.escape(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text), quote=False)


def stamp(t):
    return f"{t // 60:02d}:{t % 60:02d}"


def image_uri(page):
    # Glyph outlines preserve the equations without any local fonts or web access.
    svg = page.get_svg_image(text_as_path=True)
    if "<image" in svg or re.search(r'href="(?!#)', svg):
        raise ValueError(f"External or raster image in slide {page.number + 1}")
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def navigation(names, titles, english):
    parts = []
    for speaker, first, last in PARTS:
        nums = "".join(
            f'<button class="index" data-go="{i}" aria-label="{page_label(i, english)}" '
            f'title="{html.escape(titles[i - 1])}">{i:02d}</button>'
            for i in range(first, last + 1)
        )
        tag = (
            speaker + " · " + names[speaker]
            if speaker in names
            else ("Backup" if english else "附页")
        )
        parts.append(
            f'<div class="part"><button class="partTitle" data-go="{first}">{tag}</button>'
            f'<div class="nums">{nums}</div></div>'
        )
    return "\n".join(parts)


def page_label(i, english):
    return f"Slide {i}" if english else f"第 {i} 页"


def questions(qa, english):
    cards = []
    for i, chunk in enumerate(re.split(r"^## ", qa.strip(), flags=re.MULTILINE)[1:], 1):
        q, a, hint = chunk.strip().split("\n\n")
        number, title = q.split("　", 1)
        if english:
            title, hint = english["questions"][i - 1]
        if int(number) != i:
            raise ValueError(f"Out-of-order question {number}")
        cards.append(
            f'<details class="question" id="q{i}"><summary><b>{i:02d}</b>'
            f'<span>{clean(title)}</span></summary><div class="answer">'
            f'<p lang="en">{clean(a)}</p><p class="hint">{clean(hint)}</p></div></details>'
        )
    if len(cards) != 26:
        raise ValueError("Expected 26 questions")
    return "\n".join(cards)


def slides(pdf, notes, titles, names, appendix, english):
    elapsed = 0
    cards = []
    for i, page in enumerate(pdf, 1):
        title = titles[i - 1]
        if title not in " ".join(page.get_text().split()):
            raise ValueError(f"Slide {i} does not match its notes")
        if i <= len(notes):
            note = notes[i - 1]
            sec, speaker = note["seconds"], note["speaker"]
            meta = (
                f"<strong>{speaker} · {names[speaker]}</strong>"
                f"<span>{stamp(elapsed)} – {stamp(elapsed + sec)}</span>"
            )
            body = (
                f'<p class="cue">{clean(note["cue"])}</p>'
                f'<p lang="en" class="speech">{clean(note["text"])}</p>'
            )
            elapsed += sec
        else:
            sec = 0
            meta = (
                "<strong>Backup</strong><span>Q&A</span>"
                if english
                else "<strong>附页</strong><span>答辩备查</span>"
            )
            body = f'<p class="cue">{clean(appendix.strip())}</p>'
        label = page_label(i, english)
        zoom = "Enlarge " if english else "放大"
        cards.append(
            f'<article class="slide" id="p{i}" data-sec="{sec}">\n'
            f'<button class="picture" aria-label="{zoom}{label}">'
            f'<img src="{image_uri(page)}" width="1600" height="1200" '
            f'alt="{label} · {html.escape(title)}"></button>\n'
            f'<div class="copy"><div class="meta"><span>{i:02d} / 20</span>{meta}</div>'
            f'<h2 lang="en">{clean(title)}</h2>{body}</div></article>'
        )
    return "\n".join(cards)


def build(language="en"):
    labels = json.loads((ROOT / "rehearsal_ui.json").read_text(encoding="utf-8"))
    english = (
        json.loads((ROOT / "rehearsal_en.json").read_text(encoding="utf-8"))
        if language == "en"
        else None
    )
    notes = json.loads((ROOT / "notes.json").read_text(encoding="utf-8"))
    md = (ROOT / "Speaker_Notes.md").read_text(encoding="utf-8")
    opening, qa = md.split("# 答辩准备\n\n")
    intro, appendix = opening.split("# 附页索引\n\n")
    _, introtext, *blocks = intro.strip().split("\n\n")
    names = dict(re.findall(r"([ABC]) 为 ([a-zA-Z]+)", introtext))
    if len(notes) != 18 or len(blocks) != len(notes) * 3:
        raise ValueError("Expected 18 main slides")
    for speaker, first, last in PARTS[:3]:
        part = notes[first - 1 : last]
        if (
            any(n["speaker"] != speaker for n in part)
            or sum(n["seconds"] for n in part) != 300
        ):
            raise ValueError(f"Check assignments and timing for speaker {speaker}")
    titles = []
    for i, note in enumerate(notes):
        heading, cue, text = blocks[3 * i : 3 * i + 3]
        start = f"## {i + 1} · {note['speaker']} · {note['seconds']} 秒 · "
        if not heading.startswith(start) or (cue, text) != (note["cue"], note["text"]):
            raise ValueError(
                f"Speaker_Notes.md differs from notes.json on slide {i + 1}"
            )
        titles.append(heading.removeprefix(start))
    if english:
        introtext, appendix = english["intro"], english["appendix"]
        for note, cue in zip(notes, english["cues"], strict=True):
            note["cue"] = cue
    with pymupdf.open(ROOT / "Portfolio_Risk.pdf") as pdf:
        if len(pdf) != 20:
            raise ValueError("Expected 20 slides")
        titles.extend(pdf[i].get_text().splitlines()[0] for i in (18, 19))
        replacements = {
            **{key: label[language] for key, label in labels.items()},
            "INTRO": clean(introtext),
            "NAV": navigation(names, titles, english),
            "CARDS": slides(pdf, notes, titles, names, appendix, english),
            "QA": questions(qa, english),
        }
    template = (ROOT / "rehearsal_template.html").read_text(encoding="utf-8")
    result = re.sub(r"@@(\w+)@@", lambda m: replacements[m[1]], template)
    if result.count('src="data:image/svg+xml;base64,') != 20 or "@@" in result:
        raise ValueError("Missing or unresolved template data")
    return result


if __name__ == "__main__":
    for language, filename in [("en", "Rehearsal.html"), ("zh", "Rehearsal-zh.html")]:
        path = ROOT / filename
        path.write_text(build(language), encoding="utf-8")
        print(
            f"{path.name}: {path.stat().st_size:,} bytes, 20 slides, 18 scripts, 26 questions"
        )
