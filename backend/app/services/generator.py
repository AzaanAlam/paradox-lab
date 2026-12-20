"""Procedural case generator for Paradox Lab.

Supports three templates:
- `theft`
- `missing_person`
- `murder`

Produces rich case dicts compatible with `shared/example_case.json` plus full
metadata (`source`, `reliability`, `reliability_score`, `linked_event_ids`,
`type`, `time`, `location`) and suspect profiles for honest ML ranking.

Includes red-herring innocents (high motive + circumstantial/unverified clues
plus a verified alibi) so the ML ranker and Logic Solver can genuinely
disagree, and shuffled clue ordering so DFS, BFS, Best-First, and A* exhibit
real search differences.
"""

import random

# ---------------------------------------------------------------------------
# Difficulty settings. "suspects"/"clues" are inclusive ranges; "misleading"
# is the range of red-herring clues. "tight_timeline" adds a second timeline
# event at the same scene so the timeline feels busier.
# ---------------------------------------------------------------------------
DIFFICULTY_SETTINGS = {
    "easy": {
        "suspects": (3, 4),
        "clues": (6, 8),
        "misleading": (1, 1),
        "tight_timeline": False,
        "red_herring_strength": 0.35,
    },
    "medium": {
        "suspects": (5, 5),
        "clues": (10, 12),
        "misleading": (2, 3),
        "tight_timeline": False,
        "red_herring_strength": 0.55,
    },
    "hard": {
        "suspects": (6, 8),
        "clues": (14, 17),
        "misleading": (3, 5),
        "tight_timeline": True,
        "red_herring_strength": 0.78,
    },
}

TEMPLATE_CONFIGS = {
    "theft": {
        "subjects": ["diamond", "painting", "watch", "necklace", "artifact", "gem"],
        "scenes": ["museum", "gallery", "vault", "bank", "estate", "jewelry store"],
        "title": lambda subject, _scene: f"The Missing {subject.capitalize()}",
        "event": lambda subject: f"{subject.capitalize()} stolen",
        "followup": "Alarm triggered",
        "culprit_clues": [
            (
                lambda name, scene, _subject, t: f"{name} was seen at the {scene} at {t}",
                "Security CCTV Log",
                "verified",
                0.94,
            ),
            (
                lambda name, scene, _subject, _t: f"{name}'s fingerprints were found at the {scene}",
                "Forensic Lab Report",
                "supported",
                0.88,
            ),
            (
                lambda name, scene, _subject, t: f"{name}'s keycard opened the {scene} door at {t}",
                "Access Control Log",
                "verified",
                0.96,
            ),
        ],
        "explanation": lambda name, scene, subject: (
            f"{name} lacked a valid alibi and verified evidence tied them to the {scene} "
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
            (
                lambda name, scene, subject, t: f"{name} was seen meeting the {subject} at the {scene} at {t}",
                "Platform CCTV Footage",
                "verified",
                0.93,
            ),
            (
                lambda name, scene, subject, _t: f"{name} dropped the {subject}'s pass at the {scene}",
                "Evidence Locker Inventory",
                "supported",
                0.87,
            ),
            (
                lambda name, scene, subject, t: f"{name}'s phone pinged beside the {subject}'s at the {scene} at {t}",
                "Cell Tower Record",
                "verified",
                0.95,
            ),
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
            (
                lambda name, scene, _subject, t: f"{name} was seen fleeing the {scene} at {t}",
                "Corridor CCTV Camera",
                "verified",
                0.95,
            ),
            (
                lambda name, scene, _subject, _t: f"{name}'s weapon was found at the {scene}",
                "Crime Scene Forensics",
                "verified",
                0.92,
            ),
            (
                lambda name, scene, _subject, t: f"{name}'s watch stopped inside the {scene} at {t}",
                "Physical Evidence Log",
                "supported",
                0.89,
            ),
        ],
        "explanation": lambda name, scene, subject: (
            f"Every innocent suspect was cleared by verified alibis, leaving {name} tied to the "
            f"{subject}'s murder at the {scene}."
        ),
    },
}

SUPPORTED_TEMPLATES = tuple(TEMPLATE_CONFIGS.keys())

ALIBI_PLACES = [
    "cafe", "gym", "library", "restaurant", "theater", "park", "office",
    "airport", "hospital", "stadium",
]
ALIBI_SOURCES = [
    "CCTV Timestamp",
    "Card Payment Receipt",
    "Encrypted Call Log",
    "Badge Check-in Record",
    "Verified Witness Report",
]
RED_HERRING_SOURCES = [
    "Anonymous Tip",
    "Unverified Bystander Claim",
    "Overheard Rumor",
    "Partial Camera Frame",
    "Old Social Media Post",
]
ROLE_POOL = [
    "Curator Assistant",
    "Security Lead",
    "Financial Advisor",
    "Private Collector",
    "Night Archivist",
    "Estate Manager",
    "Press Liaison",
    "Former Partner",
]
MOTIVE_POOL = [
    "Unpaid debt settlement",
    "Blocked promotion",
    "Bitter inheritance dispute",
    "Threatened exposure of forgery",
    "Revoked contract",
    "Personal vendetta",
    "Missing ledger records",
    "Insurance payout pressure",
]
RELATIONSHIP_POOL = [
    "Close confidant",
    "Business rival",
    "Keyholder",
    "Direct colleague",
    "Estranged relative",
    "Outside contractor",
]
NAME_POOL = [
    "Alice", "Bob", "Carol", "Dave", "Eve", "Frank", "Grace", "Hank",
    "Iris", "Jack", "Kelly", "Leo",
]

CRIME_TIME = "21:00"
CRIME_TIME_TEXT = "9pm"


def _make_suspects(rng, count, culprit_index, red_herring_index, rh_strength):
    """Build suspects with realistic profile traits for ML & UI."""
    names = rng.sample(NAME_POOL, count)
    roles = rng.sample(ROLE_POOL, min(count, len(ROLE_POOL)))
    motives = rng.sample(MOTIVE_POOL, min(count, len(MOTIVE_POOL)))
    suspects = []

    for i, name in enumerate(names):
        is_culprit = i == culprit_index
        is_red_herring = i == red_herring_index

        if is_culprit:
            motive_strength = round(rng.uniform(0.42, 0.92), 2)
            opportunity_score = round(rng.uniform(0.48, 0.94), 2)
            # Culprits can have moderately convincing claims until rules check the timeline.
            alibi_reliability = round(rng.uniform(0.18, 0.62), 2)
            has_access = rng.random() < 0.80
            rel_close = round(rng.uniform(0.35, 0.90), 2)
        elif is_red_herring:
            # Red herring looks genuinely suspicious statistically (drives honest ML errors
            # and real ML-vs-Logic disagreement!).
            motive_strength = round(min(0.99, rng.uniform(0.68, 0.98) * max(0.85, rh_strength + 0.25)), 2)
            opportunity_score = round(rng.uniform(0.64, 0.98), 2)
            alibi_reliability = round(rng.uniform(0.20, 0.58), 2)
            has_access = True
            rel_close = round(rng.uniform(0.62, 0.96), 2)
        else:
            motive_strength = round(rng.uniform(0.18, 0.78), 2)
            opportunity_score = round(rng.uniform(0.20, 0.74), 2)
            alibi_reliability = round(rng.uniform(0.42, 0.95), 2)
            has_access = rng.random() < 0.52
            rel_close = round(rng.uniform(0.22, 0.82), 2)

        suspects.append(
            {
                "suspect_id": f"s{i + 1}",
                "name": name,
                "role": roles[i % len(roles)],
                "motive": motives[i % len(motives)],
                "relationship": rng.choice(RELATIONSHIP_POOL),
                "motive_strength": motive_strength,
                "opportunity_score": opportunity_score,
                "relationship_closeness": rel_close,
                "has_access": has_access,
                "alibi_reliability": alibi_reliability,
            }
        )

    return suspects


def _make_timeline(config, scene, subject, tight):
    """Build the crime timeline."""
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
    """Return a rich clue dict tuple placing the culprit at the scene."""
    builder, source, reliability, rel_score = rng.choice(config["culprit_clues"])
    return {
        "description": builder(culprit_name, scene, subject, CRIME_TIME_TEXT),
        "source": source,
        "reliability": reliability,
        "reliability_score": round(min(0.99, max(0.75, rel_score + rng.uniform(-0.04, 0.03))), 2),
        "linked_event_ids": ["e1"],
        "type": "incriminating",
        "time": CRIME_TIME,
        "location": scene,
    }


def _alibi_clue(rng, scene, name, is_verified=True):
    """Return an alibi clue dict placing an innocent away from the scene at crime time."""
    place = rng.choice([p for p in ALIBI_PLACES if p != scene])
    templates = [
        (f"{name} was at the {place} at {CRIME_TIME_TEXT}", place),
        (f"{name} was on a video call at {CRIME_TIME_TEXT}", "remote"),
        (f"{name} checked in at the {place} at {CRIME_TIME_TEXT}", place),
    ]
    desc, loc = rng.choice(templates)
    source = rng.choice(ALIBI_SOURCES)
    if is_verified:
        reliability = rng.choice(["verified", "contradiction"])
        rel_score = round(rng.uniform(0.84, 0.98), 2)
    else:
        reliability = "unverified"
        rel_score = round(rng.uniform(0.32, 0.56), 2)

    return {
        "description": desc,
        "source": source,
        "reliability": reliability,
        "reliability_score": rel_score,
        "linked_event_ids": ["e1"],
        "type": "alibi",
        "time": CRIME_TIME,
        "location": loc,
    }


def _culprit_weak_claim(rng, scene, name):
    """A culprit's weak/earlier statement (does NOT rule them out at 9pm)."""
    place = rng.choice([p for p in ALIBI_PLACES if p != scene])
    templates = [
        (f"{name} was at the {place} at 8pm", "20:00", place, "supported", round(rng.uniform(0.68, 0.85), 2)),
        (f"{name} claims they were on a phone call at {CRIME_TIME_TEXT}", CRIME_TIME, "remote", "unverified", round(rng.uniform(0.32, 0.54), 2)),
        (f"{name} was at the {place} at 8:30pm", "20:30", place, "supported", round(rng.uniform(0.70, 0.86), 2)),
    ]
    desc, clue_time, loc, rel, rel_score = rng.choice(templates)
    return {
        "description": desc,
        "source": rng.choice(RED_HERRING_SOURCES if rel == "unverified" else ALIBI_SOURCES),
        "reliability": rel,
        "reliability_score": rel_score,
        "linked_event_ids": ["e1"] if clue_time == CRIME_TIME else [],
        "type": "alibi" if rel == "unverified" else "statement",
        "time": clue_time,
        "location": loc,
    }


def _misleading_clue(rng, scene, name, target_event_ids):
    """Return a believable red-herring clue (some supported earlier facts, some rumors)."""
    templates = [
        (f"{name} was seen near the {scene} at 8pm", "20:00", scene, "red_herring", "supported", 0.82),
        (f"{name} bought dark gloves the day before", None, None, "red_herring", "unverified", 0.44),
        (f"{name} argued loudly about the {scene} earlier that week", None, scene, "motive", "supported", 0.84),
        (f"{name} was rumored to be outside the {scene} at {CRIME_TIME_TEXT}", CRIME_TIME, scene, "red_herring", "unverified", 0.41),
        (f"{name}'s keycard was logged near the {scene} at 6pm", "18:00", scene, "incriminating", "verified", 0.90),
    ]
    desc, clue_time, loc, ctype, reliability, base_score = rng.choice(templates)
    return {
        "description": desc,
        "source": rng.choice(RED_HERRING_SOURCES if reliability == "unverified" else ALIBI_SOURCES),
        "reliability": reliability,
        "reliability_score": round(max(0.25, min(0.96, base_score + rng.uniform(-0.08, 0.06))), 2),
        "linked_event_ids": list(target_event_ids) if clue_time == CRIME_TIME else [],
        "type": ctype,
        "time": clue_time,
        "location": loc,
    }


def generate_case(template="theft", difficulty="easy", seed=None):
    """Generate a solvable case with rich metadata and realistic red herrings."""
    if template not in TEMPLATE_CONFIGS:
        raise ValueError(
            f"Unsupported template: {template!r} (expected one of {SUPPORTED_TEMPLATES})"
        )
    if difficulty not in DIFFICULTY_SETTINGS:
        raise ValueError(f"Unsupported difficulty: {difficulty!r}")

    config = TEMPLATE_CONFIGS[template]
    settings = DIFFICULTY_SETTINGS[difficulty]
    rng = random.Random(seed)

    # 1. Suspects, culprit, and one dedicated red-herring innocent.
    suspect_count = rng.randint(*settings["suspects"])
    culprit_index = rng.randrange(suspect_count)
    innocent_indices = [i for i in range(suspect_count) if i != culprit_index]
    red_herring_index = rng.choice(innocent_indices)

    suspects = _make_suspects(
        rng,
        suspect_count,
        culprit_index=culprit_index,
        red_herring_index=red_herring_index,
        rh_strength=settings["red_herring_strength"],
    )
    culprit = suspects[culprit_index]
    culprit_id = culprit["suspect_id"]
    culprit_name = culprit["name"]
    red_herring = suspects[red_herring_index]

    # 2. Timeline.
    scene = rng.choice(config["scenes"])
    subject = rng.choice(config["subjects"])
    timeline = _make_timeline(config, scene, subject, settings["tight_timeline"])
    event_ids = [ev["event_id"] for ev in timeline]

    # 3. Collect clues with full metadata.
    raw_clues = []

    def queue_clue(clue_dict, linked_ids):
        item = dict(clue_dict)
        item["linked_suspect_ids"] = list(linked_ids)
        raw_clues.append(item)

    innocents = [s for s in suspects if s["suspect_id"] != culprit_id]

    for suspect in suspects:
        if suspect["suspect_id"] == culprit_id:
            queue_clue(_culprit_clue(rng, config, scene, subject, culprit_name), [culprit_id])
            # Give the culprit a realistic weak/earlier alibi statement in ~60% of cases
            # so ML can't trivially use (total_linked - supporting_count) == 0 as a shortcut.
            if rng.random() < 0.65:
                queue_clue(_culprit_weak_claim(rng, scene, culprit_name), [culprit_id])
        else:
            queue_clue(_alibi_clue(rng, scene, suspect["name"], is_verified=True), [suspect["suspect_id"]])

    # 4. Misleading red-herring clues (heavily clustered on the red herring).
    misleading_count = rng.randint(*settings["misleading"])
    for i in range(misleading_count):
        target = red_herring if (i == 0 or rng.random() < 0.65) else rng.choice(innocents)
        queue_clue(_misleading_clue(rng, scene, target["name"], event_ids[:1]), [target["suspect_id"]])

    # 5. Extra corroborating / noisy clues to reach target clue count.
    target_clues = rng.randint(*settings["clues"])
    extra_needed = max(0, target_clues - len(raw_clues))
    for _ in range(extra_needed):
        roll = rng.random()
        if roll < 0.42:
            innocent = rng.choice(innocents)
            queue_clue(_alibi_clue(rng, scene, innocent["name"], is_verified=True), [innocent["suspect_id"]])
        elif roll < 0.78:
            queue_clue(_culprit_clue(rng, config, scene, subject, culprit_name), [culprit_id])
        else:
            # Noisy unverified rumor pointing at the red herring (makes ML realistically imperfect).
            queue_clue(_misleading_clue(rng, scene, red_herring["name"], event_ids[:1]), [red_herring["suspect_id"]])

    # 6. Shuffle clues so DFS, BFS, Best-First, and A* see varied pruning depths.
    rng.shuffle(raw_clues)
    clues = []
    for idx, item in enumerate(raw_clues, start=1):
        clues.append(
            {
                "clue_id": f"c{idx}",
                "description": item["description"],
                "linked_suspect_ids": item["linked_suspect_ids"],
                "source": item.get("source"),
                "reliability": item.get("reliability"),
                "reliability_score": item.get("reliability_score"),
                "linked_event_ids": item.get("linked_event_ids", []),
                "type": item.get("type"),
                "time": item.get("time"),
                "location": item.get("location"),
            }
        )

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


def build_showcase_disagree_case():
    """A curated case where ML ranks the red-herring #1, while Logic rejects them."""
    return {
        "case_id": "case_showcase_disagree",
        "title": "The Midnight Ledger",
        "suspects": [
            {
                "suspect_id": "s1",
                "name": "Eve",
                "role": "Chief Accountant",
                "motive": "Caught falsifying quarterly audits",
                "relationship": "Business rival",
                "motive_strength": 0.96,
                "opportunity_score": 0.95,
                "relationship_closeness": 0.92,
                "has_access": True,
                "alibi_reliability": 0.22,
            },
            {
                "suspect_id": "s2",
                "name": "Frank",
                "role": "Night Guard",
                "motive": "Delayed overtime payout",
                "relationship": "Keyholder",
                "motive_strength": 0.34,
                "opportunity_score": 0.48,
                "relationship_closeness": 0.35,
                "has_access": True,
                "alibi_reliability": 0.68,
            },
            {
                "suspect_id": "s3",
                "name": "Grace",
                "role": "Archivist",
                "motive": "Department budget cut",
                "relationship": "Direct colleague",
                "motive_strength": 0.51,
                "opportunity_score": 0.32,
                "relationship_closeness": 0.48,
                "has_access": False,
                "alibi_reliability": 0.94,
            },
            {
                "suspect_id": "s4",
                "name": "Hank",
                "role": "IT Consultant",
                "motive": "Contract not renewed",
                "relationship": "Outside contractor",
                "motive_strength": 0.47,
                "opportunity_score": 0.29,
                "relationship_closeness": 0.30,
                "has_access": False,
                "alibi_reliability": 0.91,
            },
        ],
        "clues": [
            {
                "clue_id": "c1",
                "description": "Eve argued bitterly outside the study at 8pm",
                "linked_suspect_ids": ["s1"],
                "source": "Corridor Security Report",
                "reliability": "supported",
                "reliability_score": 0.88,
                "linked_event_ids": ["e1"],
                "type": "motive",
                "time": "20:00",
                "location": "study",
            },
            {
                "clue_id": "c2",
                "description": "Eve's cufflink was recovered near the study desk",
                "linked_suspect_ids": ["s1"],
                "source": "Physical Evidence Log",
                "reliability": "verified",
                "reliability_score": 0.92,
                "linked_event_ids": ["e1"],
                "type": "incriminating",
                "time": "19:45",
                "location": "study",
            },
            {
                "clue_id": "c3",
                "description": "Eve sent a threatening draft email regarding the study ledger",
                "linked_suspect_ids": ["s1"],
                "source": "Deleted Mail Cache",
                "reliability": "verified",
                "reliability_score": 0.91,
                "linked_event_ids": ["e1"],
                "type": "incriminating",
                "time": None,
                "location": "study",
            },
            {
                "clue_id": "c4",
                "description": "Eve's badge was logged near the study entrance earlier that day",
                "linked_suspect_ids": ["s1"],
                "source": "Access Control Log",
                "reliability": "verified",
                "reliability_score": 0.94,
                "linked_event_ids": ["e1"],
                "type": "incriminating",
                "time": "17:00",
                "location": "study",
            },
            {
                "clue_id": "c5",
                "description": "Grace was on a video call at 9pm",
                "linked_suspect_ids": ["s3"],
                "source": "Encrypted Call Log",
                "reliability": "verified",
                "reliability_score": 0.96,
                "linked_event_ids": ["e1"],
                "type": "alibi",
                "time": "21:00",
                "location": "remote",
            },
            {
                "clue_id": "c6",
                "description": "Hank was at the library at 9pm",
                "linked_suspect_ids": ["s4"],
                "source": "Library Badge Check-in",
                "reliability": "verified",
                "reliability_score": 0.95,
                "linked_event_ids": ["e1"],
                "type": "alibi",
                "time": "21:00",
                "location": "library",
            },
            {
                "clue_id": "c7",
                "description": "Eve was at the airport at 9pm",
                "linked_suspect_ids": ["s1"],
                "source": "Airline Boarding Scan & CCTV",
                "reliability": "contradiction",
                "reliability_score": 0.99,
                "linked_event_ids": ["e1"],
                "type": "alibi",
                "time": "21:00",
                "location": "airport",
            },
            {
                "clue_id": "c8",
                "description": "Frank's fingerprints were found at the study",
                "linked_suspect_ids": ["s2"],
                "source": "Crime Scene Forensics",
                "reliability": "verified",
                "reliability_score": 0.93,
                "linked_event_ids": ["e1"],
                "type": "incriminating",
                "time": "21:00",
                "location": "study",
            },
            {
                "clue_id": "c9",
                "description": "Frank claims he stepped outside to the park at 8:30pm",
                "linked_suspect_ids": ["s2"],
                "source": "Unverified Self-Report",
                "reliability": "unverified",
                "reliability_score": 0.36,
                "linked_event_ids": [],
                "type": "alibi",
                "time": "20:30",
                "location": "park",
            },
        ],
        "timeline": [
            {
                "event_id": "e1",
                "time": "21:00",
                "description": "Director found dead",
                "location": "study",
            },
            {
                "event_id": "e2",
                "time": "21:05",
                "description": "Study alarm disconnected",
                "location": "study",
            },
        ],
        "solution": {
            "culprit_id": "s2",
            "explanation": (
                "Eve drew heavy suspicion from circumstantial clues and motive, but her verified "
                "airport boarding scan at 9pm makes her logically impossible. Frank is the sole survivor."
            ),
        },
    }


def build_showcase_ambiguous_case():
    """A curated ambiguous case where 2 suspects survive every verified clue."""
    return {
        "case_id": "case_showcase_ambiguous",
        "title": "The Two-Key Vault",
        "suspects": [
            {
                "suspect_id": "s1",
                "name": "Iris",
                "role": "Vault Technician",
                "motive": "Access dispute over overtime logs",
                "relationship": "Keyholder",
                "motive_strength": 0.65,
                "opportunity_score": 0.84,
                "relationship_closeness": 0.58,
                "has_access": True,
                "alibi_reliability": 0.30,
            },
            {
                "suspect_id": "s2",
                "name": "Jack",
                "role": "Branch Auditor",
                "motive": "Missing commission bonus",
                "relationship": "Direct colleague",
                "motive_strength": 0.72,
                "opportunity_score": 0.80,
                "relationship_closeness": 0.61,
                "has_access": True,
                "alibi_reliability": 0.25,
            },
            {
                "suspect_id": "s3",
                "name": "Kelly",
                "role": "Reception Lead",
                "motive": "Shift reassignment conflict",
                "relationship": "Colleague",
                "motive_strength": 0.40,
                "opportunity_score": 0.22,
                "relationship_closeness": 0.45,
                "has_access": False,
                "alibi_reliability": 0.96,
            },
        ],
        "clues": [
            {
                "clue_id": "c1",
                "description": "Kelly was at the hospital at 9pm",
                "linked_suspect_ids": ["s3"],
                "source": "Hospital Visitor Sign-In",
                "reliability": "verified",
                "reliability_score": 0.98,
                "linked_event_ids": ["e1"],
                "type": "alibi",
                "time": "21:00",
                "location": "hospital",
            },
            {
                "clue_id": "c2",
                "description": "Iris's badge opened the vault outer door at 9pm",
                "linked_suspect_ids": ["s1"],
                "source": "Vault Access Log",
                "reliability": "verified",
                "reliability_score": 0.94,
                "linked_event_ids": ["e1"],
                "type": "incriminating",
                "time": "21:00",
                "location": "vault",
            },
            {
                "clue_id": "c3",
                "description": "Jack was seen entering the vault corridor at 9pm",
                "linked_suspect_ids": ["s2"],
                "source": "Corridor CCTV",
                "reliability": "supported",
                "reliability_score": 0.88,
                "linked_event_ids": ["e1"],
                "type": "incriminating",
                "time": "21:00",
                "location": "vault",
            },
            {
                "clue_id": "c4",
                "description": "An unverified rumor claims Iris left early at 8:55pm",
                "linked_suspect_ids": ["s1"],
                "source": "Anonymous Tip",
                "reliability": "unresolved",
                "reliability_score": 0.35,
                "linked_event_ids": ["e1"],
                "type": "red_herring",
                "time": "20:55",
                "location": "lobby",
            },
        ],
        "timeline": [
            {
                "event_id": "e1",
                "time": "21:00",
                "description": "Vault bearer bonds stolen",
                "location": "vault",
            }
        ],
        "solution": {
            "culprit_id": "s1",
            "explanation": (
                "Only Kelly is cleared by a verified alibi; both Iris and Jack remain consistent "
                "with all verified evidence, demonstrating an ambiguous search result."
            ),
        },
    }
