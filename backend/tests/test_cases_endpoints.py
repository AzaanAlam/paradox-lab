"""Pytest tests for the case store endpoints (POST /cases, GET /cases)."""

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
from solver.solver import solve  # noqa: E402

client = TestClient(app)


def _create_case():
    """Create a case via the API and return its public body."""
    response = client.post("/cases", json={"template": "theft", "difficulty": "easy"})
    assert response.status_code == 201
    return response.json()


def _find_culprit(public_case):
    """Solve the public case to recover the (hidden) culprit id."""
    result = solve(public_case)
    assert result["status"] == "unique"
    return result["candidate_solutions"][0]


def _assert_no_solution(data):
    """Assert the culprit/solution is absent everywhere in a response."""
    assert not _contains_key(data, "solution")
    assert not _contains_key(data, "culprit_id")


def _contains_key(data, key):
    if isinstance(data, dict):
        return key in data or any(_contains_key(v, key) for v in data.values())
    if isinstance(data, list):
        return any(_contains_key(item, key) for item in data)
    return False


def test_create_and_fetch_case_without_leak():
    public = _create_case()
    case_id = public["case_id"]

    # POST response leaks nothing.
    _assert_no_solution(public)

    # GET the case leaks nothing.
    fetched = client.get(f"/cases/{case_id}").json()
    _assert_no_solution(fetched)
    assert fetched["case_id"] == case_id

    # The archive list leaks nothing.
    archive = client.get("/cases").json()
    assert isinstance(archive, list)
    _assert_no_solution(archive)
    entry = next(c for c in archive if c["case_id"] == case_id)
    assert entry["template"] == "theft"
    assert entry["difficulty"] == "easy"


def test_accuse_right_and_wrong_suspect():
    public = _create_case()
    case_id = public["case_id"]

    culprit = _find_culprit(public)
    suspects = [s["suspect_id"] for s in public["suspects"]]
    wrong = next(s for s in suspects if s != culprit)

    right = client.post(f"/cases/{case_id}/accuse", json={"suspect_id": culprit})
    assert right.status_code == 200
    assert right.json()["correct"] is True
    assert right.json()["culprit_id"] == culprit

    wrong_resp = client.post(f"/cases/{case_id}/accuse", json={"suspect_id": wrong})
    assert wrong_resp.status_code == 200
    assert wrong_resp.json()["correct"] is False
    assert wrong_resp.json()["culprit_id"] == culprit


def test_unknown_template_and_difficulty_return_400():
    assert client.post("/cases", json={"template": "sabotage", "difficulty": "easy"}).status_code == 400
    assert client.post("/cases", json={"template": "theft", "difficulty": "insane"}).status_code == 400


def test_fixture_case_001_is_in_archive():
    archive = client.get("/cases").json()
    ids = [c["case_id"] for c in archive]
    assert "case_001" in ids
