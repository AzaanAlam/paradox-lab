"""Case validation for Paradox Lab.

validate_case() checks a case dict's structure (required fields, unique IDs,
resolvable references) and then runs the solver to label it "unique",
"ambiguous", or "unsolvable". generate_valid_case() keeps generating cases
until it finds one that validates as unique.
"""

import sys
from pathlib import Path

# The solver lives in the sibling `solver/` package at the repo root, so add the
# repo root to sys.path (matching the pattern in backend/app/main.py).
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.services.generator import generate_case  # noqa: E402
from solver.solver import solve  # noqa: E402


# Required fields for each object type, so a missing key is reported clearly.
TOP_LEVEL_FIELDS = ("case_id", "title", "suspects", "clues", "timeline", "solution")
SUSPECT_FIELDS = ("suspect_id", "name")
CLUE_FIELDS = ("clue_id", "description", "linked_suspect_ids")
EVENT_FIELDS = ("event_id", "time", "description", "location")
SOLUTION_FIELDS = ("culprit_id",)


def validate_case(case):
    """Validate a case dict and label it via the solver.

    Returns {"label": "unique" | "ambiguous" | "unsolvable", "errors": [...]}.
    """
    errors = []

    if not isinstance(case, dict):
        return {"label": "unsolvable", "errors": ["case must be a dict"]}

    # 1. Required top-level fields.
    for field in TOP_LEVEL_FIELDS:
        if field not in case:
            errors.append(f"missing required field: {field}")

    suspects = case.get("suspects", []) or []
    clues = case.get("clues", []) or []
    timeline = case.get("timeline", []) or []
    solution = case.get("solution", {}) or {}

    # 2. Required nested fields + collect IDs for reference checks.
    suspect_ids = []
    for suspect in suspects:
        if not isinstance(suspect, dict):
            errors.append("suspect entry must be a dict")
            continue
        for field in SUSPECT_FIELDS:
            if field not in suspect:
                errors.append(f"suspect missing field: {field}")
        if "suspect_id" in suspect:
            suspect_ids.append(suspect["suspect_id"])

    clue_ids = []
    for clue in clues:
        if not isinstance(clue, dict):
            errors.append("clue entry must be a dict")
            continue
        for field in CLUE_FIELDS:
            if field not in clue:
                errors.append(f"clue missing field: {field}")
        if "clue_id" in clue:
            clue_ids.append(clue["clue_id"])

    event_ids = []
    for event in timeline:
        if not isinstance(event, dict):
            errors.append("timeline entry must be a dict")
            continue
        for field in EVENT_FIELDS:
            if field not in event:
                errors.append(f"timeline event missing field: {field}")
        if "event_id" in event:
            event_ids.append(event["event_id"])

    for field in SOLUTION_FIELDS:
        if field not in solution:
            errors.append(f"solution missing field: {field}")

    # 3. Unique IDs.
    for label, ids in (("suspect_id", suspect_ids), ("clue_id", clue_ids), ("event_id", event_ids)):
        if len(ids) != len(set(ids)):
            errors.append(f"duplicate {label}")

    # 4. References must resolve to a known suspect.
    culprit_id = solution.get("culprit_id")
    if culprit_id is not None and culprit_id not in suspect_ids:
        errors.append(f"solution.culprit_id references unknown suspect: {culprit_id!r}")

    for clue in clues:
        if not isinstance(clue, dict):
            continue
        for linked in clue.get("linked_suspect_ids", []) or []:
            if linked not in suspect_ids:
                errors.append(f"clue references unknown suspect: {linked!r}")

    # 5. Run the solver and map its status to the label.
    try:
        result = solve(case)
        label = result["status"]
        # If the solver is confident but disagrees with the declared solution,
        # that is a validation error (the case is internally inconsistent).
        if label == "unique" and result["candidate_solutions"]:
            if culprit_id is not None and result["candidate_solutions"][0] != culprit_id:
                errors.append(
                    "solver found a different unique culprit than solution.culprit_id"
                )
    except Exception as exc:  # noqa: BLE001 - a malformed case must not crash validation
        label = "unsolvable"
        errors.append(f"solver could not run: {exc}")

    return {"label": label, "errors": errors}


def generate_valid_case(template="theft", difficulty="easy", seed=None, max_tries=50):
    """Generate cases until one validates as unique.

    Returns (case, tries). Seeds advance seed, seed+1, ... when `seed` is an
    integer; a None seed just retries with fresh randomness. Raises RuntimeError
    after max_tries attempts.
    """
    current_seed = seed
    for attempt in range(1, max_tries + 1):
        case = generate_case(template=template, difficulty=difficulty, seed=current_seed)
        result = validate_case(case)
        if result["label"] == "unique" and not result["errors"]:
            return case, attempt
        if current_seed is not None:
            current_seed += 1

    raise RuntimeError(
        f"could not generate a unique {template} case after {max_tries} tries"
    )
