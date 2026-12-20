"""Tests for ml.features (compatible with pytest and unittest)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from ml.features import FEATURE_COLUMNS, FORBIDDEN_KEYS, ID_COLUMNS, extract_features

REPO_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_FIXTURE = REPO_ROOT / "shared" / "example_case_public.json"
FULL_FIXTURE = REPO_ROOT / "shared" / "example_case.json"


class TestExtractFeatures(unittest.TestCase):
    def _load(self, path: Path) -> dict:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def test_columns_and_no_answer_leakage(self) -> None:
        full_case = self._load(FULL_FIXTURE)
        rows = extract_features(full_case)

        self.assertEqual(len(rows), len(full_case["suspects"]))
        expected = set(ID_COLUMNS + FEATURE_COLUMNS)
        for row in rows:
            self.assertEqual(set(row.keys()), expected)
            self.assertTrue(FORBIDDEN_KEYS.isdisjoint(row.keys()))

    def test_solution_is_completely_ignored(self) -> None:
        public_case = self._load(PUBLIC_FIXTURE)
        full_case = self._load(FULL_FIXTURE)
        tampered = dict(full_case)
        tampered["solution"] = {"culprit_id": "s999"}

        self.assertEqual(extract_features(full_case), extract_features(public_case))
        self.assertEqual(extract_features(tampered), extract_features(public_case))

    def test_example_case_feature_values(self) -> None:
        rows = {row["suspect_id"]: row for row in extract_features(self._load(PUBLIC_FIXTURE))}

        # Alice (s1): verified alibi (cafe at 9pm), high alibi_reliability, 0 supporting clues
        self.assertEqual(rows["s1"]["total_linked_clues"], 1.0)
        self.assertEqual(rows["s1"]["supporting_clue_count"], 0.0)
        self.assertEqual(rows["s1"]["alibi_reliability"], 0.92)

        # Bob (s2): museum badge door, low alibi_reliability, 1 verified supporting clue
        self.assertEqual(rows["s2"]["total_linked_clues"], 1.0)
        self.assertEqual(rows["s2"]["supporting_clue_count"], 1.0)
        self.assertEqual(rows["s2"]["alibi_reliability"], 0.12)

        # Carol (s3): verified video call alibi, 0 supporting clues
        self.assertEqual(rows["s3"]["total_linked_clues"], 1.0)
        self.assertEqual(rows["s3"]["supporting_clue_count"], 0.0)
        self.assertEqual(rows["s3"]["alibi_reliability"], 0.95)


if __name__ == "__main__":
    unittest.main()
