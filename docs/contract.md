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