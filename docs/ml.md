# Paradox Lab — ML Suspect Ranker Notes

## Overview

The ML pipeline (`ml/`) predicts a **model estimate** (never proof) of each suspect's likelihood of being the culprit using **only public case fields**. Unlike the classical DSA solver (`solver/`), which proves/rejects suspects deterministically via rules, the ML ranker provides probabilistic estimates to compare against the solver inside the AI Lab.

## Features (`ml/features.py`)

`extract_features(public_case)` drops `solution` before processing and outputs one row per suspect:

| Feature | Type | Description |
| :--- | :--- | :--- |
| `evidence_count` | int | Number of clues linked to the suspect via `linked_suspect_ids` |
| `contradictions` | int | Number of linked clues failing `solver.rules.evaluate_rules()` |
| `alibi_consistency` | float | `0.0` if contradicted, `1.0` if an alibi keyword exists without conflict, `0.5` otherwise |
| `timeline_matches` | int | Number of linked clues mentioning a crime location from `timeline` |

No answer-derived fields (`solution`, `culprit_id`, `label`, `answer`) are ever emitted by `extract_features`.

## Dataset & Split (`ml/dataset.py`, `ml/train.py`)

- `ml/dataset.py` builds a CSV with columns `case_id, template, suspect_id, <features>, label`.
- The `label` (`1` = culprit, `0` = innocent) is read from the private `solution` field separately from `extract_features`.
- `split_by_template()` groups rows by `template` so the same mystery template never appears in both train and test splits (fixed seed: `42`).
- When fewer than 2 templates exist, `train.py` falls back to a **single-template smoke test** and prints a warning.

## Model & Metrics

- Pipeline: `StandardScaler` → `LogisticRegression(random_state=42, max_iter=1000)`
- Artifact: saved with `joblib` to `ml/suspect_ranker.joblib` (not committed to git)
- Current smoke-test run on `shared/example_case.json` (`case_001`):
  - **Dataset size:** 3 suspect rows across 1 case (`unknown` template)
  - **Split:** `single_template_smoke_test` (`train=3, test=3`)
  - **Accuracy:** `1.0000`
  - **F1 score:** `1.0000`

## Inference Output (`ml/rank.py`)

- If the model file is missing: `{"status": "model not trained", "rankings": []}`
- If trained (sample output on `case_001`):

```json
{
  "status": "ok",
  "rankings": [
    {"suspect_id": "s2", "score": 0.764},
    {"suspect_id": "s1", "score": 0.1181},
    {"suspect_id": "s3", "score": 0.1181}
  ]
}
```

## Limitations

- **A model trained on one fixture is meaningless.** Current `1.0000` metrics only prove the pipeline executes end-to-end; proper evaluation requires many generated cases spanning multiple templates (`theft`, `sabotage`, `cybercrime`).
- Scores are statistical estimates, **not logical proof**. When the ML ranker disagrees with the DSA solver, the solver's deductive rule rejection always takes precedence.
- Keyword-based `alibi_consistency` and `timeline_matches` features are simple baselines and should be revisited once the procedural generator produces richer clue schemas.
- `GET /cases/{id}/ranking` must be wired in `backend/` by the backend owner once the team agrees on the response contract.
