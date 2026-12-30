"""Re-record the animated deck using a time-aligned narration or the published audio."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PRESENTATION = ROOT / "presentation"
VIDEO = PRESENTATION / "Walkthrough.mp4"

STYLE = """
.ready body{grid-template-rows: 76px minmax(0,1fr) 144px}
header nav, .ready .source button, .toolbar,.source .icon, .cursor{display:none!important}
header {font-size:22px;height:76px;border-bottom:0; padding:0 80px}
header .brand{font-size:1.5em}
header .brand img{width:34px;height:34px}
header #vidnum{margin-left:auto;color:var(--blue);font-weight:550;font-variant-numeric:tabular-nums;letter-spacing:.04em}
.slide{padding:1.2vw 80px .35em}
.source{font-size:23px;min-height:32px}
.segments{height:20px;margin:0 80px}
.segments a:before,.segments a[aria-current]:before{height:5px;transition:none}
.body{align-items:center}
#slide-15 input{visibility:hidden;height:2px}
#slide-16 select{appearance:none;padding-left:0}
#slide-16 select,#slide-15 input{border:0}
#seed-bars *{transition:none!important}
.files .icon{display:none}
"""


def freeze(page, k, j, total):
    return page.evaluate(
        """([k,j,l])=>{
    document.querySelector('#vidnum').innerText=String(k).padStart(2,'0')+' / 20     ·     Step '+j+' of '+l;
    document.body.dispatchEvent(new KeyboardEvent('keydown',{key:k+j===2?'r':' ',bubbles:true}));
    const slide=document.querySelector('section:not([hidden])');
    if(slide.id!=='slide-'+k || +slide.dataset.step!==j)throw Error(slide.id+' '+slide.dataset.step);
    window.effects=slide.getAnimations({subtree:true}).filter(x=>x instanceof CSSAnimation && x.playState!=='finished' && !x.effect.target.closest('.pending'));
    for(const a of effects){a.pause();a.currentTime=0}
    return Math.max(0,...effects.map(a=>a.effect.getComputedTiming().endTime));
    }""",
        [k, j, total],
    )


def capture(directory, data):
    """Drive the same Space handler as a live presentation. Hold each completed reveal."""
    frames = []
    titles = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(
            viewport={"width": 1920, "height": 1080}, reduced_motion="no-preference"
        )
        page.goto((ROOT / "index.html").as_uri())
        page.wait_for_selector(".ready")
        page.add_style_tag(content=STYLE)
        page.evaluate(
            """document.querySelector('header').insertAdjacentHTML('beforeend','<span id="vidnum"></span>')"""
        )
        for k, slide in enumerate(data["slides"], 1):
            titles.append(page.locator(f"#title-{k}").text_content().strip())
            for j, step in enumerate(slide, 1):
                duration = freeze(page, k, j, len(slide))
                for ms in [
                    *range(40, int(duration), 80),
                    round(duration / 40) * 40 + 40,
                ]:
                    page.evaluate("t=>{for(const a of effects)a.currentTime=t}", ms)
                    name = f"{k:02}-{j}-{ms:04}.png"
                    page.screenshot(path=directory / name)
                    frames.append((step["at_ms"] + ms - 40, name))
                page.evaluate("for(const a of effects)a.finish()")
            print(f"Slide {k} complete", flush=True)
        browser.close()
    with (directory / "frames.txt").open("w") as out:
        for (start, name), (end, _) in zip(
            frames, frames[1:] + [(data["duration_ms"], None)], strict=True
        ):
            if end <= start:
                raise ValueError(f"Overlapping animation at {start} milliseconds")
            print(f"file '{name}'\nduration {(end - start) / 1000:.3f}", file=out)
        print(f"file '{frames[-1][1]}'", file=out)
    with (directory / "chapters.txt").open("w") as out:
        print(";FFMETADATA1\ntitle=Robust Portfolio Optimization", file=out)
        starts = [p[0]["at_ms"] for p in data["slides"]] + [data["duration_ms"]]
        for n, title in enumerate(titles):
            print(
                f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={starts[n]}\nEND={starts[n + 1]}\ntitle={title}",
                file=out,
            )


def render(source, output):
    data = json.loads((PRESENTATION / "walkthrough.json").read_text())
    duration = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=duration",
            "-of",
            "csv=p=0",
            source,
        ],
        text=True,
    )
    if abs(float(duration) * 1000 - data["duration_ms"]) > 100:
        raise ValueError(
            "The audio duration does not match the timing in walkthrough.json"
        )
    if source == output or output.exists():
        raise ValueError("Choose a new output filename")
    with tempfile.TemporaryDirectory() as work:
        capture(Path(work), data)
        # B-frame reordering can drop the long final hold in a variable-rate stream.
        subprocess.run(
            [
                "ffmpeg",
                "-n",
                "-v",
                "error",
                "-f",
                "concat",
                "-i",
                "frames.txt",
                "-i",
                source,
                "-i",
                PRESENTATION / "Walkthrough.srt",
                "-f",
                "ffmetadata",
                "-i",
                "chapters.txt",
                "-map",
                "0:v",
                "-map",
                "1:a:0",
                "-map",
                "2:s",
                "-map_metadata",
                "3",
                "-map_chapters",
                "3",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "18",
                "-bf",
                "0",
                "-fps_mode:v",
                "vfr",
                "-g",
                "55",
                "-force_key_frames",
                "expr:gte(t,n_forced*5)",
                *(
                    ["-c:a", "copy"]
                    if source == VIDEO
                    else ["-c:a", "aac", "-b:a", "112k"]
                ),
                "-c:s",
                "mov_text",
                "-metadata:s:s:0",
                "language=eng",
                "-metadata:s:a:0",
                "language=eng",
                "-disposition:s:0",
                "0",
                "-movflags",
                "+faststart",
                output,
            ],
            cwd=work,
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--audio", type=Path, default=VIDEO)
    options = parser.parse_args()
    render(options.audio.resolve(), options.output.resolve())
