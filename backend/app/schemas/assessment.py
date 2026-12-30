import uuid
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Capability = Literal["university", "scholarship", "finance", "knowledge"]


class AssessmentCreateRequest(BaseModel):
    student_id: uuid.UUID
    capabilities: list[Capability] = Field(
        default_factory=lambda: ["university", "scholarship", "finance"],
        min_length=1,
    )
    request_notes: str | None = Field(default=None, max_length=2000)
    knowledge_question: str | None = Field(default=None, max_length=2000)
    loan_amount: Decimal | None = Field(default=None, gt=0)
    loan_currency: str | None = Field(default=None, min_length=3, max_length=3)
    loan_tenure_months: int | None = Field(default=None, gt=0, le=360)

    @model_validator(mode="after")
    def validate_loan_currency(self):
        if self.loan_amount is not None and not self.loan_currency:
            raise ValueError("loan_currency is required when loan_amount is provided.")
        if self.loan_currency:
            self.loan_currency = self.loan_currency.upper()
        return self


class AssessmentReviewRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    reviewer_name: str = Field(min_length=1, max_length=150)
    comments: str | None = Field(default=None, max_length=2000)


class WorkflowEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    node_name: str
    status: str
    message: str | None
    duration_ms: int | None
    created_at: datetime


class AssessmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    student_id: uuid.UUID
    status: str
    requested_capabilities: list[str]
    request_notes: str | None
    knowledge_question: str | None
    loan_amount: Decimal | None
    loan_currency: str | None
    loan_tenure_months: int | None
    results: dict
    warnings: list[str]
    errors: list[dict]
    requires_human_review: bool
    review_decision: str | None
    reviewer_name: str | None
    review_comments: str | None
    reviewed_at: datetime | None
    events: list[WorkflowEventResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
