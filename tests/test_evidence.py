"""Mutate a disposable copy of released tables to check independent invariants."""

import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from src.check_evidence import (
    ROOT,
    check_charts,
    check_drawdown,
    check_estimators,
    check_scaling,
    check_study,
)


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = shutil.copytree(ROOT / "evidence", Path(tmp.name) / "evidence")

    def rewrite(self, file, edit):
        path = self.directory / f"{file}.csv"
        with path.open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        edit(rows)
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

    def test_order_does_not_matter(self):
        for table in ("paths", "windows", "contrasts", "annual", "scaling"):
            self.rewrite(table, list.reverse)
        study = check_study(self.directory)
        check_scaling(self.directory, *study[:3])
        check_charts(ROOT / "presentation/series.json", *study[1:])

    def test_duplicate_key_with_unchanged_row_count(self):
        self.rewrite("paths", lambda rows: rows[0].update(rows[1]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            check_study(self.directory)

    def test_monthly_drawdown_must_follow_the_calendar_and_match_the_peak(self):
        study = check_study(self.directory)
        scaled = check_scaling(self.directory, *study[:3])
        check_drawdown(self.directory, scaled)
        self.rewrite("drawdown", list.reverse)
        with self.assertRaisesRegex(ValueError, "chronological"):
            check_drawdown(self.directory, scaled)
        self.rewrite("drawdown", list.reverse)
        self.rewrite("drawdown", lambda rows: rows[0].update(scaled_none=60))
        with self.assertRaisesRegex(ValueError, "maximum"):
            check_drawdown(self.directory, scaled)

    def test_wrong_window_denominator(self):
        self.rewrite("windows", lambda rows: rows[0].update(count=4311))
        with self.assertRaisesRegex(ValueError, "count"):
            check_study(self.directory)

    def test_reversed_delta_and_wrong_crossing(self):
        study = check_study(self.directory)
        self.rewrite("scaling_pairs", lambda rows: rows[0].update(mean_delta=2.63))
        with self.assertRaisesRegex(ValueError, "mean_delta"):
            check_scaling(self.directory, *study[:3])
        self.rewrite("contrasts", lambda rows: rows[0].update(lambda_star=""))
        with self.assertRaisesRegex(ValueError, "lambda_star"):
            check_study(self.directory)

    def test_execution_must_reconcile_to_optimized_accounts(self):
        study = check_study(self.directory)
        check_estimators(self.directory, *study[:2])
        self.rewrite("execution", lambda rows: rows[0].update(drawdown_pct=14.47))
        with self.assertRaisesRegex(ValueError, "drawdown_pct"):
            check_estimators(self.directory, *study[:2])

    def test_hold_and_estimator_records_reject_impossible_values(self):
        study = check_study(self.directory)
        for table, field, value in [
            ("execution", "drawdown_pct", -1),
            ("execution", "turnover_x", -1),
            ("execution", "volatility_pct", -1),
            ("execution", "spread_pct", -1),
            ("execution", "exceed_pct", 101),
            ("execution", "exceed_pct", 0.5),  # 20.92 of 4,184 windows
            ("execution", "exceed_pct", 0),  # positive overshoot with no exceedance
            ("estimators", "Drawdown", 101),
            ("estimators", "repeated_spread_pct", -1),
            ("estimators", "repeated_turnover_x", 9999),
            ("estimators", "other_above_days", 12.5),
            ("estimators", "other_above_days", 0),
        ]:
            with self.subTest(table=table, field=field, value=value):
                filename = f"{table}.csv"

                def mutate(rows, field=field, value=value):
                    row = next(
                        r
                        for r in rows
                        if r["estimator"] == "second"
                        and r.get("policy", "hold") == "hold"
                    )
                    row[field] = value

                try:
                    self.rewrite(table, mutate)
                    with self.assertRaisesRegex(ValueError, field):
                        check_estimators(self.directory, *study[:2])
                finally:
                    shutil.copyfile(
                        ROOT / "evidence" / filename, self.directory / filename
                    )

    def test_hold_shortfall_and_excess_cannot_cancel(self):
        study = check_study(self.directory)

        def mutate(rows):
            row = next(r for r in rows if r["policy"] == "hold")
            row.update(under_pp=-1, over_pp=float(row["mae_pp"]) + 1)

        self.rewrite("execution", mutate)
        with self.assertRaisesRegex(ValueError, "under_pp"):
            check_estimators(self.directory, *study[:2])

    def test_turnover_reconciles_to_reported_metric(self):
        study = check_study(self.directory)
        self.rewrite("turnover", lambda rows: rows[0].update(post_spread_x=25))
        with self.assertRaisesRegex(ValueError, "post_spread_x"):
            check_estimators(self.directory, *study[:2])

    def test_published_loss_crossings_and_rankings(self):
        # Reported precision in docs/replication-audit.md, computed from
        # the two unrounded loss lines rather than stored crossing values.
        with (self.directory / "execution.csv").open(newline="") as stream:
            rows = {
                (row["estimator"], row["policy"], row["arm"]): row
                for row in csv.DictReader(stream)
            }
        for model, policy, expected in [
            ("centered", "all", "1.834"),
            ("centered", "hold", "1.928"),
            ("second", "all", "1.870"),
            ("second", "hold", "1.971"),
        ]:
            c, j = [rows[model, policy, arm] for arm in ("cov", "both")]
            du = float(c["under_pp"]) - float(j["under_pp"])
            do = float(j["over_pp"]) - float(c["over_pp"])
            self.assertEqual(f"{du / do:.3f}", expected)
            self.assertGreater(du - do, 0)
            self.assertLess(du - 2 * do, 0)

    def test_bad_source_or_stale_chart(self):
        study = check_study(self.directory)
        self.rewrite("annual", lambda rows: rows[0].update(interaction="inf"))
        with self.assertRaisesRegex(ValueError, "nonfinite"):
            check_study(self.directory)
        data = json.loads((ROOT / "presentation/series.json").read_text())
        data["asymmetric"]["series"]["Both"][2] = 2.041
        stale = self.directory / "series.json"
        stale.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "asymmetric"):
            check_charts(stale, *study[1:])
