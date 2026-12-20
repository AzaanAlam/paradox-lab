"""Batch generation + privacy tests for the Paradox Lab backend.

1. Generate 100 cases per template/difficulty (seeds 0-99) with generate_case,
   tally the solver outcome, and assert unique cases point at the real culprit.
2. Verify no public endpoint leaks the solution.
3. Write the summary table to docs/test-results.md.
"""

import sys
from pathlib import Path

from fastapi.testclient import TestClient

# Make `app` (backend) and `solver` (repo root) importable.
BACKEND_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_ROOT.parent
for p in (str(BACKEND_ROOT), str(REPO_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.main import app  # noqa: E402
from app.services.generator import generate_case  # noqa: E402
from solver.solver import solve  # noqa: E402

client = TestClient(app)

TEMPLATES = ["theft"]
DIFFICULTIES = ["easy", "medium", "hard"]
SEEDS = range(100)

RESULTS_DOC = REPO_ROOT / "docs" / "test-results.md"


# ---------------------------------------------------------------------------
# Privacy helpers
# ---------------------------------------------------------------------------
def _find_leak(data):
    """Recursively look for answer-revealing fields.

    Returns True if the data contains a "solution" or "culprit_id" key, or a
    non-null "candidate_solutions" value. The culprit's plain suspect_id is
    public (it appears in the suspects list) and is not considered a leak.
    """
    if isinstance(data, dict):
        if "solution" in data or "culprit_id" in data:
            return True
        if data.get("candidate_solutions") is not None and "candidate_solutions" in data:
            return True
        return any(_find_leak(v) for v in data.values())
    if isinstance(data, list):
        return any(_find_leak(item) for item in data)
    return False


def _assert_no_leak(response):
    assert not _find_leak(response.json()), f"leak detected in {response.url}: {response.json()}"


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------
def test_batch_generation_and_summary_table():
    rows = []

    for template in TEMPLATES:
        for difficulty in DIFFICULTIES:
            counts = {"unique": 0, "ambiguous": 0, "unsolvable": 0}

            for seed in SEEDS:
                case = generate_case(template=template, difficulty=difficulty, seed=seed)
                result = solve(case)
                counts[result["status"]] += 1

                # A unique case must point at the declared culprit.
                if result["status"] == "unique":
                    assert result["candidate_solutions"][0] == case["solution"]["culprit_id"]

            assert sum(counts.values()) == len(SEEDS)
            rows.append((template, difficulty, counts))

    # Build and write the Markdown summary table.
    lines = [
        "# Paradox Lab: Batch Generation Results",
        "",
        f"Generated {len(SEEDS)} cases per template/difficulty using `generate_case`.",
        "",
        "| Template | Difficulty | Unique | Ambiguous | Unsolvable | Total |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for template, difficulty, counts in rows:
        lines.append(
            f"| {template} | {difficulty} | {counts['unique']} | {counts['ambiguous']} "
            f"| {counts['unsolvable']} | {len(SEEDS)} |"
        )

    RESULTS_DOC.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert RESULTS_DOC.exists()


def test_public_endpoints_do_not_leak_solution():
    created = client.post("/cases", json={"template": "theft", "difficulty": "easy"})
    assert created.status_code == 201
    public = created.json()
    case_id = public["case_id"]

    # The POST response itself must not leak.
    assert not _find_leak(public)

    # Recover the culprit by solving the public case (never from a response).
    culprit = solve(public)["candidate_solutions"][0]

    # Every public (non-accusing) endpoint must not reveal the answer.
    _assert_no_leak(client.get("/health"))
    _assert_no_leak(client.get("/cases"))
    _assert_no_leak(client.get(f"/cases/{case_id}"))
    _assert_no_leak(client.post(f"/cases/{case_id}/test-theory", json={"suspect_id": culprit}))

    # solver-trace before accusation is gated: hidden and no candidate_solutions.
    trace = client.get(f"/cases/{case_id}/solver-trace").json()
    assert trace["revealed"] is False
    assert trace["candidate_solutions"] is None
    assert not _find_leak(trace)
