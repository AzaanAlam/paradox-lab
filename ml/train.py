"""Train an honest Logistic Regression suspect ranker and export real metrics.

Computes:
  - Disjoint case-level split metrics (`accuracy`, `precision`, `recall`,
    `f1_score`, `top1_case_accuracy`, `confusion_matrix`)
  - Leave-One-Template-Out metrics across `theft`, `missing_person`, `murder`
  - Model feature weights (`feature_weights`) for explainable rankings

Saves:
  - `ml/suspect_ranker.joblib`
  - `ml/ml_metrics.json` (served live by `GET /ml/metrics`)

Usage:
    python ml/train.py
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
import json
import random
import sys
from pathlib import Path
from typing import Any

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ml.dataset import build_dataset_rows, generate_all_templates_batch, write_dataset_csv  # noqa: E402
from ml.features import FEATURE_COLUMNS  # noqa: E402

RANDOM_SEED = 42
DEFAULT_MODEL_PATH = REPO_ROOT / "ml" / "suspect_ranker.joblib"
DEFAULT_METRICS_PATH = REPO_ROOT / "ml" / "ml_metrics.json"
DEFAULT_CSV_PATH = REPO_ROOT / "ml" / "dataset_sample.csv"


def _top1_case_accuracy(model: Pipeline, rows: list[dict[str, Any]]) -> float:
    by_case: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_case[str(row["case_id"])].append(row)
    if not by_case:
        return 0.0

    classes = list(model.classes_)
    pos_idx = classes.index(1)
    hits = 0
    for case_rows in by_case.values():
        matrix = [[float(r[col]) for col in FEATURE_COLUMNS] for r in case_rows]
        probs = model.predict_proba(matrix)
        best_idx = max(range(len(case_rows)), key=lambda i: float(probs[i][pos_idx]))
        if int(case_rows[best_idx]["label"]) == 1:
            hits += 1
    return round(hits / len(by_case), 4)


def _fit_and_score(
    train_rows: list[dict[str, Any]],
    test_rows: list[dict[str, Any]],
    seed: int = RANDOM_SEED,
) -> tuple[Pipeline, dict[str, Any]]:
    x_train = [[float(row[col]) for col in FEATURE_COLUMNS] for row in train_rows]
    y_train = [int(row["label"]) for row in train_rows]
    x_test = [[float(row[col]) for col in FEATURE_COLUMNS] for row in test_rows]
    y_test = [int(row["label"]) for row in test_rows]

    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "classifier",
                LogisticRegression(
                    C=0.4,
                    class_weight="balanced",
                    random_state=seed,
                    max_iter=1000,
                ),
            ),
        ]
    )
    model.fit(x_train, y_train)
    preds = model.predict(x_test)

    acc = round(float(accuracy_score(y_test, preds)), 4)
    prec = round(float(precision_score(y_test, preds, zero_division=0)), 4)
    rec = round(float(recall_score(y_test, preds, zero_division=0)), 4)
    f1 = round(float(f1_score(y_test, preds, zero_division=0)), 4)
    cm = confusion_matrix(y_test, preds, labels=[0, 1]).tolist()
    top1 = _top1_case_accuracy(model, test_rows)

    return model, {
        "accuracy": acc,
        "precision": prec,
        "recall": rec,
        "f1_score": f1,
        "top1_case_accuracy": top1,
        "confusion_matrix": cm,
    }


def split_by_template(
    rows: list[dict[str, Any]],
    test_ratio: float = 0.25,
    seed: int = RANDOM_SEED,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], str]:
    """Disjoint case-level GroupShuffleSplit (or template holdout on tiny sets).

    Ensures suspects from the same `case_id` never leak across train and test.
    """
    rng = random.Random(seed)
    case_ids = [str(row["case_id"]) for row in rows]
    unique_cases = sorted(set(case_ids))
    templates = sorted({str(row["template"]) for row in rows})

    # On full datasets (5+ cases) or single-template multi-case sets (2+ cases),
    # use sklearn's GroupShuffleSplit grouped by `case_id`.
    if len(unique_cases) >= 5 or (len(templates) == 1 and len(unique_cases) >= 2):
        splitter = GroupShuffleSplit(n_splits=1, test_size=test_ratio, random_state=seed)
        train_idx, test_idx = next(splitter.split(rows, groups=case_ids))
        train_rows = [rows[i] for i in train_idx]
        test_rows = [rows[i] for i in test_idx]
        return train_rows, test_rows, "by_case"

    if len(templates) >= 2:
        shuffled_t = list(templates)
        rng.shuffle(shuffled_t)
        test_templates = {shuffled_t[0]}
        train_rows = [row for row in rows if row["template"] not in test_templates]
        test_rows = [row for row in rows if row["template"] in test_templates]
        return train_rows, test_rows, "by_template"

    return list(rows), list(rows), "single_template_smoke_test"


def train_and_evaluate(
    cases: list[dict[str, Any]],
    model_path: Path = DEFAULT_MODEL_PATH,
    metrics_path: Path | None = None,
    seed: int = RANDOM_SEED,
    test_ratio: float = 0.25,
) -> dict[str, Any]:
    """Train Logistic Regression, evaluate honestly, and save model + metrics JSON."""
    rows = build_dataset_rows(cases)
    if not rows:
        raise ValueError("Cannot train on an empty dataset.")

    train_rows, test_rows, split_strategy = split_by_template(
        rows,
        test_ratio=test_ratio,
        seed=seed,
    )

    y_train = [int(row["label"]) for row in train_rows]
    if len(set(y_train)) < 2:
        raise ValueError("Training split must include both culprit (1) and innocent (0) labels.")

    model, scores = _fit_and_score(train_rows, test_rows, seed=seed)

    # Extract readable feature weights from LogisticRegression coef_
    clf: LogisticRegression = model.named_steps["classifier"]
    weights = {
        col: round(float(w), 4)
        for col, w in zip(FEATURE_COLUMNS, clf.coef_[0])
    }

    # Leave-One-Template-Out validation when multiple templates exist
    templates = sorted({str(row["template"]) for row in rows})
    template_holdout: dict[str, dict[str, Any]] = {}
    if len(templates) >= 2:
        for held_out in templates:
            t_train = [r for r in rows if r["template"] != held_out]
            t_test = [r for r in rows if r["template"] == held_out]
            if len({int(r["label"]) for r in t_train}) < 2 or not t_test:
                continue
            _, t_scores = _fit_and_score(t_train, t_test, seed=seed)
            template_holdout[held_out] = {
                "accuracy": t_scores["accuracy"],
                "precision": t_scores["precision"],
                "recall": t_scores["recall"],
                "f1_score": t_scores["f1_score"],
                "top1_case_accuracy": t_scores["top1_case_accuracy"],
            }

    train_case_count = len({r["case_id"] for r in train_rows})
    test_case_count = len({r["case_id"] for r in test_rows})

    metrics_payload: dict[str, Any] = {
        "model_available": True,
        "model_type": "StandardScaler + LogisticRegression(C=0.4, class_weight='balanced')",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "random_seed": seed,
        "dataset_cases": len(cases),
        "dataset_suspect_rows": len(rows),
        "train_cases": train_case_count,
        "test_cases": test_case_count,
        "split_strategy": (
            "GroupShuffleSplit on case_id (75%/25%) + Leave-One-Template-Out validation"
            if template_holdout
            else split_strategy
        ),
        "feature_names": list(FEATURE_COLUMNS),
        "feature_weights": weights,
        "accuracy": scores["accuracy"],
        "precision": scores["precision"],
        "recall": scores["recall"],
        "f1_score": scores["f1_score"],
        "top1_case_accuracy": scores["top1_case_accuracy"],
        "confusion_matrix": scores["confusion_matrix"],
        "template_holdout_metrics": template_holdout,
        "limitations": [
            f"Trained on {len(cases)} procedurally generated mysteries ({len(rows)} suspect rows), not real-world cases.",
            "Does NOT call the Logic Solver rules — learns purely from statistical suspect traits and clue metadata.",
            "Strong red-herring suspects with high motive and circumstantial clues can be ranked #1 by ML even when the Logic Solver proves them impossible.",
        ],
    }

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "feature_columns": list(FEATURE_COLUMNS),
            "feature_weights": weights,
            "random_seed": seed,
            "num_cases": len(cases),
            "dataset_size": len(rows),
            "metrics": metrics_payload,
        },
        model_path,
    )

    if metrics_path is not None:
        metrics_path.parent.mkdir(parents=True, exist_ok=True)
        metrics_path.write_text(json.dumps(metrics_payload, indent=2), encoding="utf-8")

    return {
        "model_path": str(model_path),
        "random_seed": seed,
        "num_cases": len(cases),
        "dataset_size": len(rows),
        "train_size": len(train_rows),
        "test_size": len(test_rows),
        "split_strategy": split_strategy,
        "accuracy": scores["accuracy"],
        "precision": scores["precision"],
        "recall": scores["recall"],
        "f1": scores["f1_score"],
        "top1_case_accuracy": scores["top1_case_accuracy"],
        "confusion_matrix": scores["confusion_matrix"],
        "feature_weights": weights,
        "template_holdout_metrics": template_holdout,
    }


def main() -> None:
    """Generate 315 cases across 3 templates, save CSV, train model, write ml_metrics.json."""
    cases = generate_all_templates_batch(count_per_difficulty=35, start_seed=1)
    rows = build_dataset_rows(cases)
    write_dataset_csv(rows, DEFAULT_CSV_PATH)
    metrics = train_and_evaluate(
        cases,
        model_path=DEFAULT_MODEL_PATH,
        metrics_path=DEFAULT_METRICS_PATH,
        seed=RANDOM_SEED,
    )

    print(
        f"Dataset size: {metrics['dataset_size']} suspect rows across {metrics['num_cases']} case(s)"
    )
    print(
        f"Split: {metrics['split_strategy']} "
        f"(train={metrics['train_size']}, test={metrics['test_size']})"
    )
    print(f"Accuracy:           {metrics['accuracy']:.4f}")
    print(f"Precision:          {metrics['precision']:.4f}")
    print(f"Recall:             {metrics['recall']:.4f}")
    print(f"F1 score:           {metrics['f1']:.4f}")
    print(f"Top-1 Case Acc:     {metrics['top1_case_accuracy']:.4f}")
    print(f"Confusion Matrix:   {metrics['confusion_matrix']}")
    print(f"Saved model:        {metrics['model_path']}")
    print(f"Saved metrics JSON: {DEFAULT_METRICS_PATH}")


if __name__ == "__main__":
    main()
