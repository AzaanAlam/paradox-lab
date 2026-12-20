"""Rule interface and deduction rules for the Paradox Lab solver.

Each rule implements `check(suspect_id, clue, timeline)` and returns:
    (passed: bool, reason: str)
- (True, "") means the suspect is still consistent with this clue.
- (False, "...") means the clue rules out the suspect, with a readable reason.
"""

import re


NEGATION_PHRASES = (
    "not at",
    "was not at",
    "wasn't at",
    "never at",
    "absent from",
    "could not have",
    "couldn't have",
    "nowhere near",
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
    "alibi",
    "innocent",
    "ruled out",
)


def _get_crime_locations(timeline):
    """Return a list of lowercase locations from timeline events."""
    locations = []
    for event in timeline:
        loc = event.get("location", "").strip().lower()
        if loc and loc not in locations:
            locations.append(loc)
    return locations


def _normalize_time(text):
    """Extract a simple HH:MM (24-hour) time string from text or time field.

    Examples:
        "21:00" -> "21:00"
        "9pm" -> "21:00"
        "9:30 pm" -> "21:30"
        "8am" -> "08:00"
    Returns None if no time is found.
    """
    if not text:
        return None

    text = str(text).strip().lower()

    # Match 24-hour format like 21:00 or 09:30
    match_24 = re.search(r"\b(\d{1,2}):(\d{2})\b", text)
    if match_24:
        hour = int(match_24.group(1))
        minute = int(match_24.group(2))
        if "pm" in text and hour < 12:
            hour += 12
        elif "am" in text and hour == 12:
            hour = 0
        return f"{hour:02d}:{minute:02d}"

    # Match 12-hour format like 9pm or 9 pm
    match_12 = re.search(r"\b(\d{1,2})\s*(am|pm)\b", text)
    if match_12:
        hour = int(match_12.group(1))
        period = match_12.group(2)
        if period == "pm" and hour < 12:
            hour += 12
        elif period == "am" and hour == 12:
            hour = 0
        return f"{hour:02d}:00"

    return None


def _extract_place_from_text(text):
    """Try to extract a place name after 'at the', 'at', 'in the', or 'in'."""
    match = re.search(
        r"\b(?:at|in)\s+(?:the\s+)?([a-z][a-z\s]{1,25}?)(?:\s+at\b|\s+on\b|\s+during\b|[.,;!?]|$)",
        text.lower(),
    )
    if match:
        return match.group(1).strip()
    return None


class Rule:
    """Base interface for all solver rules."""

    name = "base_rule"

    def check(self, suspect_id, clue, timeline):
        """Return (passed, reason) for a suspect against one clue."""
        raise NotImplementedError("Subclasses must implement check()")


class EvidenceExclusionRule(Rule):
    """Rules out a suspect explicitly excluded by forensic or access evidence."""

    name = "evidence_exclusion"

    def check(self, suspect_id, clue, timeline):
        if suspect_id not in clue.get("linked_suspect_ids", []):
            return True, ""

        reliability = str(clue.get("reliability", "")).lower()
        if reliability in ("unverified", "unresolved"):
            return True, ""

        clue_type = str(clue.get("type", "")).lower()
        description = clue.get("description", "Ruled out by forensic evidence")
        if clue_type in ("exclusion", "eliminates", "forensic_exclusion"):
            return False, f"evidence_exclusion: {description}"
        return True, ""


class AlibiConflictRule(Rule):
    """Rules out a suspect if a clue gives them a valid alibi at the crime time."""

    name = "alibi_conflict"

    def check(self, suspect_id, clue, timeline):
        if suspect_id not in clue.get("linked_suspect_ids", []):
            return True, ""

        clue_type = str(clue.get("type", "")).lower()
        reliability = str(clue.get("reliability", "")).lower()
        description = clue.get("description", "Ruled out by alibi")

        # Unverified rumors, red herrings, and broken-alibi statements never rule out a suspect.
        if reliability in ("unverified", "unresolved"):
            return True, ""
        if clue_type in ("red_herring", "incriminating", "evidence", "motive", "statement", "broken_alibi"):
            return True, ""
        if clue_type in ("alibi", "exclusion", "eliminates"):
            return False, f"alibi_conflict: {description}"

        text = description.lower()
        crime_locations = _get_crime_locations(timeline)

        # If the clue places the suspect at the crime location (without negation),
        # it is not an alibi.
        if any(loc in text for loc in crime_locations) and not any(
            phrase in text for phrase in NEGATION_PHRASES
        ):
            return True, ""

        # Respect timestamps: if the clue states a time that does NOT match any
        # crime timeline event time, being elsewhere earlier/later is not an alibi.
        clue_time = _normalize_time(clue.get("time")) or _normalize_time(description)
        event_times = {_normalize_time(ev.get("time")) for ev in timeline if ev.get("time")}
        event_times.discard(None)
        if clue_time and event_times and clue_time not in event_times:
            return True, ""

        # Check for alibi wording (e.g., "was at the cafe", "on a video call")
        if any(phrase in text for phrase in ALIBI_PHRASES):
            return False, f"alibi_conflict: {description}"

        return True, ""


class PresenceRequiredRule(Rule):
    """Rules out a suspect if a clue shows they were not present where required."""

    name = "presence_required"

    def check(self, suspect_id, clue, timeline):
        description = clue.get("description", "Suspect was not present at the scene")
        clue_type = str(clue.get("type", "")).lower()
        reliability = str(clue.get("reliability", "")).lower()

        if reliability in ("unverified", "unresolved") or clue_type == "red_herring":
            return True, ""

        # Structured check: clue specifies who had access / was present
        required_ids = clue.get("required_suspect_ids")
        if required_ids is not None:
            if suspect_id not in required_ids:
                return False, f"presence_required: {description}"
            return True, ""

        if suspect_id not in clue.get("linked_suspect_ids", []):
            return True, ""

        # Structured check: explicit presence_required flag with present=False
        if clue_type == "presence_required" and clue.get("present") is False:
            return False, f"presence_required: {description}"

        # Text check: direct negation like "Bob was not at the museum"
        text = description.lower()
        if any(phrase in text for phrase in NEGATION_PHRASES):
            return False, f"presence_required: {description}"

        return True, ""


class TimelineOverlapRule(Rule):
    """Rules out a suspect if a clue puts them elsewhere at the time of a crime event."""

    name = "timeline_overlap"

    def check(self, suspect_id, clue, timeline):
        if suspect_id not in clue.get("linked_suspect_ids", []):
            return True, ""

        clue_type = str(clue.get("type", "")).lower()
        reliability = str(clue.get("reliability", "")).lower()
        if reliability in ("unverified", "unresolved"):
            return True, ""
        if clue_type in ("red_herring", "incriminating", "evidence", "motive", "statement", "broken_alibi"):
            return True, ""

        description = clue.get("description", "Timeline overlap conflict")
        clue_time = _normalize_time(clue.get("time")) or _normalize_time(description)
        if not clue_time:
            return True, ""

        clue_location = clue.get("location", "").strip().lower()
        if not clue_location:
            clue_location = _extract_place_from_text(description) or ""

        if not clue_location:
            return True, ""

        for event in timeline:
            event_time = _normalize_time(event.get("time"))
            event_location = event.get("location", "").strip().lower()
            if (
                event_time
                and event_location
                and clue_time == event_time
                and clue_location != event_location
                and event_location not in clue_location
            ):
                return (
                    False,
                    f"timeline_overlap: {description} (conflicts with {event.get('description', 'event')} at {event_location} at {event_time})",
                )

        return True, ""


# Ready-to-use rule instances and helper functions
evidence_exclusion = EvidenceExclusionRule()
alibi_conflict = AlibiConflictRule()
presence_required = PresenceRequiredRule()
timeline_overlap = TimelineOverlapRule()

DEFAULT_RULES = [
    evidence_exclusion,
    presence_required,
    timeline_overlap,
    alibi_conflict,
]


def evaluate_rules(suspect_id, clue, timeline, rules=None):
    """Run all rules on (suspect_id, clue, timeline).

    Returns (passed, rule_name, reason).
    """
    active_rules = DEFAULT_RULES if rules is None else rules
    for rule in active_rules:
        passed, reason = rule.check(suspect_id, clue, timeline)
        if not passed:
            return False, rule.name, reason
    return True, "", ""
