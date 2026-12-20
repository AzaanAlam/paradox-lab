"""Pydantic schemas for Paradox Lab cases.

Every field name here matches shared/example_case.json exactly, so a raw
JSON case can be loaded straight into `Case` without any renaming.

PublicCase is the same as Case but without the `solution` field, so solution
data can never leak through public API responses.
"""

from pydantic import BaseModel


class Suspect(BaseModel):
    """A single suspect in the case."""

    suspect_id: str
    name: str
    role: str | None = None
    motive: str | None = None
    relationship: str | None = None
    motive_strength: float | None = None
    opportunity_score: float | None = None
    relationship_closeness: float | None = None
    has_access: bool | None = None
    alibi_reliability: float | None = None


class Clue(BaseModel):
    """A clue that may link one or more suspects and timeline events."""

    clue_id: str
    description: str
    linked_suspect_ids: list[str]
    source: str | None = None
    reliability: str | None = None
    reliability_score: float | None = None
    linked_event_ids: list[str] = []
    type: str | None = None
    time: str | None = None
    location: str | None = None


class TimelineEvent(BaseModel):
    """One event on the case timeline (when/where the crime happened)."""

    event_id: str
    time: str
    description: str
    location: str


class Solution(BaseModel):
    """The actual answer to the case (must never be exposed publicly)."""

    culprit_id: str
    explanation: str | None = None


class Case(BaseModel):
    """A full case as stored in shared/example_case.json, including solution."""

    case_id: str
    title: str
    suspects: list[Suspect]
    clues: list[Clue]
    timeline: list[TimelineEvent]
    solution: Solution


class PublicCase(BaseModel):
    """A case with the solution stripped out for public API responses."""

    case_id: str
    title: str
    suspects: list[Suspect]
    clues: list[Clue]
    timeline: list[TimelineEvent]


class CreateCaseRequest(BaseModel):
    """Body for creating a new case."""

    template: str
    difficulty: str


class CaseSummary(BaseModel):
    """A one-line entry for the case Archive list (never includes the solution)."""

    case_id: str
    title: str
    template: str
    difficulty: str


class AccusationRequest(BaseModel):
    """Body for an accusation: which suspect the player thinks is guilty."""

    suspect_id: str


class AccusationResult(BaseModel):
    """Result of an accusation.

    The culprit is revealed here only after an accusation is made; it is never
    returned by the public GET case endpoint.
    """

    correct: bool
    culprit_id: str


class AccusationReport(BaseModel):
    """Full report returned after the player accuses a suspect.

    Includes the key clues that point at the culprit, the (optional)
    explanation, and the solver's status for the case.
    """

    correct: bool
    culprit_id: str
    culprit_name: str
    accused_id: str
    key_clues: list[Clue]
    explanation: str | None = None
    solver_status: str


class TheoryRequest(BaseModel):
    """Body for testing a theory: which suspect the player wants to reason about."""

    suspect_id: str
    linked_clue_ids: list[str] | None = None


class TheoryClueCheck(BaseModel):
    """Per-clue evaluation against a player's proposed suspect."""

    clue_id: str
    description: str
    consistent: bool
    rule: str | None = None
    reason: str | None = None
    reliability: str | None = None


class TheoryResult(BaseModel):
    """Result of testing a player's suspect theory without revealing the culprit."""

    suspect_id: str
    suspect_name: str
    verdict: str  # "consistent" | "contradicted"
    consistent_clues: list[TheoryClueCheck]
    contradicting_clues: list[TheoryClueCheck]
    status: str
    trace: list[dict]


class WhatIfRequest(BaseModel):
    """Body for What-If analysis: one or more clues marked unreliable."""

    disabled_clue_ids: list[str]
    algorithm: str = "dfs"
    find_first: bool = False


class SolverTraceResult(BaseModel):
    """The sanitized solver result shown to the player.

    Only `status` and `trace` are exposed. `candidate_solutions` (the answer)
    is intentionally omitted so the culprit can never leak.
    """

    status: str
    trace: list[dict]


class GatedSolverTrace(BaseModel):
    """The solver-trace response, gated on whether the case has been accused.

    Before an accusation (`revealed` false) the accept step's candidate and the
    candidate_solutions are removed so the culprit is never revealed. After an
    accusation the full trace (and candidate_solutions) are returned.
    """

    status: str
    states_explored: int
    trace: list[dict]
    revealed: bool
    candidate_solutions: list[str] | None = None


class FullSolverResult(BaseModel):
    """The full, unsanitized solver result for the AI Lab.

    Unlike SolverTraceResult, this includes `candidate_solutions` (the answer)
    and the complete trace with `accept` steps. The frontend gates it behind an
    explicit "reveals the answer" warning.
    """

    status: str
    candidate_solutions: list[str]
    states_explored: int
    trace: list[dict]
    runtime_ms: float | None = None
    algorithm: str | None = None
    max_frontier: int | None = None
    search_tree: dict | None = None
    find_first: bool | None = None


class SolverCompareRow(BaseModel):
    """One row in the algorithm comparison table."""

    algorithm: str
    key: str | None = None
    status: str
    solutions: list[str]
    states_explored: int
    max_frontier: int | None = None
    trace_steps: int | None = None
    runtime_ms: float


class SolverCompareResult(BaseModel):
    """Full output of solver comparison for the AI Lab."""

    rows: list[SolverCompareRow]
    table: str
    dfs_result: dict
    bfs_result: dict
    best_first_result: dict | None = None
    astar_result: dict | None = None
    mode: str | None = None


class MlRankingEntry(BaseModel):
    """One suspect's estimated score from the ML ranker (not logical proof)."""

    suspect_id: str
    score: float
    top_factors: list[dict] | None = None


class MlRankingResult(BaseModel):
    """Response shape for GET /cases/{case_id}/ranking."""

    status: str
    rankings: list[MlRankingEntry]


class MlVsLogicEntry(BaseModel):
    """Side-by-side comparison of ML suspicion score and Logic Solver verdict."""

    suspect_id: str
    name: str
    ml_rank: int
    ml_score: float
    logic_verdict: str  # "consistent" | "rejected"
    rejection_reason: str | None = None
    rejection_clue_id: str | None = None
    disagrees_with_top: bool = False


class MlVsLogicResult(BaseModel):
    """Full ML vs Logic Solver comparison for a case."""

    ml_status: str
    solver_status: str
    top_ml_suspect_id: str | None = None
    top_ml_rejected: bool = False
    has_disagreement: bool = False
    summary: str
    entries: list[MlVsLogicEntry]


def to_public_case(case: Case) -> PublicCase:
    """Convert a full Case into a PublicCase, dropping the solution field."""
    return PublicCase(
        case_id=case.case_id,
        title=case.title,
        suspects=case.suspects,
        clues=case.clues,
        timeline=case.timeline,
    )
