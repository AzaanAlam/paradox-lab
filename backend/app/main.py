"""FastAPI app for Paradox Lab.

Routes:
- GET /health                       -> simple liveness check
- GET /cases/{case_id}              -> the public case (no solution data)
- POST /cases/{case_id}/accuse      -> reveal whether an accusation is correct
- POST /cases/{case_id}/test-theory -> solver trace for a theory (no leak)
- GET /cases/{case_id}/solver-trace -> solver trace (no leak)
"""

import json
import sys
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models.schemas import (
    AccusationRequest,
    AccusationResult,
    Case,
    FullSolverResult,
    PublicCase,
    SolverTraceResult,
    TheoryRequest,
    to_public_case,
)

# The case fixtures live outside backend/, in the repo's shared/ folder.
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SHARED_DIR = REPO_ROOT / "shared"

# The solver lives in the sibling `solver/` package, so it is only importable
# when the repo root is on sys.path. Insert it here (matching solver/*.py) so
# this works no matter which directory uvicorn is launched from.
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from solver.solver import solve  # noqa: E402

app = FastAPI(title="Paradox Lab API")

# The Vite dev server runs on :5173, a different origin from this API. Browsers
# block cross-origin responses unless the server echoes these CORS headers, so
# we allow the two localhost spellings the dev server can be reached on.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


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


def _sanitize_trace(result: dict) -> dict:
    """Strip anything that reveals the answer from a solve() result.

    `candidate_solutions` is dropped entirely, and `accept` steps (which name
    the surviving culprit) are removed from the trace. What remains is the
    status plus the consider/reject/backtrack reasoning.
    """
    safe_trace = [step for step in result["trace"] if step.get("action") != "accept"]
    return {"status": result["status"], "trace": safe_trace}


@app.post("/cases/{case_id}/test-theory", response_model=SolverTraceResult)
def test_theory(case_id: str, body: TheoryRequest) -> SolverTraceResult:
    """Run the solver on a theory and return the sanitized trace.

    The theory's suspect_id is validated to exist, but the answer itself is
    never revealed: only status and a sanitized trace are returned.
    """
    case = _load_case(case_id)

    valid_ids = {s.suspect_id for s in case.suspects}
    if body.suspect_id not in valid_ids:
        raise HTTPException(status_code=404, detail=f"Suspect '{body.suspect_id}' not found")

    result = solve(case.model_dump())
    return SolverTraceResult(**_sanitize_trace(result))


@app.get("/cases/{case_id}/solver-trace", response_model=SolverTraceResult)
def solver_trace(case_id: str) -> SolverTraceResult:
    """Return the sanitized solver trace for a case (no answer leak)."""
    case = _load_case(case_id)
    result = solve(case.model_dump())
    return SolverTraceResult(**_sanitize_trace(result))


@app.get("/cases/{case_id}/solver-trace-full", response_model=FullSolverResult)
def solver_trace_full(case_id: str) -> FullSolverResult:
    """Return the full solver result, including candidate_solutions and accept steps.

    This reveals the answer, so the frontend only calls it after the player
    explicitly runs the AI Lab solver (which warns that the answer is revealed).
    """
    case = _load_case(case_id)
    start = time.perf_counter()
    result = solve(case.model_dump())
    runtime_ms = round((time.perf_counter() - start) * 1000, 4)
    return FullSolverResult(
        status=result["status"],
        candidate_solutions=result["candidate_solutions"],
        states_explored=result["states_explored"],
        trace=result["trace"],
        runtime_ms=runtime_ms,
    )
