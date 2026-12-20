"""Pytest tests for the case validator."""

import sys
from pathlib import Path

# Make `app` (backend) and `solver` (repo root) importable.
BACKEND_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_ROOT.parent
for p in (str(BACKEND_ROOT), str(REPO_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.services.generator import generate_case  # noqa: E402
from app.services.validator import generate_valid_case, validate_case  # noqa: E402


def _base_case():
    """A known-good generated case to hand-edit in each test."""
    return generate_case(template="theft", difficulty="easy", seed=0)


def test_valid_case_is_unique_without_errors():
    case = _base_case()
    result = validate_case(case)
    assert result["label"] == "unique"
    assert result["errors"] == []


def test_ambiguous_case_is_rejected():
    # Remove a non-culprit's clue so two suspects survive -> ambiguous.
    case = _base_case()
    culprit = case["solution"]["culprit_id"]
    innocent = next(s["suspect_id"] for s in case["suspects"] if s["suspect_id"] != culprit)
    case["clues"] = [c for c in case["clues"] if innocent not in c["linked_suspect_ids"]]

    result = validate_case(case)
    assert result["label"] == "ambiguous"


def test_unsolvable_case_is_rejected():
    # Add an alibi clue that rules the culprit out too -> unsolvable.
    case = _base_case()
    culprit = case["solution"]["culprit_id"]
    culprit_name = next(s["name"] for s in case["suspects"] if s["suspect_id"] == culprit)
    scene = case["timeline"][0]["location"]
    # "cafe" is never a scene, so this contradicts the culprit being at the scene.
    case["clues"].append(
        {
            "clue_id": "cX",
            "description": f"{culprit_name} was at the cafe at 9pm",
            "linked_suspect_ids": [culprit],
        }
    )
    # Keep the timeline scene in mind: the cafe clue is at a different place.
    assert "cafe" != scene

    result = validate_case(case)
    assert result["label"] == "unsolvable"


def test_missing_reference_reports_error():
    case = _base_case()
    case["clues"][0]["linked_suspect_ids"] = ["s999"]

    result = validate_case(case)
    assert result["errors"], "expected a reference error"
    assert any("s999" in err for err in result["errors"])


def test_generate_valid_case_returns_unique_case():
    case, tries = generate_valid_case(template="theft", difficulty="easy", seed=7, max_tries=50)

    assert tries >= 1
    result = validate_case(case)
    assert result["label"] == "unique"
    assert result["errors"] == []
