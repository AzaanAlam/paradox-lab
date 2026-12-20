"""Pytest tests for the accusation report and gated solver-trace."""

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
    response = client.post("/cases", json={"template": "theft", "difficulty": "easy"})
    assert response.status_code == 201
    return response.json()


def _find_culprit(public_case):
    result = solve(public_case)
    assert result["status"] == "unique"
    return result["candidate_solutions"][0]


def test_solver_trace_before_accusation_does_not_reveal_culprit():
    public = _create_case()
    case_id = public["case_id"]
    culprit = _find_culprit(public)

    body = client.get(f"/cases/{case_id}/solver-trace").json()

    assert body["revealed"] is False
    assert body["status"] == "unique"
    assert isinstance(body["states_explored"], int)
    assert body["candidate_solutions"] is None

    # No accept step may name the culprit (or anyone), so the answer is hidden.
    for step in body["trace"]:
        if step.get("action") == "accept":
            assert "candidate" not in step


def test_accuse_returns_full_report():
    public = _create_case()
    case_id = public["case_id"]
    culprit = _find_culprit(public)
    culprit_name = next(s["name"] for s in public["suspects"] if s["suspect_id"] == culprit)

    report = client.post(f"/cases/{case_id}/accuse", json={"suspect_id": culprit}).json()

    # All listed fields are present.
    assert set(report.keys()) == {
        "correct",
        "culprit_id",
        "culprit_name",
        "accused_id",
        "key_clues",
        "explanation",
        "solver_status",
    }
    assert report["correct"] is True
    assert report["culprit_id"] == culprit
    assert report["culprit_name"] == culprit_name
    assert report["accused_id"] == culprit
    assert isinstance(report["key_clues"], list) and len(report["key_clues"]) > 0
    assert isinstance(report["explanation"], str) and len(report["explanation"]) > 0
    assert report["solver_status"] == "unique"


def test_accuse_wrong_suspect_still_reports_real_culprit():
    public = _create_case()
    case_id = public["case_id"]
    culprit = _find_culprit(public)
    wrong = next(s["suspect_id"] for s in public["suspects"] if s["suspect_id"] != culprit)

    report = client.post(f"/cases/{case_id}/accuse", json={"suspect_id": wrong}).json()

    assert report["correct"] is False
    assert report["accused_id"] == wrong
    assert report["culprit_id"] == culprit


def test_solver_trace_after_accusation_is_full():
    public = _create_case()
    case_id = public["case_id"]
    culprit = _find_culprit(public)

    client.post(f"/cases/{case_id}/accuse", json={"suspect_id": culprit})

    body = client.get(f"/cases/{case_id}/solver-trace").json()

    assert body["revealed"] is True
    assert body["candidate_solutions"] == [culprit]

    # The full trace contains an accept step naming the culprit.
    accept_steps = [s for s in body["trace"] if s.get("action") == "accept"]
    assert accept_steps, "expected an accept step after accusation"
    assert accept_steps[0]["candidate"] == culprit
