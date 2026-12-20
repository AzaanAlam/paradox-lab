"""Pytest tests for the Paradox Lab API endpoints."""

import sys
from pathlib import Path

from fastapi.testclient import TestClient

# Make `app` importable when running pytest from the backend/ directory.
BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.main import app  # noqa: E402

client = TestClient(app)


def _contains_key(data, key):
    """Recursively check whether `key` appears anywhere in nested dicts/lists."""
    if isinstance(data, dict):
        return key in data or any(_contains_key(v, key) for v in data.values())
    if isinstance(data, list):
        return any(_contains_key(item, key) for item in data)
    return False


def test_get_case_returns_200():
    response = client.get("/cases/case_001")
    assert response.status_code == 200


def test_get_case_has_no_solution_or_culprit_anywhere():
    response = client.get("/cases/case_001")
    body = response.json()

    # The public case must never expose the answer, even nested deeply.
    assert not _contains_key(body, "solution")
    assert not _contains_key(body, "culprit_id")


def test_accuse_returns_correct_flag():
    correct = client.post("/cases/case_001/accuse", json={"suspect_id": "s2"})
    wrong = client.post("/cases/case_001/accuse", json={"suspect_id": "s1"})

    assert correct.status_code == 200
    assert correct.json()["correct"] is True

    assert wrong.status_code == 200
    assert wrong.json()["correct"] is False


def test_unknown_case_returns_404():
    get_response = client.get("/cases/nope")
    accuse_response = client.post("/cases/nope/accuse", json={"suspect_id": "s2"})

    assert get_response.status_code == 404
    assert accuse_response.status_code == 404


def test_solver_trace_returns_200_with_status_and_trace():
    response = client.get("/cases/case_001/solver-trace")
    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "unique"
    assert isinstance(body["trace"], list)
    assert len(body["trace"]) > 0


def test_test_theory_returns_200():
    response = client.post("/cases/case_001/test-theory", json={"suspect_id": "s2"})
    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "unique"
    assert isinstance(body["trace"], list)


def test_test_theory_unknown_suspect_returns_404():
    response = client.post("/cases/case_001/test-theory", json={"suspect_id": "s99"})
    assert response.status_code == 404


def test_solver_endpoints_do_not_leak_solution():
    # Both solver endpoints must never expose the culprit ID or the answer.
    for response in [
        client.get("/cases/case_001/solver-trace"),
        client.post("/cases/case_001/test-theory", json={"suspect_id": "s2"}),
    ]:
        body = response.json()

        # The answer is never included as a field.
        assert "solution" not in body
        assert "culprit_id" not in body
        assert "candidate_solutions" not in body

        # The trace never reveals the culprit via an "accept" step.
        for step in body["trace"]:
            assert step.get("action") != "accept"


def test_solver_trace_full_returns_answer_and_full_trace():
    response = client.get("/cases/case_001/solver-trace-full")
    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "unique"
    assert body["candidate_solutions"] == ["s2"]
    assert isinstance(body["states_explored"], int)

    actions = [step["action"] for step in body["trace"]]
    assert "accept" in actions
    assert "reject" in actions
    assert "backtrack" in actions


def test_solver_trace_full_unknown_case_returns_404():
    response = client.get("/cases/nope/solver-trace-full")
    assert response.status_code == 404


def test_cors_allows_vite_dev_server_origins():
    # The Vite dev server (localhost:5173 / 127.0.0.1:5173) must be allowed.
    for origin in ["http://localhost:5173", "http://127.0.0.1:5173"]:
        response = client.get("/health", headers={"Origin": origin})
        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == origin
