"""FastAPI app for Paradox Lab.

Routes:
- GET /health          -> simple liveness check
- GET /cases/{case_id} -> the public case (no solution data)
"""

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException

from app.models.schemas import (
    AccusationRequest,
    AccusationResult,
    Case,
    PublicCase,
    to_public_case,
)

# The case fixtures live outside backend/, in the repo's shared/ folder.
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SHARED_DIR = REPO_ROOT / "shared"

app = FastAPI(title="Paradox Lab API")


def _load_case(case_id: str) -> Case:
    """Load a full case fixture from shared/ by its case_id.

    Only case_001 exists right now; we return 404 for anything else.
    """
    case_path = SHARED_DIR / "example_case.json"
    if not case_path.exists():
        raise HTTPException(status_code=500, detail="Case fixture is missing")

    with case_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if data.get("case_id") != case_id:
        raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found")

    return Case(**data)


@app.get("/health")
def health() -> dict:
    """Liveness check."""
    return {"status": "ok"}


@app.get("/cases/{case_id}", response_model=PublicCase)
def get_case(case_id: str) -> PublicCase:
    """Return a case with the solution stripped out."""
    return to_public_case(_load_case(case_id))


@app.post("/cases/{case_id}/accuse", response_model=AccusationResult)
def accuse(case_id: str, body: AccusationRequest) -> AccusationResult:
    """Accept an accusation and reveal whether it matches the hidden culprit.

    The culprit is only exposed in this response, after an accusation is made.
    """
    case = _load_case(case_id)
    correct = body.suspect_id == case.solution.culprit_id
    return AccusationResult(correct=correct, culprit_id=case.solution.culprit_id)
