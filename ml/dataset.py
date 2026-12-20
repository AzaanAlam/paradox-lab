"""Build a labeled suspect CSV dataset from one or more full case JSON files.

Features are computed by `ml.features.extract_features`, which never receives
solution fields. The target `label` (1 = culprit, 0 = innocent) is read
separately from each case's private `solution.culprit_id`.

Usage:
    python ml/dataset.py
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from ml.features import FEATURE_COLUMNS, extract_features  # noqa: E402

DIFFICULTIES: tuple[str, ...] = ("easy", "medium", "hard")
TEMPLATES: tuple[str, ...] = ("theft", "missing_person", "murder")

DATASET_COLUMNS: tuple[str, ...] = ("case_id", "template", "suspect_id") + FEATURE_COLUMNS + ("label",)


def _case_template(case: dict[str, Any]) -> str:
    """Return the case's template name, defaulting to 'unknown' when absent."""
    template = case.get("template")
    if isinstance(template, str) and template.strip():
        return template.strip().lower()
    return "unknown"


def build_dataset_rows(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Convert full cases (with private `solution`) into labeled suspect rows."""
    dataset_rows: list[dict[str, Any]] = []

    for case in cases:
        culprit_id = str(case["solution"]["culprit_id"])
        template = _case_template(case)

        # Strip private `solution` before calling extract_features.
        public_case = {key: value for key, value in case.items() if key != "solution"}
        feature_rows = extract_features(public_case)

        for feat in feature_rows:
            suspect_id = str(feat["suspect_id"])
            row = {
                "case_id": str(feat["case_id"]),
                "template": template,
                "suspect_id": suspect_id,
                **{col: feat[col] for col in FEATURE_COLUMNS},
                "label": int(suspect_id == culprit_id),
            }
            dataset_rows.append(row)

    return dataset_rows


def write_dataset_csv(rows: list[dict[str, Any]], output_path: Path) -> Path:
    """Write dataset rows to a CSV file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(DATASET_COLUMNS))
        writer.writeheader()
        for row in rows:
            writer.writerow({col: row[col] for col in DATASET_COLUMNS})
    return output_path


def load_case_files(paths: list[Path]) -> list[dict[str, Any]]:
    """Load JSON case dictionaries from disk."""
    loaded: list[dict[str, Any]] = []
    for path in paths:
        with path.open("r", encoding="utf-8") as handle:
            loaded.append(json.load(handle))
    return loaded


def generate_cases_batch(
    count_per_difficulty: int = 20,
    template: str = "theft",
    start_seed: int = 1,
) -> list[dict[str, Any]]:
    """Generate a reproducible batch of valid unique cases using backend's generator."""
    from app.services.validator import generate_valid_case

    cases: list[dict[str, Any]] = []
    seed = start_seed
    for difficulty in DIFFICULTIES:
        for _ in range(count_per_difficulty):
            case_dict, _ = generate_valid_case(
                template=template,
                difficulty=difficulty,
                seed=seed,
            )
            seed += 1
            case_with_meta = dict(case_dict)
            case_with_meta["template"] = template
            cases.append(case_with_meta)
    return cases


def generate_all_templates_batch(
    count_per_difficulty: int = 10,
    start_seed: int = 1,
) -> list[dict[str, Any]]:
    """Generate valid unique cases across theft, missing_person, and murder."""
    cases: list[dict[str, Any]] = []
    seed = start_seed
    for template in TEMPLATES:
        batch = generate_cases_batch(
            count_per_difficulty=count_per_difficulty,
            template=template,
            start_seed=seed,
        )
        cases.extend(batch)
        seed += count_per_difficulty * len(DIFFICULTIES)
    return cases


def main() -> None:
    """Generate ml/dataset_sample.csv across all 3 templates (90 cases)."""
    output_path = REPO_ROOT / "ml" / "dataset_sample.csv"

    cases = generate_all_templates_batch(count_per_difficulty=10, start_seed=1)
    rows = build_dataset_rows(cases)
    write_dataset_csv(rows, output_path)
    print(f"Wrote {len(rows)} rows from {len(cases)} generated case(s) to {output_path}")


if __name__ == "__main__":
    main()
