# Paradox Lab: Data Contract

## Solver output
The solver function `solve(case)` returns:

```json
{
  "status": "unique",
  "candidate_solutions": ["s2"],
  "states_explored": 3,
  "trace": [
    {"step": 1, "action": "consider", "candidate": "s1"},
    {"step": 2, "action": "reject", "candidate": "s1", "reason": "Alice was at the cafe"}
  ]
}
```

- status: "unique", "ambiguous" or "unsolvable"
- candidate_solutions: list of suspect IDs that survive
- states_explored: how many suspects or states were checked
- trace: step-by-step log of what the solver did

## Accusation report
`POST /cases/{case_id}/accuse` returns:

```json
{
  "correct": true,
  "culprit_id": "s2",
  "culprit_name": "Bob",
  "accused_id": "s2",
  "key_clues": [{"clue_id": "c3", "description": "...", "linked_suspect_ids": ["s2"]}],
  "explanation": null,
  "solver_status": "unique"
}
```

- correct: whether the accused suspect is the culprit
- culprit_id / culprit_name: the real answer, revealed only after an accusation
- accused_id: the suspect the player accused
- key_clues: the clues that point at the culprit
- explanation: optional story explanation (from `solution.explanation`, if present)
- solver_status: "unique", "ambiguous" or "unsolvable"

## Gated solver trace
`GET /cases/{case_id}/solver-trace` is gated on whether the case has been accused.

Before an accusation (`revealed: false`), the accept step's candidate and the
candidate_solutions are removed so the culprit is never revealed:

```json
{
  "status": "unique",
  "states_explored": 7,
  "trace": [
    {"step": 1, "action": "consider", "candidate": "s1"},
    {"step": 4, "action": "accept"}
  ],
  "revealed": false,
  "candidate_solutions": null
}
```

After an accusation (`revealed: true`), the full trace and candidate_solutions
are returned:

```json
{
  "status": "unique",
  "states_explored": 7,
  "trace": [
    {"step": 4, "action": "accept", "candidate": "s2"}
  ],
  "revealed": true,
  "candidate_solutions": ["s2"]
}
```