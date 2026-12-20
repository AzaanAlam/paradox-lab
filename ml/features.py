"""Suspect feature extraction using only public case fields (no answer leakage).

Reuses `solver.rules.evaluate_rules` so contradiction and alibi checks stay
consistent with the classical DSA solver.

Usage:
    python -m ml.features
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

# Allow running directly as `python ml/features.py` from any directory.
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from solver.rules import evaluate_rules  # noqa: E402

# Identifiers kept for joining/display (never passed as model inputs).
ID_COLUMNS: tuple[str, ...] = ("case_id", "suspect_id")

# Model feature columns derived strictly from public case facts.
FEATURE_COLUMNS: tuple[str, ...] = (
    "evidence_count",
    "contradictions",
    "alibi_consistency",
    "timeline_matches",
)

# Keys that must never appear in extracted feature rows.
FORBIDDEN_KEYS: frozenset[str] = frozenset({"solution", "culprit_id", "is_culprit", "label", "answer"})

ALIBI_KEYWORDS: tuple[str, ...] = ("cafe", "video call", "home", "alibi", "confirmed", "away")


def _public_fields_only(case: dict[str, Any]) -> dict[str, Any]:
    """Return a copy containing only public case keys (drops `solution`)."""
    return {
        "case_id": case.get("case_id", ""),
        "title": case.get("title", ""),
        "suspects": case.get("suspects", []),
        "clues": case.get("clues", []),
        "timeline": case.get("timeline", []),
    }


def extract_features(public_case: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract one feature row per suspect from a public case.

    Features per suspect:
      - `evidence_count`: number of clues linked to this suspect
      - `contradictions`: number of linked clues failing solver deduction rules
      - `alibi_consistency`: 0.0 if contradicted, 1.0 if alibi clue with no conflict,
        else 0.5 (neutral / no alibi statement)
      - `timeline_matches`: number of linked clues mentioning a timeline crime location
    """
    safe_case = _public_fields_only(public_case)
    case_id = str(safe_case["case_id"])
    suspects = list(safe_case["suspects"])
    clues = list(safe_case["clues"])
    timeline = list(safe_case["timeline"])

    crime_locations = [
        str(event.get("location", "")).strip().lower()
        for event in timeline
        if str(event.get("location", "")).strip()
    ]

    rows: list[dict[str, Any]] = []
    for suspect in suspects:
        suspect_id = str(suspect["suspect_id"])
        linked_clues = [
            clue for clue in clues if suspect_id in clue.get("linked_suspect_ids", [])
        ]

        evidence_count = len(linked_clues)
        contradictions = 0
        has_alibi_clue = False
        timeline_matches = 0

        for clue in linked_clues:
            passed, _rule_name, _reason = evaluate_rules(suspect_id, clue, timeline)
            if not passed:
                contradictions += 1

            desc_lower = str(clue.get("description", "")).lower()
            if any(keyword in desc_lower for keyword in ALIBI_KEYWORDS):
                has_alibi_clue = True
            if any(location in desc_lower for location in crime_locations):
                timeline_matches += 1

        if contradictions > 0:
            alibi_consistency = 0.0
        elif has_alibi_clue:
            alibi_consistency = 1.0
        else:
            alibi_consistency = 0.5

        row: dict[str, Any] = {
            "case_id": case_id,
            "suspect_id": suspect_id,
            "evidence_count": evidence_count,
            "contradictions": contradictions,
            "alibi_consistency": alibi_consistency,
            "timeline_matches": timeline_matches,
        }

        leaked = FORBIDDEN_KEYS.intersection(row.keys())
        if leaked:
            raise ValueError(f"Forbidden answer fields leaked into features: {sorted(leaked)}")

        rows.append(row)

    return rows


def main() -> None:
    """Print extracted feature rows for shared/example_case_public.json."""
    fixture = REPO_ROOT / "shared" / "example_case_public.json"
    with fixture.open("r", encoding="utf-8") as handle:
        case = json.load(handle)

    rows = extract_features(case)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
