"""Rank suspects using the saved Logistic Regression model.

Returns a clear `"model not trained"` status when the Joblib model file does not
exist yet, so callers never crash before training has run.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import joblib

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ml.features import FEATURE_COLUMNS, extract_features  # noqa: E402

DEFAULT_MODEL_PATH = REPO_ROOT / "ml" / "suspect_ranker.joblib"


def rank(
    public_case: dict[str, Any],
    model_path: Path = DEFAULT_MODEL_PATH,
) -> dict[str, Any]:
    """Return suspects ranked descending by estimated culprit probability.

    Output shape:
      - Trained:   `{"status": "ok", "rankings": [{"suspect_id": ..., "score": ...}]}`
      - Untrained: `{"status": "model not trained", "rankings": []}`
    """
    if not model_path.exists():
        return {"status": "model not trained", "rankings": []}

    artifact = joblib.load(model_path)
    model = artifact["model"]
    feature_columns = artifact.get("feature_columns", list(FEATURE_COLUMNS))

    feature_rows = extract_features(public_case)
    if not feature_rows:
        return {"status": "ok", "rankings": []}

    matrix = [[float(row[col]) for col in feature_columns] for row in feature_rows]
    probabilities = model.predict_proba(matrix)

    # Find the column index for class 1 (culprit).
    classes = list(model.classes_)
    culprit_index = classes.index(1)

    rankings = [
        {
            "suspect_id": str(row["suspect_id"]),
            "score": round(float(probs[culprit_index]), 4),
        }
        for row, probs in zip(feature_rows, probabilities)
    ]
    rankings.sort(key=lambda item: item["score"], reverse=True)

    return {"status": "ok", "rankings": rankings}


def main() -> None:
    """Run ranking on shared/example_case_public.json and print JSON."""
    fixture = REPO_ROOT / "shared" / "example_case_public.json"
    with fixture.open("r", encoding="utf-8") as handle:
        public_case = json.load(handle)

    print(json.dumps(rank(public_case), indent=2))


if __name__ == "__main__":
    main()
