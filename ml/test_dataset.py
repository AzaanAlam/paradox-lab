"""Tests for ml.dataset (compatible with pytest and unittest)."""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from ml.dataset import (
    DATASET_COLUMNS,
    build_dataset_rows,
    generate_cases_batch,
    write_dataset_csv,
)
from ml.features import FEATURE_COLUMNS

REPO_ROOT = Path(__file__).resolve().parent.parent
FULL_FIXTURE = REPO_ROOT / "shared" / "example_case.json"


class TestDatasetBuilder(unittest.TestCase):
    def test_fixture_produces_one_row_per_suspect_with_label(self) -> None:
        with FULL_FIXTURE.open("r", encoding="utf-8") as handle:
            case = json.load(handle)

        rows = build_dataset_rows([case])
        self.assertEqual(len(rows), 3)
        self.assertEqual(tuple(rows[0].keys()), DATASET_COLUMNS)
        self.assertNotIn("label", FEATURE_COLUMNS)
        self.assertNotIn("solution", rows[0])

        by_suspect = {r["suspect_id"]: r for r in rows}
        self.assertEqual(by_suspect["s1"]["label"], 0)
        self.assertEqual(by_suspect["s2"]["label"], 1)
        self.assertEqual(by_suspect["s3"]["label"], 0)
        self.assertEqual(by_suspect["s2"]["case_id"], "case_001")
        self.assertEqual(by_suspect["s2"]["template"], "unknown")

    def test_preserves_template_and_writes_csv(self) -> None:
        with FULL_FIXTURE.open("r", encoding="utf-8") as handle:
            case_a = json.load(handle)
        case_a["template"] = "theft"

        case_b = dict(case_a)
        case_b["case_id"] = "case_002"
        case_b["template"] = "sabotage"

        rows = build_dataset_rows([case_a, case_b])
        self.assertEqual(len(rows), 6)

        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = Path(tmp_dir) / "dataset.csv"
            write_dataset_csv(rows, csv_path)

            with csv_path.open("r", encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                self.assertEqual(reader.fieldnames, list(DATASET_COLUMNS))
                loaded = list(reader)

            self.assertEqual(len(loaded), 6)
            self.assertEqual({r["template"] for r in loaded}, {"theft", "sabotage"})

    def test_generate_cases_batch_produces_valid_rows(self) -> None:
        cases = generate_cases_batch(count_per_difficulty=1, template="theft", start_seed=100)
        self.assertEqual(len(cases), 3)
        rows = build_dataset_rows(cases)
        self.assertGreater(len(rows), 3)
        self.assertEqual({r["template"] for r in rows}, {"theft"})
        self.assertEqual(sum(r["label"] for r in rows), len(cases))


if __name__ == "__main__":
    unittest.main()
