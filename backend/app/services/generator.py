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


def _make_suspects(rng, count, culprit_index, red_herring_indices, forensic_decoy_indices):
    """Build suspects with realistic profile traits (Screenshot 2 decoy ranges).

    - Culprit: motive 0.55-0.88, opportunity 0.62-0.92, access=True, alibi 0.32-0.62
    - Red-herring decoys: HIGHER motive (0.76-0.96) & opportunity (0.66-0.94),
      always has_access=True, and overlapping alibi_reliability (0.35-0.64) when
      eliminated by forensics so ML cannot trivially separate them from the culprit.
    """
    names = rng.sample(NAME_POOL, count)
    roles = rng.sample(ROLE_POOL, min(count, len(ROLE_POOL)))
    motives = rng.sample(MOTIVE_POOL, min(count, len(MOTIVE_POOL)))
    suspects = []

    for i, name in enumerate(names):
        is_culprit = i == culprit_index
        is_red_herring = i in red_herring_indices
        is_forensic_decoy = i in forensic_decoy_indices

        if is_culprit:
            motive_strength = round(rng.uniform(0.55, 0.88), 2)
            opportunity_score = round(rng.uniform(0.62, 0.92), 2)
            alibi_reliability = round(rng.uniform(0.32, 0.62), 2)
            has_access = True
            rel_close = round(rng.uniform(0.45, 0.90), 2)
        elif is_red_herring:
            motive_strength = round(rng.uniform(0.76, 0.96), 2)
            opportunity_score = round(rng.uniform(0.66, 0.94), 2)
            if is_forensic_decoy:
                alibi_reliability = round(rng.uniform(0.35, 0.64), 2)
            else:
                alibi_reliability = round(rng.uniform(0.55, 0.78), 2)
            has_access = True
            rel_close = round(rng.uniform(0.55, 0.95), 2)
        else:
            motive_strength = round(rng.uniform(0.16, 0.66), 2)
            opportunity_score = round(rng.uniform(0.18, 0.68), 2)
            alibi_reliability = round(rng.uniform(0.65, 0.95), 2)
            has_access = rng.random() < 0.50
            rel_close = round(rng.uniform(0.18, 0.78), 2)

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
    """Return a rich clue dict placing the culprit at the scene.

    Reliability score overlaps the primary decoy's 0.74-0.90 range so ML cannot
    separate culprits from verified red herrings on reliability alone.
    """
    builder, source, reliability, _base_score = rng.choice(config["culprit_clues"])
    return {
        "description": builder(culprit_name, scene, subject, CRIME_TIME_TEXT),
        "source": source,
        "reliability": reliability,
        "reliability_score": round(rng.uniform(0.72, 0.90), 2),
        "linked_event_ids": ["e1"],
        "type": "incriminating",
        "time": CRIME_TIME,
        "location": scene,
    }


def _forensic_exclusion_clue(rng, scene, name):
    """Forensic clue that deterministically rules out a high-motive decoy."""
    templates = [
        (
            f"Forensic trace analysis ruled out {name}'s footwear and fibers from the {scene} at {CRIME_TIME_TEXT}",
            "Forensic Lab Report",
        ),
        (
            f"Biometric dock telemetry proved {name}'s keycard stayed locked at the outer desk during the {CRIME_TIME_TEXT} {scene} window",
            "Access Control Log",
        ),
        (
            f"Cell-tower triangulation and medical brace logs excluded {name} from physically entering the {scene} at {CRIME_TIME_TEXT}",
            "Forensic Lab Report",
        ),
    ]
    desc, src = rng.choice(templates)
    return {
        "description": desc,
        "source": src,
        "reliability": "verified",
        "reliability_score": round(rng.uniform(0.88, 0.98), 2),
        "linked_event_ids": ["e1"],
        "type": "exclusion",
        "time": CRIME_TIME,
        "location": "remote",
    }


def _culprit_broken_alibi_clue(rng, scene, name):
    """Culprit's 'Broken Alibi' clue (`reliability == 'contradiction'`).

    Not a supporting clue and does NOT eliminate the culprit. Giving every
    culprit 1 non-supporting clue prevents ML from inferring innocence from
    (total_linked_clues - supporting_clue_count).
    """
    place = rng.choice([p for p in ALIBI_PLACES if p != scene])
    templates = [
        f"Broken Alibi: {name} claimed to be at the {place} at {CRIME_TIME_TEXT}, but CCTV shows the {place} was closed",
        f"Broken Alibi: {name} cited a receipt from the {place} at {CRIME_TIME_TEXT}, yet timestamps prove they left 30 minutes early",
        f"Broken Alibi: {name} swore they stayed at the {place} at {CRIME_TIME_TEXT}, contradicted by exit-gate logs",
    ]
    return {
        "description": rng.choice(templates),
        "source": "CCTV Timestamp",
        "reliability": "contradiction",
        "reliability_score": round(rng.uniform(0.84, 0.95), 2),
        "linked_event_ids": ["e1"],
        "type": "statement",
        "time": CRIME_TIME,
        "location": place,
    }


def _uncertain_rumor_clue(rng, scene, name):
    """Unverified background rumor feeding `uncertain_clue_count` without proving guilt."""
    templates = [
        f"An anonymous tip claimed someone resembling {name} lingered near the {scene} before dusk",
        f"Unverified chatter suggested {name} asked detailed questions about {scene} security shifts",
        f"A bystander thought they noticed {name} checking their watch near the {scene} entrance",
    ]
    return {
        "description": rng.choice(templates),
        "source": rng.choice(RED_HERRING_SOURCES),
        "reliability": "unverified",
        "reliability_score": round(rng.uniform(0.35, 0.56), 2),
        "linked_event_ids": [],
        "type": "statement",
        "time": None,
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


def _misleading_clue(rng, scene, name, target_event_ids, verified_fact=False):
    """Return a believable red-herring clue.

    When `verified_fact=True` (used for the first two clues on the primary decoy),
    emits a verified supporting fact with reliability 0.74-0.90 (Screenshot 2).
    """
    verified_templates = [
        (f"{name}'s keycard was logged near the {scene} corridor at 8:15pm", "20:15", scene, "incriminating", "Access Control Log"),
        (f"{name} was photographed inspecting the {scene} lock casing earlier that evening", "20:00", scene, "incriminating", "Security CCTV Log"),
        (f"Financial audit shows {name} faced urgent debts tied directly to the {scene}", None, scene, "motive", "Verified Witness Report"),
        (f"{name} argued bitterly about access to the {scene} hours before the incident", "19:30", scene, "motive", "Corridor Security Report"),
    ]
    noisy_templates = [
        (f"{name} was seen near the {scene} at 8pm", "20:00", scene, "red_herring", "supported", 0.80),
        (f"{name} bought dark gloves the day before", None, None, "red_herring", "unverified", 0.44),
        (f"{name} was rumored to be outside the {scene} at {CRIME_TIME_TEXT}", CRIME_TIME, scene, "red_herring", "unverified", 0.42),
    ]

    if verified_fact:
        desc, clue_time, loc, ctype, src = rng.choice(verified_templates)
        return {
            "description": desc,
            "source": src,
            "reliability": "verified",
            "reliability_score": round(rng.uniform(0.74, 0.90), 2),
            "linked_event_ids": list(target_event_ids),
            "type": ctype,
            "time": clue_time,
            "location": loc,
        }

    desc, clue_time, loc, ctype, reliability, base_score = rng.choice(noisy_templates)
    return {
        "description": desc,
        "source": rng.choice(RED_HERRING_SOURCES if reliability == "unverified" else ALIBI_SOURCES),
        "reliability": reliability,
        "reliability_score": round(max(0.25, min(0.90, base_score + rng.uniform(-0.06, 0.06))), 2),
        "linked_event_ids": list(target_event_ids) if clue_time == CRIME_TIME else [],
        "type": ctype,
        "time": clue_time,
        "location": loc,
    }


def generate_case(template="theft", difficulty="easy", seed=None):
    """Generate a solvable case with rich metadata and realistic red-herring decoys."""
    if template not in TEMPLATE_CONFIGS:
        raise ValueError(
            f"Unsupported template: {template!r} (expected one of {SUPPORTED_TEMPLATES})"
        )
    if difficulty not in DIFFICULTY_SETTINGS:
        raise ValueError(f"Unsupported difficulty: {difficulty!r}")

    config = TEMPLATE_CONFIGS[template]
    settings = DIFFICULTY_SETTINGS[difficulty]
    rng = random.Random(seed)

    # 1. Suspects, culprit, and one primary forensic-eliminated red-herring decoy.
    # Having 1 primary decoy (on 60% easy / 85% medium / 100% hard) keeps the
    # dataset's motive/opportunity/supporting-clue correlations genuinely positive
    # for culprits while ensuring the decoy frequently outscores the culprit!
    suspect_count = rng.randint(*settings["suspects"])
    culprit_index = rng.randrange(suspect_count)
    innocent_indices = [i for i in range(suspect_count) if i != culprit_index]
    rng.shuffle(innocent_indices)

    decoy_prob = {"easy": 0.35, "medium": 0.60, "hard": 0.80}[difficulty]
    has_primary_decoy = rng.random() < decoy_prob
    primary_decoy_index = innocent_indices[0] if has_primary_decoy else None
    red_herring_indices = {primary_decoy_index} if primary_decoy_index is not None else set()
    forensic_decoy_indices = set(red_herring_indices)

    suspects = _make_suspects(
        rng,
        suspect_count,
        culprit_index=culprit_index,
        red_herring_indices=red_herring_indices,
        forensic_decoy_indices=forensic_decoy_indices,
    )
    culprit = suspects[culprit_index]
    culprit_id = culprit["suspect_id"]
    culprit_name = culprit["name"]
    primary_decoy = suspects[primary_decoy_index] if primary_decoy_index is not None else None
    innocents = [suspects[i] for i in innocent_indices]

    # 2. Timeline.
    scene = rng.choice(config["scenes"])
    subject = rng.choice(config["subjects"])
    timeline = _make_timeline(config, scene, subject, settings["tight_timeline"])
    event_ids = [ev["event_id"] for ev in timeline]

    # 3. Collect clues in two buckets:
    #    - `surface_clues`: red herrings, culprit supporting evidence, culprit's
    #      broken alibi, and uncertain tips (appear earlier in the case file)
    #    - `exclusion_clues`: hard forensic & alibi exclusions (appear later so
    #      Best-First/A* MinHeap clue pruning clearly beats raw-order DFS/BFS)
    surface_clues = []
    exclusion_clues = []

    def add_surface(clue_dict, linked_ids):
        item = dict(clue_dict)
        item["linked_suspect_ids"] = list(linked_ids)
        surface_clues.append(item)

    def add_exclusion(clue_dict, linked_ids):
        item = dict(clue_dict)
        item["linked_suspect_ids"] = list(linked_ids)
        exclusion_clues.append(item)

    # 3a. Culprit's Broken Alibi (`contradiction`) + 1-3 supporting clues.
    # Keeping culprits' average supporting_clue_count slightly higher than
    # regular innocents ensures the linear model learns genuine positive weights
    # for supporting clues, motive, and opportunity — so high-motive decoys
    # truly fool the ranker instead of being inverted!
    add_surface(_culprit_broken_alibi_clue(rng, scene, culprit_name), [culprit_id])
    culprit_support_count = (
        rng.choice([1, 2]) if difficulty == "easy" else rng.choice([1, 2, 2, 3])
    )
    for _ in range(culprit_support_count):
        add_surface(_culprit_clue(rng, config, scene, subject, culprit_name), [culprit_id])

    # 3b. Hard exclusion clue for every innocent (forensic for primary decoy, alibi for rest).
    for idx in innocent_indices:
        innocent = suspects[idx]
        if idx in forensic_decoy_indices:
            add_exclusion(_forensic_exclusion_clue(rng, scene, innocent["name"]), [innocent["suspect_id"]])
        else:
            add_exclusion(_alibi_clue(rng, scene, innocent["name"], is_verified=True), [innocent["suspect_id"]])

    # 3c. Misleading supporting clues: concentrate the FIRST TWO on the primary decoy
    # as verified facts (0.74-0.90) to inflate supporting_clue_count & avg_supporting_reliability.
    if primary_decoy is not None:
        misleading_count = (
            max(2, rng.randint(*settings["misleading"]))
            if difficulty != "easy"
            else rng.randint(1, 2)
        )
        for m_idx in range(misleading_count):
            if m_idx < 2 or (difficulty == "hard" and m_idx == 2):
                add_surface(
                    _misleading_clue(rng, scene, primary_decoy["name"], event_ids[:1], verified_fact=True),
                    [primary_decoy["suspect_id"]],
                )
            else:
                other = rng.choice(innocents)
                add_surface(
                    _misleading_clue(rng, scene, other["name"], event_ids[:1], verified_fact=False),
                    [other["suspect_id"]],
                )

    # 3d. Fill remaining clue slots to reach difficulty target with a mix of
    # weak circumstantial rumors on innocents (so regular innocents also appear
    # in supporting clues with lower motive/reliability) and uncertain tips.
    target_clues = rng.randint(*settings["clues"])
    extra_needed = max(0, target_clues - (len(surface_clues) + len(exclusion_clues)))
    non_decoy_innocents = [s for s in innocents if primary_decoy is None or s["suspect_id"] != primary_decoy["suspect_id"]]
    for e_idx in range(extra_needed):
        if non_decoy_innocents and rng.random() < 0.55:
            picked = rng.choice(non_decoy_innocents)
            add_surface(
                _misleading_clue(rng, scene, picked["name"], event_ids[:1], verified_fact=False),
                [picked["suspect_id"]],
            )
        else:
            picked = rng.choice(suspects)
            add_surface(_uncertain_rumor_clue(rng, scene, picked["name"]), [picked["suspect_id"]])

    # 4. Shuffle within surface and exclusion buckets so red herrings lead into
    # forensic breakthroughs and MinHeap pruning cuts states explored significantly.
    rng.shuffle(surface_clues)
    rng.shuffle(exclusion_clues)
    raw_clues = surface_clues + exclusion_clues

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
