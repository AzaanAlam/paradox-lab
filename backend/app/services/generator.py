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

Only the theft template and easy difficulty are implemented so far. The clues
are text-only (no `type` field) so the existing rules in solver/rules.py can
deduce the culprit using the same text patterns as the shipped example case.
"""

import random

# Story ingredient pools. Scenes are where the crime happens; alibi places are
# everywhere else, so a suspect "at the cafe" can never also be "at the museum".
THEFT_ITEMS = ["diamond", "painting", "watch", "necklace", "artifact", "gem"]
SCENES = ["museum", "gallery", "vault", "bank", "estate", "jewelry store"]
ALIBI_PLACES = ["cafe", "gym", "library", "restaurant", "theater", "park", "office"]
NAME_POOL = ["Alice", "Bob", "Carol", "Dave", "Eve", "Frank", "Grace", "Hank"]

# The crime always happens at 21:00. The timeline stores the 24-hour form, while
# clue descriptions use "9pm" so solver/rules.py normalizes both to "21:00".
CRIME_TIME = "21:00"
CRIME_TIME_TEXT = "9pm"

# Number of suspects for the easy difficulty.
EASY_SUSPECT_COUNT = 3


def generate_case(template="theft", difficulty="easy", seed=None):
    """Generate a solvable theft case.

    The same `seed` always produces the same case. The culprit is chosen at
    random and stored only in `solution.culprit_id` (never in the clue text).
    """
    if template != "theft":
        raise ValueError(f"Unsupported template: {template!r} (only 'theft' is implemented)")

    # Use a seeded RNG so results are reproducible for a given seed.
    rng = random.Random(seed)

    # 1. Pick suspects and the culprit.
    names = rng.sample(NAME_POOL, EASY_SUSPECT_COUNT)
    suspects = [
        {"suspect_id": f"s{i + 1}", "name": name} for i, name in enumerate(names)
    ]
    culprit = rng.choice(suspects)
    culprit_id = culprit["suspect_id"]

    # 2. Build the timeline: a single theft event at the crime scene.
    scene = rng.choice(SCENES)
    item = rng.choice(THEFT_ITEMS)
    timeline = [
        {
            "event_id": "e1",
            "time": CRIME_TIME,
            "description": f"{item.capitalize()} stolen",
            "location": scene,
        }
    ]

    # 3. Derive one clue per suspect from the timeline.
    clues = []
    clue_number = 0
    for suspect in suspects:
        clue_number += 1
        suspect_id = suspect["suspect_id"]

        if suspect_id == culprit_id:
            # Culprit: placed at the scene, so they survive every rule.
            description = f"{suspect['name']} was seen at the {scene} at {CRIME_TIME_TEXT}"
        else:
            # Non-culprit: an alibi somewhere other than the scene. The
            # timeline_overlap / alibi_conflict rules rule them out.
            place = rng.choice([p for p in ALIBI_PLACES if p != scene])
            description = f"{suspect['name']} was at the {place} at {CRIME_TIME_TEXT}"

        clues.append(
            {
                "clue_id": f"c{clue_number}",
                "description": description,
                "linked_suspect_ids": [suspect_id],
            }
        )

    # 4. Misleading clues: none for easy. Harder difficulties can append a few
    #    extra believable-but-wrong clues here later.

    return {
        "case_id": f"case_theft_{seed if seed is not None else rng.randrange(1000, 10000)}",
        "title": f"The Missing {item.capitalize()}",
        "suspects": suspects,
        "clues": clues,
        "timeline": timeline,
        "solution": {"culprit_id": culprit_id},
    }
