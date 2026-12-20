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

- `ml/dataset.py` builds a CSV with columns `case_id, template, suspect_id, <features>, label` using the backend generator (`backend/app/services/validator.py:generate_valid_case`).
- Default batch: **60 valid `theft` cases** (20 `easy`, 20 `medium`, 20 `hard`, deterministic seeds `1..60`), producing **297 suspect rows** in `ml/dataset_sample.csv`.
- The `label` (`1` = culprit, `0` = innocent) is read from the private `solution` field separately from `extract_features`.
- `split_by_template()` groups rows by `template` so the same mystery template never appears in both train and test splits (fixed seed: `42`).
- Because only the `theft` template exists right now, training falls back to a **disjoint `by_case` group split** (`train` and `test` share zero `case_id`s). If only 1 case is provided, it falls back to a single-template smoke test and prints a warning.

## Model & Metrics

- Pipeline: `StandardScaler` → `LogisticRegression(random_state=42, max_iter=1000)`
- Artifact: saved with `joblib` to `ml/suspect_ranker.joblib` (not committed to git)
- Current run via `python ml/train.py` on 60 generated `theft` cases:
  - **Dataset size:** 297 suspect rows across 60 cases (`theft` template)
  - **Split:** `by_case` (`train=224, test=73`, zero case overlap)
  - **Accuracy:** `1.0000`
  - **F1 score:** `1.0000`

## Inference Output (`ml/rank.py`)

- If the model file is missing: `{"status": "model not trained", "rankings": []}`
- If trained (sample output on `case_001`):

```json
{
  "status": "ok",
  "rankings": [
    {"suspect_id": "s2", "score": 0.9386},
    {"suspect_id": "s1", "score": 0.0045},
    {"suspect_id": "s3", "score": 0.0045}
  ]
}
```

## Limitations

- **Single template so far (`theft` only).** Even with 60 generated cases, the generator gives innocent suspects alibi contradictions and places the culprit at the crime scene, which makes the `1.0000` score expectedly optimistic. True cross-template evaluation requires `sabotage` and `cybercrime` templates.
- A model trained on a single fixture (`case_001`) is meaningless; always retrain after generating a multi-template dataset.
- Scores are statistical estimates, **not logical proof**. When the ML ranker disagrees with the DSA solver, the solver's deductive rule rejection always takes precedence.
- Keyword-based `alibi_consistency` and `timeline_matches` features are simple baselines and should be revisited once richer clue schemas exist.
- `GET /cases/{id}/ranking` must be wired in `backend/` by the backend owner once the team agrees on the response contract.
