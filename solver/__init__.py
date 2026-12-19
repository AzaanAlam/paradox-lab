"""Paradox Lab solver package."""

from solver.graph import CaseGraph, build_case_graph
from solver.rules import (
    AlibiConflictRule,
    DEFAULT_RULES,
    PresenceRequiredRule,
    Rule,
    TimelineOverlapRule,
    alibi_conflict,
    evaluate_rules,
    presence_required,
    timeline_overlap,
)
from solver.solver import solve
from solver.structures import Queue, Stack

__all__ = [
    "AlibiConflictRule",
    "CaseGraph",
    "DEFAULT_RULES",
    "PresenceRequiredRule",
    "Queue",
    "Rule",
    "Stack",
    "TimelineOverlapRule",
    "alibi_conflict",
    "build_case_graph",
    "evaluate_rules",
    "presence_required",
    "solve",
    "timeline_overlap",
]
