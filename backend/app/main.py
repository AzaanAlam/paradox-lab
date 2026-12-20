"""FastAPI app for Paradox Lab.

Routes:
- GET /health                       -> simple liveness check
- POST /cases                       -> create a generated case
- GET /cases                        -> archive list (id, title, template, difficulty)
- GET /cases/{case_id}              -> the public case (no solution data)
- POST /cases/{case_id}/accuse      -> full report, reveals the culprit
- POST /cases/{case_id}/test-theory -> solver trace for a theory (no leak)
- GET /cases/{case_id}/solver-trace -> solver trace, gated on accusation
- GET /cases/{case_id}/solver-trace-full -> full solver result (AI Lab, reveals answer)
"""

import json
import sys
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models.schemas import (
    AccusationReport,
    AccusationRequest,
    Case,
    CaseSummary,
    CreateCaseRequest,
    FullSolverResult,
    GatedSolverTrace,
    MlRankingResult,
    PublicCase,
    SolverCompareResult,
    SolverTraceResult,
    TheoryRequest,
    to_public_case,
)
from app.services.generator import DIFFICULTY_SETTINGS, SUPPORTED_TEMPLATES
from app.services.validator import generate_valid_case

# The case fixtures live outside backend/, in the repo's shared/ folder.
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SHARED_DIR = REPO_ROOT / "shared"

# The solver and ML packages live at the repo root, so ensure it is on sys.path.
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ml.rank import rank as rank_suspects  # noqa: E402
from solver.solver import compare_dfs_bfs, solve, solve_bfs  # noqa: E402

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
# "difficulty": str, "accused": bool}. The full case (with solution) lives
# here; public routes strip the solution before responding. The "accused" flag
# gates whether the solver trace may reveal the answer.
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
        "accused": False,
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


def _get_entry(case_id: str) -> dict:
    """Return the full store entry (case + metadata + accused flag), or 404."""
    entry = CASES.get(case_id)
    if entry is None:
        raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found")
    return entry


@app.get("/health")
def health() -> dict:
    """Liveness check."""
    return {"status": "ok"}


@app.post("/cases", response_model=PublicCase, status_code=201)
def create_case(body: CreateCaseRequest) -> PublicCase:
    """Generate and store a new case, returning it with the solution stripped out."""
    if body.template not in SUPPORTED_TEMPLATES:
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
        "accused": False,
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


@app.post("/cases/{case_id}/accuse", response_model=AccusationReport)
def accuse(case_id: str, body: AccusationRequest) -> AccusationReport:
    """Accept an accusation and return a full report.

    This is the point at which the culprit is revealed: the response includes
    the culprit, the key clues against them, and the solver's status. The
    case's "accused" flag is set so the solver trace can also be revealed.
    """
    entry = _get_entry(case_id)
    case = entry["case"]

    culprit_id = case.solution.culprit_id
    culprit = next(s for s in case.suspects if s.suspect_id == culprit_id)

    # Key clues are the ones that directly point at the culprit.
    key_clues = [c for c in case.clues if culprit_id in c.linked_suspect_ids]

    correct = body.suspect_id == culprit_id
    entry["accused"] = True

    return AccusationReport(
        correct=correct,
        culprit_id=culprit_id,
        culprit_name=culprit.name,
        accused_id=body.suspect_id,
        key_clues=key_clues,
        explanation=case.solution.explanation,
        solver_status=solve(case.model_dump())["status"],
    )


def _sanitize_trace(result: dict) -> dict:
    """Strip anything that reveals the answer from a solve() result.

    `candidate_solutions` is dropped entirely, and `accept` steps (which name
    the surviving culprit) are removed from the trace. What remains is the
    status plus the consider/reject/backtrack reasoning.
    """
    safe_trace = [step for step in result["trace"] if step.get("action") != "accept"]
    return {"status": result["status"], "trace": safe_trace}


def _sanitize_trace_gated(result: dict) -> list[dict]:
    """Remove the accept step's candidate (so the culprit is never named).

    Every other step (consider/reject/backtrack) is kept intact. The
    candidate_solutions list is handled separately by the caller (omitted
    before an accusation).
    """
    safe_trace = []
    for step in result["trace"]:
        if step.get("action") == "accept":
            step = {key: value for key, value in step.items() if key != "candidate"}
        safe_trace.append(step)
    return safe_trace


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


@app.get("/cases/{case_id}/solver-trace", response_model=GatedSolverTrace)
def solver_trace(case_id: str) -> GatedSolverTrace:
    """Return the solver trace, gated on whether the case has been accused.

    Before an accusation the culprit is never revealed: the accept step's
    candidate and candidate_solutions are removed. After an accusation the full
    trace (and candidate_solutions) is returned.
    """
    entry = _get_entry(case_id)
    case = entry["case"]
    result = solve(case.model_dump())

    if entry["accused"]:
        return GatedSolverTrace(
            status=result["status"],
            states_explored=result["states_explored"],
            trace=result["trace"],
            revealed=True,
            candidate_solutions=result["candidate_solutions"],
        )

    return GatedSolverTrace(
        status=result["status"],
        states_explored=result["states_explored"],
        trace=_sanitize_trace_gated(result),
        revealed=False,
        candidate_solutions=None,
    )


@app.get("/cases/{case_id}/solver-trace-full", response_model=FullSolverResult)
def solver_trace_full(case_id: str, algorithm: str = "dfs") -> FullSolverResult:
    """Return the full solver result for DFS or BFS (`?algorithm=dfs|bfs`).

    This reveals the answer, so the frontend only calls it after the player
    explicitly runs the AI Lab solver (which warns that the answer is revealed).
    """
    algo = algorithm.strip().lower()
    if algo not in ("dfs", "bfs"):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported algorithm: {algorithm!r} (expected 'dfs' or 'bfs')",
        )

    case = _get_case(case_id)
    solver_fn = solve if algo == "dfs" else solve_bfs
    start = time.perf_counter()
    result = solver_fn(case.model_dump())
    runtime_ms = round((time.perf_counter() - start) * 1000, 4)
    return FullSolverResult(
        status=result["status"],
        candidate_solutions=result["candidate_solutions"],
        states_explored=result["states_explored"],
        trace=result["trace"],
        runtime_ms=runtime_ms,
        algorithm=algo,
    )


@app.get("/cases/{case_id}/compare", response_model=SolverCompareResult)
def compare_algorithms(case_id: str) -> SolverCompareResult:
    """Run both DFS (Stack) and BFS (Queue) and return the comparison report."""
    case = _get_case(case_id)
    comparison = compare_dfs_bfs(case.model_dump())
    return SolverCompareResult(**comparison)


@app.get("/cases/{case_id}/ranking", response_model=MlRankingResult)
def get_case_ranking(case_id: str) -> MlRankingResult:
    """Return ML suspect ranking computed strictly from public case fields.

    If the Joblib model file has not been trained yet, returns status
    `"model not trained"` with an empty rankings list.
    """
    public_case = to_public_case(_get_case(case_id))
    return MlRankingResult(**rank_suspects(public_case.model_dump()))
