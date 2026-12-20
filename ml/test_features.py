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

        # Alice (s1): cafe at 9pm triggers timeline_overlap contradiction
        self.assertEqual(rows["s1"]["evidence_count"], 1)
        self.assertEqual(rows["s1"]["contradictions"], 1)
        self.assertEqual(rows["s1"]["alibi_consistency"], 0.0)
        self.assertEqual(rows["s1"]["timeline_matches"], 0)

        # Bob (s2): museum badge door, no contradiction, matches museum location
        self.assertEqual(rows["s2"]["evidence_count"], 1)
        self.assertEqual(rows["s2"]["contradictions"], 0)
        self.assertEqual(rows["s2"]["alibi_consistency"], 0.5)
        self.assertEqual(rows["s2"]["timeline_matches"], 1)

        # Carol (s3): video call at 9pm triggers alibi_conflict contradiction
        self.assertEqual(rows["s3"]["evidence_count"], 1)
        self.assertEqual(rows["s3"]["contradictions"], 1)
        self.assertEqual(rows["s3"]["alibi_consistency"], 0.0)
        self.assertEqual(rows["s3"]["timeline_matches"], 0)


if __name__ == "__main__":
    unittest.main()
