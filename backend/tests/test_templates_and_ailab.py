"""Tests for Missing Person & Murder templates, BFS/compare, and ML ranking endpoints."""

import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402
from app.services.generator import generate_case  # noqa: E402
from app.services.validator import validate_case  # noqa: E402

client = TestClient(app)


def test_missing_person_and_murder_generate_unique_cases():
    for template in ("missing_person", "murder"):
        for difficulty in ("easy", "medium", "hard"):
            case = generate_case(template=template, difficulty=difficulty, seed=42)
            report = validate_case(case)
            assert report["label"] == "unique", f"{template}/{difficulty}: {report}"
            assert report["errors"] == []


def test_create_case_supports_theft_missing_person_and_murder():
    for template in ("theft", "missing_person", "murder"):
        response = client.post("/cases", json={"template": template, "difficulty": "easy"})
        assert response.status_code == 201
        data = response.json()
        assert "solution" not in data
        assert data["case_id"].startswith(f"case_{template}_")


def test_create_case_rejects_removed_templates():
    for bad in ("sabotage", "cybercrime"):
        response = client.post("/cases", json={"template": bad, "difficulty": "easy"})
        assert response.status_code == 400


def test_solver_trace_full_supports_dfs_and_bfs():
    dfs = client.get("/cases/case_001/solver-trace-full?algorithm=dfs")
    bfs = client.get("/cases/case_001/solver-trace-full?algorithm=bfs")
    bad = client.get("/cases/case_001/solver-trace-full?algorithm=astar")

    assert dfs.status_code == 200
    assert bfs.status_code == 200
    assert bad.status_code == 400
    assert dfs.json()["algorithm"] == "dfs"
    assert bfs.json()["algorithm"] == "bfs"
    assert dfs.json()["candidate_solutions"] == bfs.json()["candidate_solutions"] == ["s2"]


def test_compare_endpoint_returns_both_algorithms():
    response = client.get("/cases/case_001/compare")
    assert response.status_code == 200
    body = response.json()
    assert len(body["rows"]) == 2
    algorithms = {row["algorithm"] for row in body["rows"]}
    assert algorithms == {"DFS (Stack)", "BFS (Queue)"}
    assert "DFS (Stack)" in body["table"]
    assert "BFS (Queue)" in body["table"]


def test_ranking_endpoint_returns_sorted_scores_or_untrained():
    response = client.get("/cases/case_001/ranking")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] in ("ok", "model not trained")
    assert "solution" not in body
    assert "culprit_id" not in body

    if body["status"] == "ok":
        scores = [item["score"] for item in body["rankings"]]
        assert scores == sorted(scores, reverse=True)
        assert body["rankings"][0]["suspect_id"] == "s2"

    with patch("app.main.rank_suspects", return_value={"status": "model not trained", "rankings": []}):
        untrained = client.get("/cases/case_001/ranking")
        assert untrained.status_code == 200
        assert untrained.json() == {"status": "model not trained", "rankings": []}
