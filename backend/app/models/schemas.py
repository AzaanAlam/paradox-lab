"""Pydantic schemas for Paradox Lab cases.

Every field name here matches shared/example_case.json exactly, so a raw
JSON case can be loaded straight into `Case` without any renaming.

PublicCase is the same as Case but without the `solution` field, so solution
data can never leak through public API responses.
"""

from pydantic import BaseModel


class Suspect(BaseModel):
    """A single suspect in the case."""

    suspect_id: str
    name: str


class Clue(BaseModel):
    """A clue that may link one or more suspects to the crime."""

    clue_id: str
    description: str
    linked_suspect_ids: list[str]


class TimelineEvent(BaseModel):
    """One event on the case timeline (when/where the crime happened)."""

    event_id: str
    time: str
    description: str
    location: str


class Solution(BaseModel):
    """The actual answer to the case (must never be exposed publicly)."""

    culprit_id: str


class Case(BaseModel):
    """A full case as stored in shared/example_case.json, including solution."""

    case_id: str
    title: str
    suspects: list[Suspect]
    clues: list[Clue]
    timeline: list[TimelineEvent]
    solution: Solution


class PublicCase(BaseModel):
    """A case with the solution stripped out for public API responses."""

    case_id: str
    title: str
    suspects: list[Suspect]
    clues: list[Clue]
    timeline: list[TimelineEvent]


def to_public_case(case: Case) -> PublicCase:
    """Convert a full Case into a PublicCase, dropping the solution field."""
    return PublicCase(
        case_id=case.case_id,
        title=case.title,
        suspects=case.suspects,
        clues=case.clues,
        timeline=case.timeline,
    )
