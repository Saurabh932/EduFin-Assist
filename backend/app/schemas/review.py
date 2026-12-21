from typing import Any

from pydantic import BaseModel, Field

from app.models.enums import ReviewDecision


class DocumentReviewRequest(BaseModel):
    decision: ReviewDecision

    reviewer_name: str = Field(
        min_length=2,
        max_length=150,
    )

    comments: str | None = None

    corrected_data: dict[str, Any] | None = None


class DocumentReviewResponse(BaseModel):
    id: str
    document_id: str
    decision: ReviewDecision
    reviewer_name: str
    comments: str | None
    corrected_data: dict[str, Any] | None