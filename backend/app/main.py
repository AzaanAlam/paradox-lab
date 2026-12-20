"""FastAPI app for Paradox Lab.

Routes:
- GET /health                       -> simple liveness check
- POST /cases                       -> create a generated case
- GET /cases                        -> archive list (id, title, template, difficulty)
- GET /cases/{case_id}              -> the public case (no solution data)
- POST /cases/{case_id}/accuse      -> reveal whether an accusation is correct
- POST /cases/{case_id}/test-theory -> solver trace for a theory (no leak)
- GET /cases/{case_id}/solver-trace -> solver trace (no leak)
- GET /cases/{case_id}/solver-trace-full -> full solver result (AI Lab, reveals answer)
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
    CaseSummary,
    CreateCaseRequest,
    FullSolverResult,
    PublicCase,
    SolverTraceResult,
    TheoryRequest,
    to_public_case,
)
from app.services.generator import DIFFICULTY_SETTINGS
from app.services.validator import generate_valid_case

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


# ---------------------------------------------------------------------------
# In-memory case store: case_id -> {"case": Case, "template": str,
# "difficulty": str}. The full case (with solution) lives here; public routes
# strip the solution before responding.
# ---------------------------------------------------------------------------
CASES: dict[str, dict] = {}


def _load_fixture_case() -> None:
    """Seed the store with case_001 from shared/example_case.json."""
    case_path = SHARED_DIR / "example_case.json"
    if not case_path.exists():
        return

    with case_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    CASES[data["case_id"]] = {
        "case": Case(**data),
        "template": "theft",
        "difficulty": "easy",
    }


# Seed the store once, at import time, so case_001 is always available.
_load_fixture_case()

# Monotonically increasing seed so generated cases get unique case_ids.
_seed_counter = 0


def _next_seed() -> int:
    global _seed_counter
    _seed_counter += 1
    return _seed_counter


def _get_case(case_id: str) -> Case:
    """Return the full (solution-bearing) case for case_id, or 404."""
    entry = CASES.get(case_id)
    if entry is None:
        raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found")
    return entry["case"]


@app.get("/health")
def health() -> dict:
    """Liveness check."""
    return {"status": "ok"}


@app.post("/cases", response_model=PublicCase, status_code=201)
def create_case(body: CreateCaseRequest) -> PublicCase:
    """Generate and store a new case, returning it with the solution stripped out."""
    if body.template != "theft":
        raise HTTPException(status_code=400, detail=f"Unknown template: {body.template!r}")
    if body.difficulty not in DIFFICULTY_SETTINGS:
        raise HTTPException(status_code=400, detail=f"Unknown difficulty: {body.difficulty!r}")

    case_dict, _ = generate_valid_case(
        template=body.template, difficulty=body.difficulty, seed=_next_seed()
    )

    case = Case(**case_dict)
    CASES[case.case_id] = {
        "case": case,
        "template": body.template,
        "difficulty": body.difficulty,
    }
    return to_public_case(case)


@app.get("/cases", response_model=list[CaseSummary])
def list_cases() -> list[CaseSummary]:
    """Return the archive list: id, title, template, and difficulty (no solution)."""
    return [
        CaseSummary(
            case_id=entry["case"].case_id,
            title=entry["case"].title,
            template=entry["template"],
            difficulty=entry["difficulty"],
        )
        for entry in CASES.values()
    ]


@app.get("/cases/{case_id}", response_model=PublicCase)
def get_case(case_id: str) -> PublicCase:
    """Return a case with the solution stripped out."""
    return to_public_case(_get_case(case_id))


@app.post("/cases/{case_id}/accuse", response_model=AccusationResult)
def accuse(case_id: str, body: AccusationRequest) -> AccusationResult:
    """Accept an accusation and reveal whether it matches the hidden culprit.

    The culprit is only exposed in this response, after an accusation is made.
    """
    case = _get_case(case_id)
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
    case = _get_case(case_id)

    valid_ids = {s.suspect_id for s in case.suspects}
    if body.suspect_id not in valid_ids:
        raise HTTPException(status_code=404, detail=f"Suspect '{body.suspect_id}' not found")

    result = solve(case.model_dump())
    return SolverTraceResult(**_sanitize_trace(result))


@app.get("/cases/{case_id}/solver-trace", response_model=SolverTraceResult)
def solver_trace(case_id: str) -> SolverTraceResult:
    """Return the sanitized solver trace for a case (no answer leak)."""
    case = _get_case(case_id)
    result = solve(case.model_dump())
    return SolverTraceResult(**_sanitize_trace(result))


@app.get("/cases/{case_id}/solver-trace-full", response_model=FullSolverResult)
def solver_trace_full(case_id: str) -> FullSolverResult:
    """Return the full solver result, including candidate_solutions and accept steps.

    This reveals the answer, so the frontend only calls it after the player
    explicitly runs the AI Lab solver (which warns that the answer is revealed).
    """
    case = _get_case(case_id)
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
