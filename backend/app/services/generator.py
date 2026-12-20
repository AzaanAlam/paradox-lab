"""Procedural case generator for Paradox Lab (theft template).

Produces a case dict whose field names match shared/example_case.json exactly:

    {
      "case_id": str,
      "title": str,
      "suspects": [{"suspect_id", "name"}, ...],
      "clues": [{"clue_id", "description", "linked_suspect_ids"}, ...],
      "timeline": [{"event_id", "time", "description", "location"}, ...],
      "solution": {"culprit_id": str}
    }

Only the theft template is implemented. The clues are text-only (no `type`
field) so the existing rules in solver/rules.py can deduce the culprit using
the same text patterns as the shipped example case.

Difficulty controls the number of suspects, the number of clues, and how many
misleading (red herring) clues are mixed in. Every extra clue is chosen so it
never changes the solution: innocents only get alibis (which rule them out) and
the culprit only gets evidence placing them at the scene.
"""

import random

# ---------------------------------------------------------------------------
# Difficulty settings. "suspects"/"clues" are inclusive ranges; "misleading"
# is the range of red-herring clues. "tight_timeline" adds a second, slightly
# later timeline event at the same scene so the timeline feels busier.
# ---------------------------------------------------------------------------
DIFFICULTY_SETTINGS = {
    "easy": {
        "suspects": (3, 3),
        "clues": (5, 7),
        "misleading": (0, 0),
        "tight_timeline": False,
    },
    "medium": {
        "suspects": (5, 5),
        "clues": (9, 11),
        "misleading": (1, 2),
        "tight_timeline": False,
    },
    "hard": {
        "suspects": (6, 8),
        "clues": (13, 15),
        "misleading": (3, 4),
        "tight_timeline": True,
    },
}

# Story ingredient pools. Scenes are where the crime happens; alibi places are
# everywhere else, so a suspect "at the cafe" can never also be "at the museum".
THEFT_ITEMS = ["diamond", "painting", "watch", "necklace", "artifact", "gem"]
SCENES = ["museum", "gallery", "vault", "bank", "estate", "jewelry store"]
ALIBI_PLACES = [
    "cafe", "gym", "library", "restaurant", "theater", "park", "office",
    "airport", "hospital", "stadium",
]
NAME_POOL = [
    "Alice", "Bob", "Carol", "Dave", "Eve", "Frank", "Grace", "Hank",
    "Iris", "Jack", "Kelly", "Leo",
]

# The crime always happens at 21:00. The timeline stores the 24-hour form, while
# clue descriptions use "9pm" so solver/rules.py normalizes both to "21:00".
CRIME_TIME = "21:00"
CRIME_TIME_TEXT = "9pm"


def _make_suspects(rng, count):
    """Build a list of suspects with unique IDs s1..sN."""
    names = rng.sample(NAME_POOL, count)
    return [{"suspect_id": f"s{i + 1}", "name": name} for i, name in enumerate(names)]


def _make_timeline(rng, scene, item, tight):
    """Build the crime timeline.

    For "tight" levels a second event a few minutes later (same scene) is added
    so the timeline is busier. Keeping the same location means the solver still
    only treats the single scene as the crime location.
    """
    timeline = [
        {
            "event_id": "e1",
            "time": CRIME_TIME,
            "description": f"{item.capitalize()} stolen",
            "location": scene,
        }
    ]
    if tight:
        timeline.append(
            {
                "event_id": "e2",
                "time": "21:05",
                "description": "Alarm raised",
                "location": scene,
            }
        )
    return timeline


def _culprit_clue(rng, scene, culprit_name):
    """A clue placing the culprit at the scene (always survives the rules)."""
    templates = [
        f"{culprit_name} was seen at the {scene} at {CRIME_TIME_TEXT}",
        f"{culprit_name}'s fingerprints were found at the {scene}",
    ]
    return rng.choice(templates)


def _alibi_clue(rng, scene, name):
    """An alibi placing an innocent away from the scene (rules them out)."""
    place = rng.choice([p for p in ALIBI_PLACES if p != scene])
    templates = [
        f"{name} was at the {place} at {CRIME_TIME_TEXT}",
        f"{name} was at the {place} at 8:30pm",
        f"{name} was on a video call at {CRIME_TIME_TEXT}",
    ]
    return rng.choice(templates)


def _misleading_clue(rng, scene, name):
    """A believable red herring that does NOT change the solution.

    These make an innocent look suspicious (near the scene earlier, or odd
    behaviour) but never rule out the culprit and never clear the innocent,
    whose real alibi still rules them out.
    """
    templates = [
        f"{name} was seen near the {scene} at 8pm",
        f"{name} bought gloves the day before",
        f"{name} was seen walking past the {scene} the day before",
    ]
    return rng.choice(templates)


def generate_case(template="theft", difficulty="easy", seed=None):
    """Generate a solvable theft case at the requested difficulty.

    The same `seed` always produces the same case. The culprit is chosen at
    random and stored only in `solution.culprit_id` (never in the clue text).
    """
    if template != "theft":
        raise ValueError(f"Unsupported template: {template!r} (only 'theft' is implemented)")
    if difficulty not in DIFFICULTY_SETTINGS:
        raise ValueError(f"Unsupported difficulty: {difficulty!r}")

    settings = DIFFICULTY_SETTINGS[difficulty]
    rng = random.Random(seed)

    # 1. Suspects and culprit.
    suspect_count = rng.randint(*settings["suspects"])
    suspects = _make_suspects(rng, suspect_count)
    culprit = rng.choice(suspects)
    culprit_id = culprit["suspect_id"]

    # 2. Timeline (crime event + optional tighter second event).
    scene = rng.choice(SCENES)
    item = rng.choice(THEFT_ITEMS)
    timeline = _make_timeline(rng, scene, item, settings["tight_timeline"])

    # 3. Base clues: one per suspect (culprit at the scene, innocents alibied).
    clues = []
    clue_number = 0

    def add_clue(description, linked_ids):
        nonlocal clue_number
        clue_number += 1
        clues.append(
            {
                "clue_id": f"c{clue_number}",
                "description": description,
                "linked_suspect_ids": linked_ids,
            }
        )

    innocents = [s for s in suspects if s["suspect_id"] != culprit_id]
    for suspect in suspects:
        if suspect["suspect_id"] == culprit_id:
            add_clue(_culprit_clue(rng, scene, suspect["name"]), [culprit_id])
        else:
            add_clue(_alibi_clue(rng, scene, suspect["name"]), [suspect["suspect_id"]])

    # 4. Misleading clues (red herrings aimed only at innocents).
    misleading_count = rng.randint(*settings["misleading"])
    for _ in range(misleading_count):
        innocent = rng.choice(innocents)
        add_clue(_misleading_clue(rng, scene, innocent["name"]), [innocent["suspect_id"]])

    # 5. Corroborating clues to reach the target clue count. These reinforce
    #    the existing conclusion (more alibi for innocents, more evidence for
    #    the culprit) so the solution stays unique.
    target_clues = rng.randint(*settings["clues"])
    extra_needed = max(0, target_clues - len(clues))
    for _ in range(extra_needed):
        if rng.random() < 0.5:
            innocent = rng.choice(innocents)
            add_clue(_alibi_clue(rng, scene, innocent["name"]), [innocent["suspect_id"]])
        else:
            culprit_name = next(s["name"] for s in suspects if s["suspect_id"] == culprit_id)
            add_clue(_culprit_clue(rng, scene, culprit_name), [culprit_id])

    return {
        "case_id": f"case_theft_{seed if seed is not None else rng.randrange(1000, 10000)}",
        "title": f"The Missing {item.capitalize()}",
        "suspects": suspects,
        "clues": clues,
        "timeline": timeline,
        "solution": {"culprit_id": culprit_id},
    }
