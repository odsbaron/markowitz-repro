"""Keep the slide layers, presenter cues, transcript and video on the same timeline."""

import json
import re
import shutil
import subprocess
import unittest
from html import unescape
from pathlib import Path

from scripts.deck_video import subtitles

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "presentation"


class WalkthroughTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((MEDIA / "walkthrough.json").read_text())
        cls.slides = cls.data["slides"]
        cls.html = (ROOT / "index.html").read_text()
        cls.player = (ROOT / "video.html").read_text()
        cls.deck = json.loads(
            cls.html.split('id="deck-data">')[1].split("</script>")[0]
        )

    def test_every_step_has_notes_and_a_destination(self):
        pages = re.findall(
            r'<section id="slide-\d+"[^>]*>(.*?)</section>', self.html, re.DOTALL
        )
        self.assertEqual((len(pages), sum(map(len, self.slides))), (20, 60))
        script = (MEDIA / "Walkthrough.md").read_text()
        self.assertEqual(script.count("[Step "), 60)
        for n, (html, cues) in enumerate(zip(pages, self.slides, strict=True), 1):
            self.assertEqual(self.deck["speech"][n - 1], [c["say"] for c in cues])
            self.assertEqual(
                self.deck["times"][n - 1], [c["at_ms"] / 1000 for c in cues]
            )
            if n > 1:
                self.assertEqual(
                    list(map(int, re.findall(r'data-cue="(\d+)"', html))),
                    list(range(1, len(cues) + 1)),
                )
            self.assertTrue(
                all(
                    1 <= int(j) <= len(cues)
                    for j in re.findall(r'data-from="(\d+)"', html)
                )
            )
            for j, cue in enumerate(cues, 1):
                link = f"#slide-{n}" + (f"-step-{j}" if j > 1 else "")
                self.assertIn(f'id="{link[1:]}"', self.html)
                self.assertIn(f'href="index.html{link}"', self.player)
                self.assertIn(cue["say"], script)
                self.assertIn(cue["say"], unescape(self.player))

    def test_marks_and_captions(self):
        steps = [c for page in self.slides for c in page]
        ends = [c["at_ms"] for c in steps[1:]] + [self.data["duration_ms"]]
        times = [float(s) for s in re.findall(r'data-start="([^"]+)"', self.player)]
        self.assertEqual(times, [c["at_ms"] / 1000 for c in steps])
        self.assertEqual(times[0], 0)
        text = []
        for cue, end in zip(steps, ends, strict=True):
            parts = list(subtitles(cue, end))
            self.assertEqual(
                " ".join(" ".join(s.split()) for _, _, s in parts), cue["say"]
            )
            self.assertTrue(all(len(s.splitlines()) <= 2 for _, _, s in parts))
            text.extend(s for _, _, s in parts)
        vtt = (MEDIA / "Walkthrough.vtt").read_text()
        self.assertEqual(
            json.loads(
                self.player.split('id="offline-captions">')[1].split("</script>")[0]
            ),
            vtt,
        )
        self.assertEqual(
            ["\n".join(c.splitlines()[1:]) for c in vtt.strip().split("\n\n")[1:]], text
        )
        srt = (MEDIA / "Walkthrough.srt").read_text()
        self.assertEqual(
            ["\n".join(c.splitlines()[2:]) for c in srt.strip().split("\n\n")], text
        )

    def test_captions_cannot_leak_into_another_step(self):
        cue = self.slides[0][0]
        with self.assertRaises(ValueError):
            list(subtitles(cue, self.slides[1][0]["at_ms"] - 1000))

    @unittest.skipUnless(shutil.which("ffprobe"), "ffprobe is optional")
    def test_video_chapters_and_final_hold(self):
        info = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-of",
                    "json",
                    "-show_streams",
                    "-show_chapters",
                    MEDIA / "Walkthrough.mp4",
                ]
            )
        )
        streams = {s["codec_type"]: s for s in info["streams"]}
        video = streams["video"]
        self.assertEqual((video["width"], video["height"]), (1920, 1080))
        self.assertEqual(streams["subtitle"]["tags"]["language"], "eng")
        self.assertEqual(streams["audio"]["tags"]["language"], "eng")
        self.assertEqual(
            [round(float(c["start_time"]) * 1000) for c in info["chapters"]],
            [p[0]["at_ms"] for p in self.slides],
        )
        for stream in ("video", "audio"):
            self.assertAlmostEqual(
                float(streams[stream]["duration"]),
                self.data["duration_ms"] / 1000,
                delta=0.1,
            )
