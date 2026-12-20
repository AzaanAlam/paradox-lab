"""Pytest tests for the backend schemas and FastAPI routes."""

import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Make `app` importable when running pytest from the backend/ directory.
BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.main import app  # noqa: E402
from app.models.schemas import Case, PublicCase, to_public_case  # noqa: E402

# The source-of-truth fixture we must match exactly.
FIXTURE_PATH = Path(__file__).resolve().parent.parent.parent / "shared" / "example_case.json"

client = TestClient(app)


def _load_fixture() -> dict:
    with FIXTURE_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def test_case_fields_match_fixture_exactly():
    """Case model field names must match shared/example_case.json exactly."""
    fixture = _load_fixture()
    assert set(Case.model_fields.keys()) == set(fixture.keys())


def test_nested_model_fields_match_fixture():
    """Nested models must match the nested JSON objects in the fixture."""
    fixture = _load_fixture()

    assert set(Case.model_fields["suspects"].annotation.__args__[0].model_fields.keys()) == set(
        fixture["suspects"][0].keys()
    )
    assert set(Case.model_fields["clues"].annotation.__args__[0].model_fields.keys()) == set(
        fixture["clues"][0].keys()
    )
    assert set(Case.model_fields["timeline"].annotation.__args__[0].model_fields.keys()) == set(
        fixture["timeline"][0].keys()
    )
    # `explanation` is an optional extension, so the fixture's solution keys are
    # a subset of the Solution model's fields.
    solution_fields = Case.model_fields["solution"].annotation.model_fields.keys()
    assert set(fixture["solution"].keys()).issubset(solution_fields)


def test_fixture_parses_into_case():
    """The fixture should load cleanly into the Case model."""
    case = Case(**_load_fixture())
    assert case.case_id == "case_001"
    assert case.solution.culprit_id == "s2"
    assert len(case.suspects) == 3


def test_public_case_has_no_solution_field():
    """PublicCase must not expose the solution."""
    case = Case(**_load_fixture())
    public = to_public_case(case)

    assert isinstance(public, PublicCase)
    assert "solution" not in PublicCase.model_fields
    assert not hasattr(public, "solution")

    # Serialized output must also contain no solution data.
    data = public.model_dump()
    assert "solution" not in data


def test_public_case_keeps_everything_else():
    """PublicCase must retain all non-solution fields from the Case."""
    case = Case(**_load_fixture())
    public = to_public_case(case)

    assert public.case_id == case.case_id
    assert public.title == case.title
    assert public.suspects == case.suspects
    assert public.clues == case.clues
    assert public.timeline == case.timeline


def test_health_route():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_case_returns_public_case_without_solution():
    response = client.get("/cases/case_001")
    assert response.status_code == 200

    data = response.json()
    assert data["case_id"] == "case_001"
    assert "solution" not in data


def test_get_case_unknown_id_returns_404():
    response = client.get("/cases/nope")
    assert response.status_code == 404


def test_accuse_correct_suspect():
    response = client.post("/cases/case_001/accuse", json={"suspect_id": "s2"})
    assert response.status_code == 200

    data = response.json()
    assert data["correct"] is True
    assert data["culprit_id"] == "s2"
    assert data["culprit_name"] == "Bob"
    assert data["accused_id"] == "s2"
    assert data["solver_status"] == "unique"
    assert len(data["key_clues"]) > 0


def test_accuse_wrong_suspect():
    response = client.post("/cases/case_001/accuse", json={"suspect_id": "s1"})
    assert response.status_code == 200

    data = response.json()
    assert data["correct"] is False
    assert data["culprit_id"] == "s2"
    assert data["accused_id"] == "s1"


def test_accuse_unknown_case_returns_404():
    response = client.post("/cases/nope/accuse", json={"suspect_id": "s2"})
    assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__])
