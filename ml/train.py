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

from ml.dataset import build_dataset_rows, generate_all_templates_batch  # noqa: E402
from ml.features import FEATURE_COLUMNS  # noqa: E402

RANDOM_SEED = 42
DEFAULT_MODEL_PATH = REPO_ROOT / "ml" / "suspect_ranker.joblib"


def split_by_template(
    rows: list[dict[str, Any]],
    test_ratio: float = 0.25,
    seed: int = RANDOM_SEED,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], str]:
    """Split dataset rows by `template` so no template spans train and test.

    If only one template exists (currently only `theft` is implemented) but
    multiple cases exist, fall back to a disjoint `by_case` split so test cases
    remain unseen. Returns `(train_rows, test_rows, split_strategy)`.
    """
    templates = sorted({str(row["template"]) for row in rows})
    rng = random.Random(seed)

    if len(templates) >= 2:
        shuffled = list(templates)
        rng.shuffle(shuffled)
        test_count = max(1, min(round(len(shuffled) * test_ratio), len(shuffled) - 1))
        test_templates = set(shuffled[:test_count])
        train_rows = [row for row in rows if row["template"] not in test_templates]
        test_rows = [row for row in rows if row["template"] in test_templates]
        return train_rows, test_rows, "by_template"

    case_ids = sorted({str(row["case_id"]) for row in rows})
    if len(case_ids) >= 2:
        shuffled_cases = list(case_ids)
        rng.shuffle(shuffled_cases)
        test_count = max(1, min(round(len(shuffled_cases) * test_ratio), len(shuffled_cases) - 1))
        test_cases = set(shuffled_cases[:test_count])
        train_rows = [row for row in rows if row["case_id"] not in test_cases]
        test_rows = [row for row in rows if row["case_id"] in test_cases]
        return train_rows, test_rows, "by_case"

    return list(rows), list(rows), "single_template_smoke_test"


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

    train_rows, test_rows, split_strategy = split_by_template(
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
        "split_strategy": split_strategy,
        "accuracy": accuracy,
        "f1": f1,
    }


def main() -> None:
    """Train across theft, missing_person, and murder (90 cases) and print metrics."""
    cases = generate_all_templates_batch(count_per_difficulty=10, start_seed=1)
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
    elif metrics["split_strategy"] == "by_case":
        print(
            "Note: Only the 'theft' template exists so far, so splitting fell back to disjoint "
            "case_ids. Add sabotage/cybercrime templates for true cross-template evaluation."
        )


if __name__ == "__main__":
    main()
