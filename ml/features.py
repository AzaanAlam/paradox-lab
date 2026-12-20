"""Suspect feature extraction using only public case fields (ZERO solver leakage).

Unlike the old baseline, this module does NOT call `solver.rules.evaluate_rules()`.
It extracts 9 independent statistical/domain features so the ML ranker learns
genuine evidence patterns and can realistically disagree with the logic solver
on red-herring suspects.

Usage:
    python -m ml.features
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Identifiers kept for joining/display (never passed as model inputs).
ID_COLUMNS: tuple[str, ...] = ("case_id", "suspect_id")

# 9 independent model feature columns derived strictly from public case facts.
FEATURE_COLUMNS: tuple[str, ...] = (
    "motive_strength",
    "opportunity_score",
    "has_required_access",
    "alibi_reliability",
    "relationship_closeness",
    "supporting_clue_count",
    "avg_supporting_reliability",
    "uncertain_clue_count",
    "total_linked_clues",
)

# Keys that must never appear in extracted feature rows.
FORBIDDEN_KEYS: frozenset[str] = frozenset(
    {
        "solution",
        "culprit_id",
        "is_culprit",
        "label",
        "answer",
        "is_misleading",
        "alibi_corroborated",
        "contradicts_suspect_ids",
    }
)

SUPPORTING_TYPES: frozenset[str] = frozenset({"incriminating", "evidence", "motive", "red_herring"})
UNCERTAIN_LABELS: frozenset[str] = frozenset({"unverified", "unresolved", "uncertain"})


def _public_fields_only(case: dict[str, Any]) -> dict[str, Any]:
    """Return a copy containing only public case keys (drops `solution`)."""
    return {
        "case_id": case.get("case_id", ""),
        "title": case.get("title", ""),
        "suspects": case.get("suspects", []),
        "clues": case.get("clues", []),
        "timeline": case.get("timeline", []),
    }


def _safe_float(value: Any, default: float) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _clue_reliability_score(clue: dict[str, Any]) -> float:
    if clue.get("reliability_score") is not None:
        return max(0.0, min(1.0, _safe_float(clue.get("reliability_score"), 0.5)))

    label = str(clue.get("reliability") or "").strip().lower()
    mapping = {
        "verified": 0.94,
        "contradiction": 0.94,
        "supported": 0.82,
        "uncertain": 0.45,
        "unverified": 0.40,
        "unresolved": 0.35,
    }
    return mapping.get(label, 0.55)


def extract_features(public_case: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract one independent feature row per suspect from a public case."""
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

        total_linked = len(linked_clues)
        supporting_scores: list[float] = []
        uncertain_count = 0

        for clue in linked_clues:
            ctype = str(clue.get("type") or "").strip().lower()
            rel_label = str(clue.get("reliability") or "").strip().lower()
            desc_lower = str(clue.get("description") or "").lower()
            rel_score = _clue_reliability_score(clue)

            is_uncertain = rel_label in UNCERTAIN_LABELS
            if is_uncertain:
                uncertain_count += 1

            # Intentional feature blindness: NEVER inspect `contradicts_suspect_ids`,
            # `alibi_corroborated`, `is_misleading`, or `classification == "contradiction"`.
            supports_ids = clue.get("supports_suspect_ids")
            mentions_scene = any(loc in desc_lower for loc in crime_locations)
            if supports_ids is not None:
                is_supporting = suspect_id in supports_ids
            else:
                is_supporting = (ctype in SUPPORTING_TYPES) or (not ctype and mentions_scene)
            if is_supporting:
                supporting_scores.append(rel_score)

        supporting_count = len(supporting_scores)
        avg_supporting_rel = (
            round(sum(supporting_scores) / supporting_count, 4) if supporting_count > 0 else 0.0
        )

        # Suspect-level traits (graceful defaults for legacy minimal cases).
        motive_strength = round(_safe_float(suspect.get("motive_strength"), 0.5), 4)
        opportunity_score = round(_safe_float(suspect.get("opportunity_score"), 0.5), 4)
        rel_closeness = round(_safe_float(suspect.get("relationship_closeness"), 0.5), 4)
        has_access_raw = (
            suspect.get("has_required_access")
            if suspect.get("has_required_access") is not None
            else suspect.get("has_access")
        )
        has_required_access = 1.0 if has_access_raw is True else (0.0 if has_access_raw is False else 0.5)

        if suspect.get("alibi_reliability") is not None:
            alibi_reliability = round(_safe_float(suspect.get("alibi_reliability"), 0.5), 4)
        else:
            # Estimate purely from alibi-typed clues' reliability (still NO solver call).
            alibi_scores = [
                _clue_reliability_score(c)
                for c in linked_clues
                if str(c.get("type") or "").lower() == "alibi"
                or "alibi" in str(c.get("description") or "").lower()
                or "video call" in str(c.get("description") or "").lower()
            ]
            alibi_reliability = round(max(alibi_scores), 4) if alibi_scores else 0.35

        row: dict[str, Any] = {
            "case_id": case_id,
            "suspect_id": suspect_id,
            "motive_strength": motive_strength,
            "opportunity_score": opportunity_score,
            "has_required_access": has_required_access,
            "alibi_reliability": alibi_reliability,
            "relationship_closeness": rel_closeness,
            "supporting_clue_count": float(supporting_count),
            "avg_supporting_reliability": avg_supporting_rel,
            "uncertain_clue_count": float(uncertain_count),
            "total_linked_clues": float(total_linked),
        }

        leaked = FORBIDDEN_KEYS.intersection(row.keys())
        if leaked:
            raise ValueError(f"Forbidden answer fields leaked into features: {sorted(leaked)}")

        rows.append(row)

    return rows


# Alias matching Screenshot 1 naming (`extract_suspect_features`).
extract_suspect_features = extract_features


def main() -> None:
    """Print extracted feature rows for shared/example_case_public.json."""
    fixture = REPO_ROOT / "shared" / "example_case_public.json"
    with fixture.open("r", encoding="utf-8") as handle:
        case = json.load(handle)

    rows = extract_features(case)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
