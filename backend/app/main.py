"""FastAPI app for Paradox Lab.

Routes:
- GET  /health                          -> liveness check
- POST /cases                           -> create a generated case
- GET  /cases                           -> archive list (no solution)
- GET  /cases/{case_id}                 -> public case (no solution data)
- POST /cases/{case_id}/accuse          -> full report, reveals culprit
- POST /cases/{case_id}/test-theory     -> evaluates player's proposed suspect (no leak)
- GET  /cases/{case_id}/solver-trace    -> solver trace gated on accusation
- GET  /cases/{case_id}/solver-trace-full?algorithm=dfs|bfs|best_first|astar&mode=exhaustive|first
- GET  /cases/{case_id}/compare?mode=exhaustive|first -> 4-algorithm comparison
- GET  /cases/{case_id}/graph           -> CaseGraph JSON (+ optional shortest path)
- POST /cases/{case_id}/what-if         -> disable clues & re-run (pushed to DoublyLinkedList)
- GET  /cases/{case_id}/history         -> Undo/Redo history list
- POST /cases/{case_id}/history/undo    -> undo last What-If change
- POST /cases/{case_id}/history/redo    -> redo last What-If change
- GET  /cases/{case_id}/ranking         -> ML suspect ranking (public features only)
- GET  /cases/{case_id}/ml-vs-logic     -> explicit ML vs Logic disagreement report
- GET  /ml/metrics                      -> real persisted ML evaluation metrics JSON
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
    MlVsLogicEntry,
    MlVsLogicResult,
    PublicCase,
    SolverCompareResult,
    TheoryRequest,
    TheoryResult,
    WhatIfRequest,
    to_public_case,
)
from app.services.generator import (
    DIFFICULTY_SETTINGS,
    SUPPORTED_TEMPLATES,
    build_showcase_ambiguous_case,
    build_showcase_disagree_case,
)
from app.services.validator import generate_valid_case

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SHARED_DIR = REPO_ROOT / "shared"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ml.rank import get_ml_metrics, rank as rank_suspects  # noqa: E402
from solver.graph import build_case_graph  # noqa: E402
from solver.solver import (  # noqa: E402
    compare_algorithms,
    evaluate_theory,
    get_solver_fn,
    solve,
    solve_astar,
    solve_best_first,
    what_if_disable_clues,
)
from solver.structures import DoublyLinkedList  # noqa: E402

app = FastAPI(title="Paradox Lab API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

CASES: dict[str, dict] = {}
HISTORIES: dict[str, DoublyLinkedList] = {}

SUPPORTED_ALGORITHMS = ("dfs", "bfs", "best_first", "astar")


def _init_history(case_id: str) -> DoublyLinkedList:
    if case_id not in HISTORIES:
        HISTORIES[case_id] = DoublyLinkedList(
            initial_state={"disabled_clue_ids": [], "label": "Original case"}
        )
    return HISTORIES[case_id]


def _seed_cases() -> None:
    """Seed the store with case_001 plus 2 curated showcase cases."""
    case_path = SHARED_DIR / "example_case.json"
    if case_path.exists():
        with case_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        CASES[data["case_id"]] = {
            "case": Case(**data),
            "template": "theft",
            "difficulty": "easy",
            "accused": False,
        }
        _init_history(data["case_id"])

    disagree = build_showcase_disagree_case()
    CASES[disagree["case_id"]] = {
        "case": Case(**disagree),
        "template": "murder",
        "difficulty": "hard",
        "accused": False,
    }
    _init_history(disagree["case_id"])

    ambiguous = build_showcase_ambiguous_case()
    CASES[ambiguous["case_id"]] = {
        "case": Case(**ambiguous),
        "template": "theft",
        "difficulty": "medium",
        "accused": False,
    }
    _init_history(ambiguous["case_id"])


_seed_cases()

_seed_counter = 0


def _next_seed() -> int:
    global _seed_counter
    _seed_counter += 1
    return _seed_counter


def _get_case(case_id: str) -> Case:
    entry = CASES.get(case_id)
    if entry is None:
        raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found")
    return entry["case"]


def _get_entry(case_id: str) -> dict:
    entry = CASES.get(case_id)
    if entry is None:
        raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found")
    return entry


def _ml_score_map(case: Case) -> dict[str, float]:
    public_dump = to_public_case(case).model_dump()
    ranking = rank_suspects(public_dump)
    if ranking.get("status") != "ok":
        return {}
    return {item["suspect_id"]: float(item["score"]) for item in ranking.get("rankings", [])}


def _history_payload(case_id: str) -> dict:
    history = _init_history(case_id)
    return {
        "case_id": case_id,
        "current": history.current(),
        "current_index": history.current_index(),
        "can_undo": history.can_undo(),
        "can_redo": history.can_redo(),
        "states": history.to_list(),
    }


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/ml/metrics")
def ml_metrics() -> dict:
    """Return real persisted ML evaluation metrics (never hardcoded)."""
    return get_ml_metrics()


@app.post("/cases", response_model=PublicCase, status_code=201)
def create_case(body: CreateCaseRequest) -> PublicCase:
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
    _init_history(case.case_id)
    return to_public_case(case)


@app.get("/cases", response_model=list[CaseSummary])
def list_cases() -> list[CaseSummary]:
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
    return to_public_case(_get_case(case_id))


@app.get("/cases/{case_id}/graph")
def get_case_graph(
    case_id: str,
    from_node: str | None = None,
    to_node: str | None = None,
) -> dict:
    """Return serialized CaseGraph with typed edges and optional BFS shortest path."""
    case = _get_case(case_id)
    graph = build_case_graph(to_public_case(case).model_dump())
    payload = graph.to_dict()
    if from_node and to_node:
        payload["shortest_path"] = graph.shortest_path(from_node, to_node)
    else:
        payload["shortest_path"] = []
    return payload


@app.post("/cases/{case_id}/accuse", response_model=AccusationReport)
def accuse(case_id: str, body: AccusationRequest) -> AccusationReport:
    entry = _get_entry(case_id)
    case = entry["case"]

    culprit_id = case.solution.culprit_id
    culprit = next(s for s in case.suspects if s.suspect_id == culprit_id)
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


def _sanitize_trace_gated(result: dict) -> list[dict]:
    safe_trace = []
    for step in result["trace"]:
        if step.get("action") == "accept":
            step = {key: value for key, value in step.items() if key != "candidate"}
        safe_trace.append(step)
    return safe_trace


@app.post("/cases/{case_id}/test-theory", response_model=TheoryResult)
def test_theory(case_id: str, body: TheoryRequest) -> TheoryResult:
    """Test a player's proposed suspect theory against case clues (no culprit leak)."""
    case = _get_case(case_id)
    result = evaluate_theory(
        to_public_case(case).model_dump(),
        suspect_id=body.suspect_id,
        linked_clue_ids=body.linked_clue_ids,
    )
    if result is None:
        raise HTTPException(status_code=404, detail=f"Suspect '{body.suspect_id}' not found")
    return TheoryResult(**result)


@app.post("/cases/{case_id}/what-if")
def what_if(case_id: str, body: WhatIfRequest) -> dict:
    """Disable one or more clues, re-run the solver, and log to DoublyLinkedList history."""
    case = _get_case(case_id)
    algo = body.algorithm.strip().lower()
    if algo not in SUPPORTED_ALGORITHMS:
        raise HTTPException(status_code=400, detail=f"Unsupported algorithm: {body.algorithm!r}")

    ml_scores = _ml_score_map(case) if algo in ("best_first", "astar") else None
    report = what_if_disable_clues(
        to_public_case(case).model_dump(),
        disabled_clue_ids=body.disabled_clue_ids,
        algorithm=algo,
        ml_scores=ml_scores,
        find_first=body.find_first,
    )

    history = _init_history(case_id)
    removed = report["disabled_clue_ids"]
    label = f"Disabled {', '.join(removed)}" if removed else "All clues active"
    history.push({"disabled_clue_ids": removed, "label": label})

    report["history"] = _history_payload(case_id)
    return report


@app.get("/cases/{case_id}/history")
def get_history(case_id: str) -> dict:
    _get_case(case_id)
    return _history_payload(case_id)


@app.post("/cases/{case_id}/history/undo")
def undo_history(case_id: str) -> dict:
    _get_case(case_id)
    history = _init_history(case_id)
    history.undo()
    return _history_payload(case_id)


@app.post("/cases/{case_id}/history/redo")
def redo_history(case_id: str) -> dict:
    _get_case(case_id)
    history = _init_history(case_id)
    history.redo()
    return _history_payload(case_id)


@app.get("/cases/{case_id}/solver-trace", response_model=GatedSolverTrace)
def solver_trace(case_id: str) -> GatedSolverTrace:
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
def solver_trace_full(
    case_id: str,
    algorithm: str = "dfs",
    mode: str = "exhaustive",
) -> FullSolverResult:
    """Return full solver result with SearchTree and frontier snapshots."""
    algo = algorithm.strip().lower()
    if algo not in SUPPORTED_ALGORITHMS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported algorithm: {algorithm!r} (expected one of {SUPPORTED_ALGORITHMS})",
        )

    find_first = mode.strip().lower() == "first"
    case = _get_case(case_id)
    case_dump = to_public_case(case).model_dump()

    start = time.perf_counter()
    if algo == "best_first":
        result = solve_best_first(case_dump, ml_scores=_ml_score_map(case), find_first=find_first)
    elif algo == "astar":
        result = solve_astar(case_dump, ml_scores=_ml_score_map(case), find_first=find_first)
    else:
        solver_fn = get_solver_fn(algo)
        result = solver_fn(case_dump, find_first=find_first)
    runtime_ms = round((time.perf_counter() - start) * 1000, 4)

    return FullSolverResult(
        status=result["status"],
        candidate_solutions=result["candidate_solutions"],
        states_explored=result["states_explored"],
        max_frontier=result.get("max_frontier"),
        trace=result["trace"],
        search_tree=result.get("search_tree"),
        runtime_ms=runtime_ms,
        algorithm=algo,
        find_first=find_first,
    )


@app.get("/cases/{case_id}/compare", response_model=SolverCompareResult)
def compare_case_algorithms(case_id: str, mode: str = "first") -> SolverCompareResult:
    """Compare DFS, BFS, Best-First (MinHeap), and A* (ML MinHeap)."""
    case = _get_case(case_id)
    find_first = mode.strip().lower() == "first"
    ml_scores = _ml_score_map(case)
    comparison = compare_algorithms(
        to_public_case(case).model_dump(),
        runs=40,
        ml_scores=ml_scores,
        find_first=find_first,
    )
    return SolverCompareResult(**comparison)


@app.get("/cases/{case_id}/ranking", response_model=MlRankingResult)
def get_case_ranking(case_id: str) -> MlRankingResult:
    public_case = to_public_case(_get_case(case_id))
    return MlRankingResult(**rank_suspects(public_case.model_dump()))


@app.get("/cases/{case_id}/ml-vs-logic", response_model=MlVsLogicResult)
def get_ml_vs_logic(case_id: str) -> MlVsLogicResult:
    """Compare ML ranking probabilities against hard deductive Logic Solver results."""
    case = _get_case(case_id)
    public_dump = to_public_case(case).model_dump()
    ranking = rank_suspects(public_dump)
    solver_res = solve(public_dump)

    name_by_id = {s.suspect_id: s.name for s in case.suspects}
    rejected_info: dict[str, dict] = {}
    for step in solver_res["trace"]:
        if step.get("action") == "reject":
            rejected_info[step["candidate"]] = step

    entries: list[MlVsLogicEntry] = []
    rankings = ranking.get("rankings", [])
    top_ml_id = rankings[0]["suspect_id"] if rankings else None
    top_ml_rejected = bool(top_ml_id and top_ml_id in rejected_info)

    for idx, item in enumerate(rankings, start=1):
        sid = item["suspect_id"]
        rej = rejected_info.get(sid)
        entries.append(
            MlVsLogicEntry(
                suspect_id=sid,
                name=name_by_id.get(sid, sid),
                ml_rank=idx,
                ml_score=item["score"],
                logic_verdict="rejected" if rej else "consistent",
                rejection_reason=rej.get("reason") if rej else None,
                rejection_clue_id=rej.get("clue_id") if rej else None,
                disagrees_with_top=(idx == 1 and rej is not None),
            )
        )

    if ranking.get("status") != "ok":
        summary = "ML model is not trained yet. Run `python ml/train.py`."
    elif top_ml_rejected and top_ml_id:
        top_name = name_by_id.get(top_ml_id, top_ml_id)
        summary = (
            f"Disagreement! ML ranked {top_name} ({top_ml_id}) #1, "
            f"but the Logic Solver proved a contradiction."
        )
    elif top_ml_id:
        top_name = name_by_id.get(top_ml_id, top_ml_id)
        summary = f"Agreement: ML's top suspect {top_name} ({top_ml_id}) survived the Logic Solver."
    else:
        summary = "No suspects available to compare."

    return MlVsLogicResult(
        ml_status=ranking.get("status", "model not trained"),
        solver_status=solver_res["status"],
        top_ml_suspect_id=top_ml_id,
        top_ml_rejected=top_ml_rejected,
        has_disagreement=top_ml_rejected,
        summary=summary,
        entries=entries,
    )
