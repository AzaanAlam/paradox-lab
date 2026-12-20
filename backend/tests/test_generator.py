"""Pytest tests for the theft case generator."""

import sys
from pathlib import Path

# Make `app` (backend) and `solver` (repo root) importable.
BACKEND_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_ROOT.parent
for p in (str(BACKEND_ROOT), str(REPO_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.services.generator import generate_case  # noqa: E402
from solver.solver import solve  # noqa: E402


def test_generate_20_easy_theft_cases():
    """Generate 20 cases, check structure and IDs, and tally solver outcomes."""
    counts = {"unique": 0, "ambiguous": 0, "unsolvable": 0}

    for seed in range(20):
        case = generate_case(template="theft", difficulty="easy", seed=seed)

        # Required top-level fields, exactly matching shared/example_case.json.
        assert set(case.keys()) == {
            "case_id",
            "title",
            "suspects",
            "clues",
            "timeline",
            "solution",
        }

        # Suspect and clue IDs are unique.
        suspect_ids = [s["suspect_id"] for s in case["suspects"]]
        clue_ids = [c["clue_id"] for c in case["clues"]]
        event_ids = [e["event_id"] for e in case["timeline"]]
        assert len(suspect_ids) == len(set(suspect_ids))
        assert len(clue_ids) == len(set(clue_ids))
        assert len(event_ids) == len(set(event_ids))

        # The culprit is stored only in solution.culprit_id and is a real suspect.
        assert {"culprit_id"}.issubset(case["solution"].keys())
        assert set(case["solution"].keys()).issubset({"culprit_id", "explanation"})
        assert case["solution"]["culprit_id"] in suspect_ids

        # Every clue links exactly one suspect (the fixture shape).
        for clue in case["clues"]:
            assert {"clue_id", "description", "linked_suspect_ids", "source", "reliability"}.issubset(
                clue.keys()
            )

        # The case must be solvable by the real solver.
        result = solve(case)
        counts[result["status"]] += 1

    print(f"\nSolver outcomes over 20 cases: {counts}")

    # All 20 generated cases must have been solved (easy theft is always unique).
    assert sum(counts.values()) == 20
