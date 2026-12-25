"""Validated public API request models."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CreateLearnerRequest(StrictModel):
    display_name: str = Field(min_length=1, max_length=80)
    is_synthetic: Literal[True] = True
    target_concept_id: str = Field(min_length=1, max_length=80)


class CreateAssessmentRequest(StrictModel):
    kind: Literal["diagnostic", "follow_up"]


class SubmittedAnswer(StrictModel):
    question_id: str = Field(min_length=1, max_length=80)
    answer: str = Field(default="", max_length=500)


class SubmitAssessmentRequest(StrictModel):
    answers: list[SubmittedAnswer] = Field(default_factory=list, max_length=32)


class PathActivityOverride(StrictModel):
    concept_id: str = Field(min_length=1, max_length=80)
    practice_question_ids: list[str] = Field(default_factory=list, max_length=8)


class PathReviewRequest(StrictModel):
    decision: Literal["accept", "edit", "dismiss"]
    note: str = Field(default="", max_length=500)
    activity_overrides: list[PathActivityOverride] = Field(default_factory=list, max_length=8)


class InterventionReviewRequest(StrictModel):
    decision: Literal["accept", "dismiss"]
    note: str = Field(default="", max_length=500)


class TutorRequest(StrictModel):
    learner_id: str = Field(min_length=1, max_length=80)
    concept_id: str = Field(min_length=1, max_length=80)
    question: str = Field(min_length=1, max_length=1000)
    mode: Literal["explain", "hint", "example"] = "explain"
