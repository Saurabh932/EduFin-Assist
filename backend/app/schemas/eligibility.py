
from typing import Literal
from uuid import UUID

from pydantic import BaseModel


EligibilityStatus = Literal[
    "eligible",
    "not_eligible",
    "needs_review",
]


class RequirementEvaluation(BaseModel):
    requirement_id: UUID
    requirement_type: str
    status: EligibilityStatus
    message: str
    matched_record_id: UUID | None = None
    observed_score: str | None = None
    required_score: str | None = None


class RequirementGroupEvaluation(BaseModel):
    group_id: UUID
    group_name: str
    category: str
    status: EligibilityStatus
    requirements: list[RequirementEvaluation]


class CategoryEvaluation(BaseModel):
    category: str
    status: EligibilityStatus
    groups: list[RequirementGroupEvaluation]


class EligibilityResponse(BaseModel):
    student_id: UUID
    programme_id: UUID
    programme_name: str
    university_name: str
    status: EligibilityStatus
    categories: list[CategoryEvaluation]
    warnings: list[str]
    summary: str
