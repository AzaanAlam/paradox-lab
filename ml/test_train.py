"""Tests for ml.train (compatible with pytest and unittest)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import joblib

from ml.dataset import build_dataset_rows
from ml.features import FEATURE_COLUMNS
from ml.train import RANDOM_SEED, split_by_template, train_and_evaluate

REPO_ROOT = Path(__file__).resolve().parent.parent
FULL_FIXTURE = REPO_ROOT / "shared" / "example_case.json"


def _make_case(case_id: str, template: str, culprit_id: str = "s2") -> dict:
    return {
        "case_id": case_id,
        "template": template,
        "title": f"Case {case_id}",
        "suspects": [
            {"suspect_id": "s1", "name": "Alice"},
            {"suspect_id": "s2", "name": "Bob"},
            {"suspect_id": "s3", "name": "Carol"},
        ],
        "clues": [
            {"clue_id": "c1", "description": "Alice was at the cafe at 9pm", "linked_suspect_ids": ["s1"]},
            {"clue_id": "c2", "description": "Bob's badge opened the museum door at 9pm", "linked_suspect_ids": ["s2"]},
            {"clue_id": "c3", "description": "Carol was on a video call at 9pm", "linked_suspect_ids": ["s3"]},
        ],
        "timeline": [
            {"event_id": "e1", "time": "21:00", "description": "Item stolen", "location": "museum"}
        ],
        "solution": {"culprit_id": culprit_id},
    }


class TestMlTrain(unittest.TestCase):
    def test_split_by_template_is_disjoint(self) -> None:
        cases = [
            _make_case("c1", "theft"),
            _make_case("c2", "theft"),
            _make_case("c3", "sabotage"),
            _make_case("c4", "cybercrime"),
        ]
        rows = build_dataset_rows(cases)
        train_rows, test_rows, strategy = split_by_template(rows, test_ratio=0.33, seed=RANDOM_SEED)

        self.assertIn(strategy, {"by_template", "by_case"})
        self.assertTrue(
            {r["template"] for r in train_rows}.isdisjoint({r["template"] for r in test_rows})
        )
        self.assertEqual(len(train_rows) + len(test_rows), len(rows))

    def test_single_template_multi_case_splits_by_case(self) -> None:
        cases = [
            _make_case("c1", "theft"),
            _make_case("c2", "theft"),
            _make_case("c3", "theft"),
            _make_case("c4", "theft"),
        ]
        rows = build_dataset_rows(cases)
        train_rows, test_rows, strategy = split_by_template(rows, test_ratio=0.25, seed=RANDOM_SEED)

        self.assertEqual(strategy, "by_case")
        self.assertTrue(
            {r["case_id"] for r in train_rows}.isdisjoint({r["case_id"] for r in test_rows})
        )
        self.assertEqual(len(train_rows) + len(test_rows), len(rows))

    def test_train_saves_joblib_model_and_reports_metrics(self) -> None:
        cases = [
            _make_case("c1", "theft"),
            _make_case("c2", "sabotage"),
            _make_case("c3", "cybercrime"),
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            model_path = Path(tmp_dir) / "suspect_ranker.joblib"
            metrics = train_and_evaluate(cases, model_path=model_path, seed=RANDOM_SEED)

            self.assertTrue(model_path.exists())
            self.assertEqual(metrics["split_strategy"], "by_template")
            self.assertEqual(metrics["dataset_size"], 9)
            self.assertGreaterEqual(metrics["accuracy"], 0.0)
            self.assertLessEqual(metrics["accuracy"], 1.0)
            self.assertGreaterEqual(metrics["f1"], 0.0)
            self.assertLessEqual(metrics["f1"], 1.0)

            artifact = joblib.load(model_path)
            self.assertEqual(artifact["feature_columns"], list(FEATURE_COLUMNS))
            self.assertEqual(artifact["random_seed"], RANDOM_SEED)
            clf = artifact["model"].named_steps["classifier"]
            self.assertEqual(clf.C, 0.4)
            self.assertEqual(clf.class_weight, "balanced")

    def test_single_fixture_smoke_test(self) -> None:
        with FULL_FIXTURE.open("r", encoding="utf-8") as handle:
            case = json.load(handle)

        with tempfile.TemporaryDirectory() as tmp_dir:
            model_path = Path(tmp_dir) / "smoke.joblib"
            metrics = train_and_evaluate([case], model_path=model_path, seed=RANDOM_SEED)
            self.assertEqual(metrics["split_strategy"], "single_template_smoke_test")
            self.assertEqual(metrics["dataset_size"], 3)
            self.assertTrue(model_path.exists())


if __name__ == "__main__":
    unittest.main()
