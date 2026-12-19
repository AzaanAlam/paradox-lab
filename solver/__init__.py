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
from solver.solver import compare_dfs_bfs, solve, solve_bfs, what_if_disable_clue
from solver.structures import HashTable, Queue, Stack

__all__ = [
    "AlibiConflictRule",
    "CaseGraph",
    "DEFAULT_RULES",
    "HashTable",
    "PresenceRequiredRule",
    "Queue",
    "Rule",
    "Stack",
    "TimelineOverlapRule",
    "alibi_conflict",
    "build_case_graph",
    "compare_dfs_bfs",
    "evaluate_rules",
    "presence_required",
    "solve",
    "solve_bfs",
    "timeline_overlap",
    "what_if_disable_clue",
]
