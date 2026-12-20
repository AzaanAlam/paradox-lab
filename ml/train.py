"""Train a Logistic Regression suspect ranker with a fixed seed and template split.

Reuses `ml.dataset.build_dataset_rows` (which reads features from public fields
only and keeps `label` strictly separate).

Usage:
    python ml/train.py
"""

from __future__ import annotations

import random
import sys
from pathlib import Path
from typing import Any

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ml.dataset import build_dataset_rows, load_case_files  # noqa: E402
from ml.features import FEATURE_COLUMNS  # noqa: E402

RANDOM_SEED = 42
DEFAULT_MODEL_PATH = REPO_ROOT / "ml" / "suspect_ranker.joblib"


def split_by_template(
    rows: list[dict[str, Any]],
    test_ratio: float = 0.25,
    seed: int = RANDOM_SEED,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], bool]:
    """Split dataset rows by `template` so no template spans train and test.

    Returns `(train_rows, test_rows, used_single_template_fallback)`.
    """
    templates = sorted({str(row["template"]) for row in rows})
    if len(templates) < 2:
        # Only one template/case exists right now; use it for both splits so
        # the pipeline can be smoke-tested until the generator adds more cases.
        return list(rows), list(rows), True

    rng = random.Random(seed)
    shuffled = list(templates)
    rng.shuffle(shuffled)

    test_count = max(1, round(len(shuffled) * test_ratio))
    test_count = min(test_count, len(shuffled) - 1)
    test_templates = set(shuffled[:test_count])

    train_rows = [row for row in rows if row["template"] not in test_templates]
    test_rows = [row for row in rows if row["template"] in test_templates]
    return train_rows, test_rows, False


def train_and_evaluate(
    cases: list[dict[str, Any]],
    model_path: Path = DEFAULT_MODEL_PATH,
    seed: int = RANDOM_SEED,
    test_ratio: float = 0.25,
) -> dict[str, Any]:
    """Train Logistic Regression, evaluate accuracy/F1, and save via Joblib."""
    rows = build_dataset_rows(cases)
    if not rows:
        raise ValueError("Cannot train on an empty dataset.")

    train_rows, test_rows, is_fallback = split_by_template(
        rows,
        test_ratio=test_ratio,
        seed=seed,
    )

    x_train = [[float(row[col]) for col in FEATURE_COLUMNS] for row in train_rows]
    y_train = [int(row["label"]) for row in train_rows]
    x_test = [[float(row[col]) for col in FEATURE_COLUMNS] for row in test_rows]
    y_test = [int(row["label"]) for row in test_rows]

    if len(set(y_train)) < 2:
        raise ValueError("Training split must include both culprit (1) and innocent (0) labels.")

    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(random_state=seed, max_iter=1000)),
        ]
    )
    model.fit(x_train, y_train)
    preds = model.predict(x_test)

    accuracy = float(accuracy_score(y_test, preds))
    f1 = float(f1_score(y_test, preds, zero_division=0))

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "feature_columns": list(FEATURE_COLUMNS),
            "random_seed": seed,
            "num_cases": len(cases),
            "dataset_size": len(rows),
        },
        model_path,
    )

    return {
        "model_path": str(model_path),
        "random_seed": seed,
        "num_cases": len(cases),
        "dataset_size": len(rows),
        "train_size": len(train_rows),
        "test_size": len(test_rows),
        "split_strategy": "single_template_smoke_test" if is_fallback else "by_template",
        "accuracy": accuracy,
        "f1": f1,
    }


def main() -> None:
    """Train on shared/example_case.json and print metrics."""
    fixture_paths = [REPO_ROOT / "shared" / "example_case.json"]
    cases = load_case_files(fixture_paths)
    metrics = train_and_evaluate(cases, model_path=DEFAULT_MODEL_PATH, seed=RANDOM_SEED)

    print(
        f"Dataset size: {metrics['dataset_size']} suspect rows across {metrics['num_cases']} case(s)"
    )
    print(
        f"Split: {metrics['split_strategy']} "
        f"(train={metrics['train_size']}, test={metrics['test_size']})"
    )
    print(f"Random seed: {metrics['random_seed']}")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"F1 score: {metrics['f1']:.4f}")
    print(f"Saved model: {metrics['model_path']}")
    if metrics["split_strategy"] == "single_template_smoke_test":
        print(
            "Warning: Only 1 fixture/template is available; a model trained on one case is "
            "meaningless. Retrain after the generator creates many cases."
        )


if __name__ == "__main__":
    main()
