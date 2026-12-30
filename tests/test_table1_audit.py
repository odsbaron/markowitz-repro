import csv
import json
import tempfile
import unittest
from pathlib import Path

from src.table1_audit import check_replication

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence" / "replication.csv"


class Table1AuditTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "T1.csv"
        with EVIDENCE.open(encoding="utf-8-sig", newline="") as stream:
            self.rows = list(csv.DictReader(stream))
        self.by_key = {(r["strategy"], r["metric"]): r for r in self.rows}

    def write(self, rows):
        with self.path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(self.rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        return self.path

    def test_snapshot_and_reordered_rows(self):
        self.assertEqual(check_replication(EVIDENCE), 39)
        self.assertEqual(check_replication(self.write(reversed(self.rows))), 39)

    def test_recomputed_count_can_change_for_another_run(self):
        row = self.by_key["Robust", "Turnover"]
        row.update(local="458.8", delta="0", display_match="True")
        self.assertEqual(check_replication(self.write(self.rows)), 40)

    def test_missing_and_duplicate_cells(self):
        for rows in (self.rows[:-1], self.rows[:-1] + self.rows[:1]):
            with self.assertRaises(ValueError):
                check_replication(self.write(rows))

    def test_cannot_change_the_reference_even_if_delta_still_agrees(self):
        row = self.by_key["Equal weight", "Return"]
        row.update(paper="13.1", local=str(float(row["local"]) - 1))
        with self.assertRaisesRegex(ValueError, "paper"):
            check_replication(self.write(self.rows))

    def test_bad_units_flags_numbers_and_inapplicable_columns(self):
        for strategy, metric, field, value in (
            ("Equal weight", "Return", "unit", "ratio"),
            ("Equal weight", "Return", "tight", "14.1"),
            ("Robust", "Turnover", "refit_match", "True"),
            ("Robust", "Turnover", "tight_delta", "0"),
            ("Robust", "Turnover", "tight", ""),
            ("Robust", "Turnover", "display_match", "True"),
            ("Markowitz++", "Sharpe", "display_match", "True"),
            ("Tuned Markowitz++", "Sharpe", "refit_match", "True"),
            ("Tuned Markowitz++", "Return", "refit_delta", "nan"),
            ("Tuned Markowitz++", "Return", "refit", "inf"),
            ("Basic Markowitz", "Turnover", "delta", "0.0341985"),
        ):
            with self.subTest(strategy=strategy, metric=metric, field=field):
                row = self.by_key[strategy, metric]
                modified = [
                    dict(r, **{field: value}) if r is row else r for r in self.rows
                ]
                with self.assertRaisesRegex(ValueError, field):
                    check_replication(self.write(modified))

    def test_full_run_compares_values_to_the_independent_results(self):
        row = self.by_key["Equal weight", "Return"]
        (self.path.parent / "m0.json").write_text(json.dumps({"Return": 14.14}))
        with self.assertRaisesRegex(ValueError, "differs from m0.json"):
            check_replication(self.write([row]), results=self.path.parent)
