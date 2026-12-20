"""Tests for ml.rank (compatible with pytest and unittest)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ml.rank import rank
from ml.train import RANDOM_SEED, train_and_evaluate

REPO_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_FIXTURE = REPO_ROOT / "shared" / "example_case_public.json"
FULL_FIXTURE = REPO_ROOT / "shared" / "example_case.json"


class TestRankFunction(unittest.TestCase):
    def test_missing_model_returns_model_not_trained(self) -> None:
        with PUBLIC_FIXTURE.open("r", encoding="utf-8") as handle:
            public_case = json.load(handle)

        with tempfile.TemporaryDirectory() as tmp_dir:
            missing_path = Path(tmp_dir) / "does_not_exist.joblib"
            result = rank(public_case, model_path=missing_path)

        self.assertEqual(result, {"status": "model not trained", "rankings": []})

    def test_trained_model_returns_descending_rankings(self) -> None:
        with FULL_FIXTURE.open("r", encoding="utf-8") as handle:
            full_case = json.load(handle)
        with PUBLIC_FIXTURE.open("r", encoding="utf-8") as handle:
            public_case = json.load(handle)

        with tempfile.TemporaryDirectory() as tmp_dir:
            model_path = Path(tmp_dir) / "model.joblib"
            train_and_evaluate([full_case], model_path=model_path, seed=RANDOM_SEED)

            result = rank(public_case, model_path=model_path)

        self.assertEqual(result["status"], "ok")
        rankings = result["rankings"]
        self.assertEqual(len(rankings), 3)
        for item in rankings:
            self.assertTrue({"suspect_id", "score"}.issubset(item.keys()))

        scores = [item["score"] for item in rankings]
        self.assertEqual(scores, sorted(scores, reverse=True))
        for score in scores:
            self.assertGreaterEqual(score, 0.0)
            self.assertLessEqual(score, 1.0)
        # Runtime probabilities are normalized across suspects to sum to 1.0.
        self.assertAlmostEqual(sum(scores), 1.0, places=3)
        self.assertEqual(rankings[0]["suspect_id"], "s2")


if __name__ == "__main__":
    unittest.main()
