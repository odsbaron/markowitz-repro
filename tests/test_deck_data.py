"""Verify slide data and rendered SVG geometry directly against published evidence."""

import csv
import unittest
from datetime import date
from decimal import Decimal
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

from scripts import deck_figures, deck_loss
from scripts.deck_data import PORTFOLIOS, data


def rows(name):
    path = Path(__file__).resolve().parents[1] / "evidence" / f"{name}.csv"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def svg(markup):
    root = ET.fromstring(markup)
    for node in root.iter():  # Inline and standalone SVGs differ in namespace.
        node.tag = node.tag.rsplit("}", 1)[-1]
    return root


def coords(node, *names):
    return tuple(float(node.attrib[k]) for k in names)


def points(path):
    return [tuple(map(float, p.split())) for p in path[1:].split("L")]


def loss(row, penalty):
    return float(row["under_pp"]) + penalty * float(row["over_pp"])


class DeckDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.deck = data()
        cls.baseline = {r["arm"]: r for r in rows("scaling") if r["seed"] == "1"}
        cls.crossings = {
            f"{r['length']}-{r['seed']}": float(r["lambda_star"])
            for r in rows("contrasts")
            if float(r["eta"]) == 0.02 and float(r["percentile"]) == 20
        }

    def test_matrix_at_printed_precision(self):
        cells = {}
        for r in rows("replication"):
            precision = Decimal("0.01" if r["metric"] == "Sharpe" else "0.1")
            actual = Decimal(r["local"]).quantize(precision)
            cells[r["strategy"], r["metric"]] = actual == Decimal(r["paper"])
        metrics = ("Return", "Volatility", "Sharpe", "Turnover", "Leverage", "Drawdown")
        expected = [
            [name, [cells[key, m] for m in metrics]] for key, name in PORTFOLIOS.items()
        ]
        self.assertEqual(len(cells), 48)
        self.assertEqual(self.deck["matrix"], expected)

    def test_monthly_drawdown_paths_and_peaks(self):
        months = [
            [r["month"], float(r["scaled_none"]), float(r["cov"])]
            for r in sorted(rows("drawdown"), key=lambda r: r["month"])
        ]
        self.assertEqual(len(months), 205)
        self.assertEqual(self.deck["months"], months)
        chart = svg(deck_figures.drawdown(self.deck))
        # Use the grid as the coordinate scale.
        grid = chart.findall("line")
        left, right, top = coords(grid[0], "x1", "x2", "y1")
        ticks = [
            float(t.text[:-1]) for t in chart.findall("text") if t.text.endswith("%")
        ]
        scale = (float(grid[len(ticks) - 1].get("y1")) - top) / max(ticks)
        paths = chart.findall(".//path[@stroke]")
        labels = chart.findall("g[circle]")
        for area in chart.findall(".//path"):
            if area.get("d").endswith("Z"):
                self.assertIn(area.get("d").split("V")[0], [p.get("d") for p in paths])
        step = (right - left) / (len(months) - 1)
        for col, path, label in zip((2, 1), paths, labels, strict=True):
            curve = points(path.get("d"))
            for i, (row, (x, y)) in enumerate(zip(months, curve, strict=True)):
                self.assertAlmostEqual(x, left + step * i, delta=0.006)
                self.assertAlmostEqual(y, top + scale * row[col], delta=0.006)
            peak = max(range(len(months)), key=lambda i: months[i][col])
            arm = "scaled_none" if col == 1 else "cov"
            observed = float(self.baseline[arm]["dd_pct"])
            self.assertAlmostEqual(months[peak][col], observed, places=4)
            month = date.fromisoformat(months[peak][0] + "-01").strftime("%b %Y")
            self.assertEqual(coords(label.find("circle"), "cx", "cy"), curve[peak])
            self.assertEqual(
                [t.text for t in label.findall("text")],
                [f"{months[peak][col]:.2f}%", month],
            )

    def test_variance_and_tracking_components(self):
        for risk, fields in [
            (True, ("nominal_variance_share_pct", "stress_addon_share_pct")),
            (False, ("under_pp", "over_pp")),
        ]:
            display = "{:.2f}%".format if risk else "{:.3f}".format
            chart = svg(deck_figures.contributions(self.deck, risk))
            expected = [
                float(self.baseline[a][k]) for a in ("cov", "both") for k in fields
            ]
            bars = chart.findall("g[rect]")
            widths = [float(g.find("rect").get("width")) for g in bars]
            scale = sum(widths) / sum(expected)
            self.assertGreater(scale, 0)
            for value, width, bar in zip(expected, widths, bars, strict=True):
                self.assertEqual(bar.findtext("text"), display(value))
                self.assertAlmostEqual(width, value * scale, delta=0.02)
            metric = "nominal_pct" if risk else "mae_pp"
            totals = [float(self.baseline[a][metric]) for a in ("cov", "both")]
            captions = [
                t.text.split()[0] for t in chart.findall("text") if t.text[0].isdigit()
            ]
            self.assertEqual(captions, list(map(display, totals)))

    def test_loss_lines_and_crossing(self):
        chart = svg(deck_loss.loss(self.deck))
        marker = chart.find(".//g[@id='loss-marker']")
        left, dx, origin, dy = coords(
            marker, "data-left", "data-dx", "data-origin", "data-dy"
        )
        lines = [p.get("d") for p in chart.iter("path") if "L" in p.get("d")]
        dots = marker.findall("circle")
        for arm, line, dot in zip(("cov", "both"), lines, dots, strict=True):
            row = self.baseline[arm]
            for cost, (x, y) in zip((0, 4), points(line), strict=True):
                self.assertAlmostEqual(x, left + cost * dx)
                self.assertAlmostEqual(y, origin - dy * loss(row, cost), delta=0.001)
            self.assertAlmostEqual(
                float(dot.get("cy")), origin - dy * loss(row, 2), delta=0.001
            )
        crossing = self.crossings["252-1"]
        x, y = coords(chart.find(".//circle[@cx]"), "cx", "cy")
        self.assertAlmostEqual(x, left + dx * crossing, delta=0.001)
        self.assertAlmostEqual(
            y, origin - dy * loss(self.baseline["cov"], crossing), delta=0.001
        )
        self.assertIn(f"{crossing:.3f}", " ".join(chart.itertext()))

    def test_crossings_by_seed(self):
        # The window selector reuses the same inputs for three lengths and ten seeds.
        self.assertEqual(len(self.crossings), 30)
        self.assertEqual(self.deck["windows"].keys(), self.crossings.keys())
        for key, pair in self.deck["windows"].items():
            (uc, oc), (uj, oj) = pair["cov"], pair["both"]
            self.assertAlmostEqual((uc - uj) / (oj - oc), self.crossings[key])
        chart = svg(deck_loss.seeds(self.deck))
        bars = chart.find(".//g[@id='seed-bars']")
        base, scale = coords(bars, "data-base", "data-dy")
        for i, bar in zip(range(1, 11), bars, strict=True):
            value = self.crossings[f"252-{i}"]
            self.assertEqual(bar.get("data-seed"), str(i))
            self.assertEqual(bar.findtext("text"), f"{value:.3f}")
            y, height = coords(bar.find("rect"), "y", "height")
            self.assertAlmostEqual(height, scale * value, delta=0.001)
            self.assertAlmostEqual(y + height, base, delta=0.001)

    def test_execution_crossings(self):
        cases = {(r["estimator"], r["policy"], r["arm"]): r for r in rows("execution")}
        chart = svg(deck_figures.execution(self.deck))
        ticks = {
            float(t.text): float(t.get("x"))
            for t in chart.findall("text")
            if t.text[0].isdigit()
        }
        a, b = min(ticks), max(ticks)
        order = product(("centered", "second"), ("all", "hold"))
        scale = (ticks[b] - ticks[a]) / (b - a)
        for key, mark in zip(order, chart.findall("g[circle]"), strict=True):
            cov, joint = (cases[*key, arm] for arm in ("cov", "both"))
            # At lambda=1 the loss is MAE. Solve for the extra penalty from there.
            gain = float(cov["mae_pp"]) - float(joint["mae_pp"])
            value = 1 + gain / (float(joint["over_pp"]) - float(cov["over_pp"]))
            self.assertEqual(mark.findtext("text"), f"{value:.3f}")
            (x,) = coords(mark.find("circle"), "cx")
            self.assertAlmostEqual(x, ticks[a] + (value - a) * scale, delta=0.006)
