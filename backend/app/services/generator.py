"""Procedural case generator for Paradox Lab.

Supports three templates:
- `theft`
- `missing_person`
- `murder`

Produces a case dict whose field names match shared/example_case.json exactly:

    {
      "case_id": str,
      "title": str,
      "suspects": [{"suspect_id", "name"}, ...],
      "clues": [{"clue_id", "description", "linked_suspect_ids"}, ...],
      "timeline": [{"event_id", "time", "description", "location"}, ...],
      "solution": {"culprit_id": str, "explanation": str}
    }

Clues are text-only (no `type` field) so the existing rules in solver/rules.py
can deduce the culprit using the same text patterns as the shipped fixture.

Difficulty controls suspect count, clue count, and how many misleading
(red herring) clues are mixed in without changing the unique solution.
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

# Story pools per mystery template. Every template keeps its scenes distinct
# from ALIBI_PLACES so an innocent suspect's alibi always contradicts the scene.
TEMPLATE_CONFIGS = {
    "theft": {
        "subjects": ["diamond", "painting", "watch", "necklace", "artifact", "gem"],
        "scenes": ["museum", "gallery", "vault", "bank", "estate", "jewelry store"],
        "title": lambda subject, _scene: f"The Missing {subject.capitalize()}",
        "event": lambda subject: f"{subject.capitalize()} stolen",
        "followup": "Alarm raised",
        "culprit_clues": [
            lambda name, scene, _subject, t: f"{name} was seen at the {scene} at {t}",
            lambda name, scene, _subject, _t: f"{name}'s fingerprints were found at the {scene}",
        ],
        "explanation": lambda name, scene, subject: (
            f"{name} lacked a valid alibi and physical evidence tied them to the {scene} "
            f"where the {subject} was stolen."
        ),
    },
    "missing_person": {
        "subjects": ["curator", "journalist", "heir", "professor", "diplomat", "archivist"],
        "scenes": ["station", "harbor", "hotel", "campus", "warehouse", "pier"],
        "title": lambda subject, _scene: f"Missing {subject.capitalize()}",
        "event": lambda subject: f"{subject.capitalize()} reported missing",
        "followup": "Security footage checked",
        "culprit_clues": [
            lambda name, scene, subject, t: f"{name} was seen meeting the {subject} at the {scene} at {t}",
            lambda name, scene, subject, _t: f"{name} dropped the {subject}'s pass at the {scene}",
        ],
        "explanation": lambda name, scene, subject: (
            f"All other suspects had verified alibis, while evidence placed {name} with the "
            f"{subject} at the {scene}."
        ),
    },
    "murder": {
        "subjects": ["collector", "baron", "director", "judge", "senator", "broker"],
        "scenes": ["study", "mansion", "ballroom", "conservatory", "penthouse", "cabin"],
        "title": lambda _subject, scene: f"Murder in the {scene.capitalize()}",
        "event": lambda subject: f"{subject.capitalize()} found dead",
        "followup": "Body discovered",
        "culprit_clues": [
            lambda name, scene, _subject, t: f"{name} was seen fleeing the {scene} at {t}",
            lambda name, scene, _subject, _t: f"{name}'s weapon was found at the {scene}",
        ],
        "explanation": lambda name, scene, subject: (
            f"Every innocent suspect was cleared by alibis, leaving {name} tied to the "
            f"{subject}'s murder at the {scene}."
        ),
    },
}

SUPPORTED_TEMPLATES = tuple(TEMPLATE_CONFIGS.keys())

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


def _make_timeline(config, scene, subject, tight):
    """Build the crime timeline.

    For "tight" levels a second event a few minutes later (same scene) is added
    so the timeline is busier. Keeping the same location means the solver still
    only treats the single scene as the crime location.
    """
    timeline = [
        {
            "event_id": "e1",
            "time": CRIME_TIME,
            "description": config["event"](subject),
            "location": scene,
        }
    ]
    if tight:
        timeline.append(
            {
                "event_id": "e2",
                "time": "21:05",
                "description": config["followup"],
                "location": scene,
            }
        )
    return timeline


def _culprit_clue(rng, config, scene, subject, culprit_name):
    """A clue placing the culprit at the scene (always survives the rules)."""
    builder = rng.choice(config["culprit_clues"])
    return builder(culprit_name, scene, subject, CRIME_TIME_TEXT)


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
    """A believable red herring that does NOT change the solution."""
    templates = [
        f"{name} was seen near the {scene} at 8pm",
        f"{name} bought gloves the day before",
        f"{name} was seen walking past the {scene} the day before",
    ]
    return rng.choice(templates)


def generate_case(template="theft", difficulty="easy", seed=None):
    """Generate a solvable case for the requested template and difficulty.

    The same `seed` always produces the same case. The culprit is chosen at
    random and stored only in `solution.culprit_id` (never in public clue text).
    """
    if template not in TEMPLATE_CONFIGS:
        raise ValueError(
            f"Unsupported template: {template!r} (expected one of {SUPPORTED_TEMPLATES})"
        )
    if difficulty not in DIFFICULTY_SETTINGS:
        raise ValueError(f"Unsupported difficulty: {difficulty!r}")

    config = TEMPLATE_CONFIGS[template]
    settings = DIFFICULTY_SETTINGS[difficulty]
    rng = random.Random(seed)

    # 1. Suspects and culprit.
    suspect_count = rng.randint(*settings["suspects"])
    suspects = _make_suspects(rng, suspect_count)
    culprit = rng.choice(suspects)
    culprit_id = culprit["suspect_id"]
    culprit_name = culprit["name"]

    # 2. Timeline (crime event + optional tighter second event).
    scene = rng.choice(config["scenes"])
    subject = rng.choice(config["subjects"])
    timeline = _make_timeline(config, scene, subject, settings["tight_timeline"])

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
            add_clue(_culprit_clue(rng, config, scene, subject, culprit_name), [culprit_id])
        else:
            add_clue(_alibi_clue(rng, scene, suspect["name"]), [suspect["suspect_id"]])

    # 4. Misleading clues (red herrings aimed only at innocents).
    misleading_count = rng.randint(*settings["misleading"])
    for _ in range(misleading_count):
        innocent = rng.choice(innocents)
        add_clue(_misleading_clue(rng, scene, innocent["name"]), [innocent["suspect_id"]])

    # 5. Corroborating clues to reach the target clue count.
    target_clues = rng.randint(*settings["clues"])
    extra_needed = max(0, target_clues - len(clues))
    for _ in range(extra_needed):
        if rng.random() < 0.5:
            innocent = rng.choice(innocents)
            add_clue(_alibi_clue(rng, scene, innocent["name"]), [innocent["suspect_id"]])
        else:
            add_clue(_culprit_clue(rng, config, scene, subject, culprit_name), [culprit_id])

    return {
        "case_id": f"case_{template}_{seed if seed is not None else rng.randrange(1000, 10000)}",
        "title": config["title"](subject, scene),
        "suspects": suspects,
        "clues": clues,
        "timeline": timeline,
        "solution": {
            "culprit_id": culprit_id,
            "explanation": config["explanation"](culprit_name, scene, subject),
        },
    }
