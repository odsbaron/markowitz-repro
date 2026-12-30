"""Render the standalone English talk from presentation sources and public tables."""

import json
import re
from pathlib import Path

import deck_figures as plots
import deck_video
from deck_concepts import diagram
from deck_data import METRICS, data
from deck_loss import loss, seeds
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs/site"
PRESENTATION = ROOT / "presentation"


def main():
    source = (PRESENTATION / "Portfolio_Risk.tex").read_text()
    roster = re.findall(r"\\Member\{(\w+)\}\{(\d+)\}", source)
    notes = json.loads((PRESENTATION / "notes.json").read_text())
    if len(roster) != 3 or len(notes) != 18 or source.count(r"\begin{frame}") != 20:
        raise ValueError("Check the roster, scripts and slide order before publishing")
    # The web diagrams have their own captions and no equation tags.
    notes[2]["text"] = notes[2]["text"].replace(
        "purple line", "purple line of equal return"
    )
    notes[15]["text"] = notes[15]["text"].replace(
        "using windows of 252 returns", "starting with windows of 252 returns"
    )
    walkthrough = json.loads((PRESENTATION / "walkthrough.json").read_text())
    steps = walkthrough["slides"]
    if len(steps) != 20 or any(not page for page in steps):
        raise ValueError("Every slide needs a narration cue")
    d = data()
    figures = {
        1: plots.bowl(),
        2: plots.vol_bars(d),
        **{i: diagram(i) for i in range(3, 9)},
        11: plots.slope(d),
        12: plots.drawdown(d),
        13: plots.contributions(d, risk=True),
        14: plots.contributions(d, risk=False),
        15: loss(d),
        16: seeds(d),
        17: plots.execution(d),
    }
    env = Environment(
        loader=FileSystemLoader(SITE),
        undefined=StrictUndefined,
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    html = env.get_template("deck.html.j2").render(
        roster=roster,
        notes=notes,
        steps=steps,
        speech=[[cue["say"] for cue in page] for page in steps],
        times=[[cue["at_ms"] / 1000 for cue in page] for page in steps],
        fig=figures,
        d=d,
        metrics=METRICS,
        matches=sum(sum(row) for _, row in d["matrix"]),
        source_ids=re.findall(r'\bid="([^"]+)"', (ROOT / "overview.html").read_text()),
    )
    if re.findall(r'<section id="slide-(\d+)"', html) != [str(i) for i in range(1, 21)]:
        raise ValueError("Expected slides 1 through 20 in order")
    deck_video.publish(env, PRESENTATION, html, walkthrough)
    (ROOT / "index.html").write_text(html.strip() + "\n")


if __name__ == "__main__":
    main()
