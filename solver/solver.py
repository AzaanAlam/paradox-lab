"""DFS with backtracking solver for Paradox Lab cases."""

from solver.structures import Stack


NEGATION_PHRASES = (
    "not at",
    "was not at",
    "wasn't at",
    "never at",
    "could not have",
    "couldn't have",
    "alibi",
    "innocent",
    "ruled out",
)

ALIBI_PHRASES = (
    "was at",
    "was in",
    "was on",
    "seen at",
    "spotted at",
    "away",
    "elsewhere",
    "video call",
    "phone call",
    "at home",
    "out of town",
)


def _clue_rules_out_suspect(clue, suspect_id, crime_locations):
    """Return True if the clue clears/eliminates the given suspect."""
    if suspect_id not in clue.get("linked_suspect_ids", []):
        return False

    # Support explicit clue types if provided by a case
    clue_type = str(clue.get("type", "")).lower()
    if clue_type in ("alibi", "exclusion", "eliminates"):
        return True
    if clue_type in ("incriminating", "evidence", "motive"):
        return False

    text = clue.get("description", "").lower()

    # Direct negation rules the suspect out even if the crime location is mentioned
    if any(phrase in text for phrase in NEGATION_PHRASES):
        return True

    # A clue placing the suspect at the crime location does not clear them
    if any(location and location in text for location in crime_locations):
        return False

    # Otherwise, an alibi placing the suspect somewhere else rules them out
    return any(phrase in text for phrase in ALIBI_PHRASES)


def solve(case):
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

    crime_locations = [
        event.get("location", "").strip().lower()
        for event in timeline
        if event.get("location")
    ]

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
        if _clue_rules_out_suspect(clue, suspect_id, crime_locations):
            # Contradiction found: reject this suspect and backtrack
            step += 1
            trace.append(
                {
                    "step": step,
                    "action": "reject",
                    "candidate": suspect_id,
                    "reason": clue.get("description", "Ruled out by clue"),
                }
            )
            continue

        # Consistent with this clue: go deeper to check the next clue
        stack.push((suspect_id, clue_index + 1))

    if len(candidate_solutions) == 1:
        status = "unique"
    elif len(candidate_solutions) > 1:
        status = "ambiguous"
    else:
        status = "unsolvable"

    return {
        "status": status,
        "candidate_solutions": candidate_solutions,
        "states_explored": states_explored,
        "trace": trace,
    }
