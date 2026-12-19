"""DFS with backtracking solver for Paradox Lab cases."""

from solver.rules import evaluate_rules
from solver.structures import Stack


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
      - states_explored: number of suspects checked
      - trace: step-by-step log of solver actions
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

        if clue_index == 0:
            states_explored += 1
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
