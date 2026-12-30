
from typing import Literal
from uuid import UUID
from decimal import Decimal
from datetime import date

from pydantic import BaseModel


EligibilityStatus = Literal[
    "eligible",
    "not_eligible",
    "needs_review",
]


class ScholarshipRequirementEvaluation(BaseModel):
    requirement_id: UUID
    requirement_type: str
    status: EligibilityStatus
    message: str
    matched_record_id: UUID | None = None
    observed_score: str | None = None
    required_score: str | None = None


class ScholarshipRequirementGroupEvaluation(BaseModel):
    group_id: UUID
    group_name: str
    category: str
    status: EligibilityStatus
    requirements: list[ScholarshipRequirementEvaluation]


class ScholarshipCategoryEvaluation(BaseModel):
    category: str
    status: EligibilityStatus
    groups: list[ScholarshipRequirementGroupEvaluation]


class ScholarshipEligibilityResponse(BaseModel):
    student_id: UUID
    scholarship_id: UUID
    scholarship_name: str
    provider_name: str
    country: str | None
    study_level: str | None
    funding_type: str | None
    award_amount: Decimal | None
    award_currency: str | None
    application_deadline: date | None
    application_url: str | None

    status: EligibilityStatus
    categories: list[ScholarshipCategoryEvaluation]
    warnings: list[str]
    summary: str


class ScholarshipMatchListResponse(BaseModel):
    student_id: UUID
    total: int
    matches: list[ScholarshipEligibilityResponse]
