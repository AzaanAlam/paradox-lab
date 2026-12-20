"""Pytest tests for difficulty settings in the case generator."""

import sys
from pathlib import Path

# Make `app` (backend) and `solver` (repo root) importable.
BACKEND_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_ROOT.parent
for p in (str(BACKEND_ROOT), str(REPO_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.services.generator import DIFFICULTY_SETTINGS  # noqa: E402
from app.services.validator import generate_valid_case, validate_case  # noqa: E402

LEVELS = ("easy", "medium", "hard")
CASES_PER_LEVEL = 10


def _in_range(value, pair):
    low, high = pair
    return low <= value <= high


def test_each_level_generates_valid_cases_in_range():
    print()
    for level in LEVELS:
        settings = DIFFICULTY_SETTINGS[level]
        tries = []

        for i in range(CASES_PER_LEVEL):
            case, attempt = generate_valid_case(
                template="theft", difficulty=level, seed=i * 100, max_tries=50
            )
            tries.append(attempt)

            # Counts must be inside the difficulty ranges.
            suspect_count = len(case["suspects"])
            clue_count = len(case["clues"])
            assert _in_range(suspect_count, settings["suspects"]), (
                f"{level} suspects {suspect_count} not in {settings['suspects']}"
            )
            assert _in_range(clue_count, settings["clues"]), (
                f"{level} clues {clue_count} not in {settings['clues']}"
            )

            # Every generated case must validate as unique with no errors.
            result = validate_case(case)
            assert result["label"] == "unique", f"{level} case {i}: {result['label']}"
            assert result["errors"] == [], f"{level} case {i}: {result['errors']}"

        avg_tries = sum(tries) / len(tries)
        print(f"{level}: avg tries = {avg_tries:.2f}")
