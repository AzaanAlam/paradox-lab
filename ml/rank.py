"""Rank suspects using the saved Logistic Regression model and load real metrics.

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
DEFAULT_METRICS_PATH = REPO_ROOT / "ml" / "ml_metrics.json"


def _top_feature_factors(model: Any, feature_columns: list[str], vector: list[float], limit: int = 3) -> list[dict[str, Any]]:
    """Compute signed per-feature linear contributions `z_i * w_i` for explainability."""
    try:
        scaler = model.named_steps["scaler"]
        clf = model.named_steps["classifier"]
        z = scaler.transform([vector])[0]
        weights = clf.coef_[0]
        contribs = [
            {
                "feature": col,
                "contribution": round(float(zi * wi), 3),
                "direction": "suspicious" if (zi * wi) >= 0 else "clearing",
            }
            for col, zi, wi in zip(feature_columns, z, weights)
        ]
        contribs.sort(key=lambda item: abs(item["contribution"]), reverse=True)
        return contribs[:limit]
    except Exception:
        return []


def rank(
    public_case: dict[str, Any],
    model_path: Path = DEFAULT_MODEL_PATH,
) -> dict[str, Any]:
    """Return suspects ranked descending by estimated culprit probability."""
    if not model_path.exists():
        return {"status": "model not trained", "rankings": []}

    artifact = joblib.load(model_path)
    model = artifact["model"]
    feature_columns = list(artifact.get("feature_columns", list(FEATURE_COLUMNS)))

    feature_rows = extract_features(public_case)
    if not feature_rows:
        return {"status": "ok", "rankings": []}

    matrix = [[float(row[col]) for col in feature_columns] for row in feature_rows]
    probabilities = model.predict_proba(matrix)

    classes = list(model.classes_)
    culprit_index = classes.index(1)

    # Score each suspect independently, then normalize raw predict_proba
    # outputs across the case's suspects so probabilities sum to 1.0.
    raw_scores = [float(probs[culprit_index]) for probs in probabilities]
    total_score = sum(raw_scores)
    if total_score > 0.0:
        norm_scores = [score / total_score for score in raw_scores]
    else:
        norm_scores = [1.0 / len(raw_scores)] * len(raw_scores)

    rankings = [
        {
            "suspect_id": str(row["suspect_id"]),
            "score": round(float(score), 4),
            "top_factors": _top_feature_factors(model, feature_columns, vec),
        }
        for row, vec, score in zip(feature_rows, matrix, norm_scores)
    ]
    rankings.sort(key=lambda item: item["score"], reverse=True)

    return {"status": "ok", "rankings": rankings}


def get_ml_metrics(metrics_path: Path = DEFAULT_METRICS_PATH) -> dict[str, Any]:
    """Load persisted ML evaluation metrics JSON (never hardcoded)."""
    if not metrics_path.exists():
        return {
            "model_available": False,
            "message": "Model metrics not found. Run `python ml/train.py` to train.",
        }
    return json.loads(metrics_path.read_text(encoding="utf-8"))


def main() -> None:
    fixture = REPO_ROOT / "shared" / "example_case_public.json"
    with fixture.open("r", encoding="utf-8") as handle:
        public_case = json.load(handle)
    print(json.dumps(rank(public_case), indent=2))


if __name__ == "__main__":
    main()
