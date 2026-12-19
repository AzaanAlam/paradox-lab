"""DFS, BFS, and search comparison solver for Paradox Lab cases."""

import json
from pathlib import Path
import sys
import time

# Allow running directly as: python solver/solver.py
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from solver.rules import evaluate_rules
from solver.structures import Queue, Stack


def _determine_status(candidate_solutions):
    """Map surviving candidate solutions to unique, ambiguous, or unsolvable."""
    if len(candidate_solutions) == 1:
        return "unique"
    if len(candidate_solutions) > 1:
        return "ambiguous"
    return "unsolvable"


def solve(case, rules=None):
    """Check each suspect against all clues using DFS with backtracking.

    Returns a dict matching docs/contract.md:
      - status: "unique", "ambiguous", or "unsolvable"
      - candidate_solutions: list of surviving suspect IDs
      - states_explored: number of search states checked
      - trace: step-by-step log (consider, reject, backtrack, accept)
    """
    suspects = case.get("suspects", [])
    clues = case.get("clues", [])
    timeline = case.get("timeline", [])

    candidate_solutions = []
    trace = []
    states_explored = 0
    step = 0

    # Push initial DFS states onto our Stack in reverse order
    # so suspects are explored in their original list order.
    stack = Stack()
    for suspect in reversed(suspects):
        stack.push((suspect["suspect_id"], 0))

    while not stack.is_empty():
        suspect_id, clue_index = stack.pop()
        states_explored += 1

        if clue_index == 0:
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "consider",
                    "candidate": suspect_id,
                }
            )

        # Base case: suspect survived every clue
        if clue_index == len(clues):
            candidate_solutions.append(suspect_id)
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "accept",
                    "candidate": suspect_id,
                }
            )
            continue

        clue = clues[clue_index]
        passed, rule_name, reason = evaluate_rules(suspect_id, clue, timeline, rules=rules)
        if not passed:
            # Contradiction found: reject this suspect and backtrack
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "reject",
                    "candidate": suspect_id,
                    "clue_id": clue.get("clue_id", ""),
                    "rule": rule_name,
                    "reason": reason,
                }
            )
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "backtrack",
                    "candidate": suspect_id,
                    "reason": f"Backtracking after {rule_name} contradiction",
                }
            )
            continue

        # Consistent with this clue: go deeper to check the next clue
        stack.push((suspect_id, clue_index + 1))

    return {
        "status": _determine_status(candidate_solutions),
        "candidate_solutions": candidate_solutions,
        "states_explored": states_explored,
        "trace": trace,
    }


def solve_bfs(case, rules=None):
    """Check suspects against clues level-by-level using BFS and our custom Queue.

    In BFS, every surviving suspect is checked against clue 0 first,
    then clue 1, then clue 2, and so on.
    """
    suspects = case.get("suspects", [])
    clues = case.get("clues", [])
    timeline = case.get("timeline", [])

    candidate_solutions = []
    trace = []
    states_explored = 0
    step = 0

    queue = Queue()
    for suspect in suspects:
        queue.enqueue((suspect["suspect_id"], 0))

    while not queue.is_empty():
        suspect_id, clue_index = queue.dequeue()
        states_explored += 1

        if clue_index == 0:
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "consider",
                    "candidate": suspect_id,
                }
            )

        # Base case: suspect survived every clue
        if clue_index == len(clues):
            candidate_solutions.append(suspect_id)
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "accept",
                    "candidate": suspect_id,
                }
            )
            continue

        clue = clues[clue_index]
        passed, rule_name, reason = evaluate_rules(suspect_id, clue, timeline, rules=rules)

        if not passed:
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "reject",
                    "candidate": suspect_id,
                    "clue_id": clue.get("clue_id", ""),
                    "rule": rule_name,
                    "reason": reason,
                }
            )
            continue

        # Consistent with this clue: enqueue for the next clue level
        queue.enqueue((suspect_id, clue_index + 1))

    return {
        "status": _determine_status(candidate_solutions),
        "candidate_solutions": candidate_solutions,
        "states_explored": states_explored,
        "trace": trace,
    }


def compare_dfs_bfs(case, runs=100):
    """Run DFS and BFS on the same case and return timing + comparison table."""
    dfs_start = time.perf_counter()
    dfs_result = None
    for _ in range(runs):
        dfs_result = solve(case)
    dfs_ms = ((time.perf_counter() - dfs_start) / runs) * 1000

    bfs_start = time.perf_counter()
    bfs_result = None
    for _ in range(runs):
        bfs_result = solve_bfs(case)
    bfs_ms = ((time.perf_counter() - bfs_start) / runs) * 1000

    rows = [
        {
            "algorithm": "DFS (Stack)",
            "status": dfs_result["status"],
            "solutions": dfs_result["candidate_solutions"],
            "states_explored": dfs_result["states_explored"],
            "runtime_ms": round(dfs_ms, 4),
        },
        {
            "algorithm": "BFS (Queue)",
            "status": bfs_result["status"],
            "solutions": bfs_result["candidate_solutions"],
            "states_explored": bfs_result["states_explored"],
            "runtime_ms": round(bfs_ms, 4),
        },
    ]

    lines = [
        "| Algorithm | Status | Solutions | States Explored | Avg Runtime (ms) |",
        "| --- | --- | --- | ---: | ---: |",
    ]
    for row in rows:
        sols = ", ".join(row["solutions"]) if row["solutions"] else "none"
        lines.append(
            f"| {row['algorithm']} | {row['status']} | {sols} | {row['states_explored']} | {row['runtime_ms']:.4f} |"
        )

    return {
        "rows": rows,
        "table": "\n".join(lines),
        "dfs_result": dfs_result,
        "bfs_result": bfs_result,
    }


def what_if_disable_clue(case, clue_id, algorithm="dfs"):
    """Disable one clue by clue_id, rerun the solver, and report if the answer changed."""
    solver_fn = solve_bfs if algorithm == "bfs" else solve

    original_clues = case.get("clues", [])
    remaining_clues = [c for c in original_clues if c.get("clue_id") != clue_id]
    clue_found = len(remaining_clues) < len(original_clues)

    modified_case = dict(case)
    modified_case["clues"] = remaining_clues

    original_result = solver_fn(case)
    new_result = solver_fn(modified_case)

    status_changed = original_result["status"] != new_result["status"]
    solutions_changed = (
        original_result["candidate_solutions"] != new_result["candidate_solutions"]
    )

    return {
        "disabled_clue_id": clue_id,
        "clue_found": clue_found,
        "original_status": original_result["status"],
        "new_status": new_result["status"],
        "original_solutions": original_result["candidate_solutions"],
        "new_solutions": new_result["candidate_solutions"],
        "status_changed": status_changed,
        "answer_changed": status_changed or solutions_changed,
        "original_result": original_result,
        "new_result": new_result,
    }


if __name__ == "__main__":
    fixture_path = REPO_ROOT / "shared" / "example_case.json"
    with fixture_path.open("r", encoding="utf-8") as f:
        example_case = json.load(f)

    comparison = compare_dfs_bfs(example_case, runs=500)
    print("DFS vs BFS comparison on shared/example_case.json:\n")
    print(comparison["table"])
