"""Export a timestamped script, captions and a player from the web presentation cues."""

import re
from html import unescape
from itertools import pairwise

BASE = "https://odsbaron.github.io/markowitz-repro/"


def timecode(ms, *, short=False):
    minutes, seconds = divmod(ms // 1000, 60)
    stamp = f"{minutes:02d}:{seconds:02d}"
    return stamp if short else f"00:{stamp}.{ms % 1000:03d}"


def split_caption(words):
    """Keep sentences together and break long clauses at natural reading points."""
    if len(" ".join(words)) <= 74 or len(words) < 6:
        return [" ".join(words)]
    pos = min(
        range(3, len(words) - 2),
        key=lambda i: (
            abs(len(words) / 2 - i)
            - 2 * words[i - 1].endswith(",")
            - 1 * (words[i] in {"and", "or", "so", "but", "when", "to"})
        ),
    )
    return split_caption(words[:pos]) + split_caption(words[pos:])


def caption_lines(phrase):
    if len(phrase) <= 42:
        return phrase
    # Balance the two lines instead of leaving a single word below a full line.
    split = min(
        (i for i, c in enumerate(phrase) if c == " "),
        key=lambda i: abs(2 * i - len(phrase)),
    )
    return phrase[:split] + "\n" + phrase[split + 1 :]


def phrases(cue):
    return [
        phrase
        for sentence in re.split(r"(?<=[.?!]) ", cue["say"])
        for phrase in split_caption(sentence.split())
    ]


def subtitles(cue, end):
    # Each offset marks a phrase boundary fitted to a pause in the recording.
    times = [cue["at_ms"] + offset for offset in cue["caption_ms"]]
    if times[0] < cue["at_ms"] or times[-1] > end:
        raise ValueError("Captions must stay inside their step")
    for phrase, (start, stop) in zip(phrases(cue), pairwise(times), strict=True):
        if start >= stop:
            raise ValueError("Invalid subtitle interval")
        yield start, stop, caption_lines(phrase)


def publish(env, presentation, deck_html, walkthrough):
    duration = walkthrough["duration_ms"]
    pages = walkthrough["slides"]
    titles = [
        unescape(re.sub("<[^>]*>", "", t))
        for t in re.findall(r'<h[12] id="title-\d+">(.+?)</h[12]>', deck_html)
    ]
    script = [
        "# Robust Portfolio Optimization",
        "",
        f"[Watch the lecture]({BASE}video.html) · [Present the slides]({BASE}) · [English subtitles](Walkthrough.srt)",
        "",
        "Each timestamp opens the corresponding part of the video. Use the step links to rehearse at your own pace.",
        "",
    ]
    cues = []
    chapters = []
    for n, (title, page) in enumerate(zip(titles, pages, strict=True), 1):
        start = page[0]["at_ms"]
        chapters.append(
            {
                "slide": n,
                "title": title,
                "time": timecode(start, short=True),
                "start": start / 1000,
            }
        )
        script += [f"## {n:02d} · {title}", ""]
        for step, cue in enumerate(page, 1):
            ms = cue["at_ms"]
            link = f"#slide-{n}" + (f"-step-{step}" if step > 1 else "")
            if step < len(page) and not all(
                cue.get(k) for k in ("formula", "detail", "title")
            ):
                raise ValueError(f"Incomplete slide {n} step {step}")
            cues.append(
                {
                    "slide": n,
                    "step": step,
                    "link": link,
                    "time": timecode(ms, short=True),
                    "start": ms / 1000,
                    "say": cue["say"],
                }
            )
            script += [
                f"[{timecode(ms, short=True)}]({BASE}video.html?t={ms / 1000:g}) · [Step {step}]({BASE}{link})",
                "",
                cue["say"],
                "",
            ]
    marks = [cue["at_ms"] for page in pages for cue in page] + [duration]
    if marks[0] != 0 or any(a >= b for a, b in pairwise(marks)):
        raise ValueError("Lecture times must start at zero and increase")
    vtt, srt = ["WEBVTT", ""], []
    index = 0
    for cue, end in zip((c for p in pages for c in p), marks[1:], strict=True):
        for a, b, caption in subtitles(cue, end):
            index += 1
            timing = f"{timecode(a)} --> {timecode(b)}"
            vtt += [timing, caption, ""]
            srt += [str(index), timing.replace(".", ","), caption, ""]
    for ext, lines in [("vtt", vtt), ("srt", srt), ("md", script)]:
        (presentation / f"Walkthrough.{ext}").write_text(
            "\n".join(lines).rstrip() + "\n"
        )
    (presentation.parent / "video.html").write_text(
        env.get_template("video.html.j2")
        .render(
            chapters=chapters,
            cues=cues,
            vtt="\n".join(vtt),
            duration=timecode(round(duration / 1000) * 1000, short=True),
        )
        .strip()
        + "\n"
    )
