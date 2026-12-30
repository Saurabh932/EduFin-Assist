import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.models.assessment import Assessment
from app.schemas.assessment import (
    AssessmentCreateRequest,
    AssessmentResponse,
    AssessmentReviewRequest,
)
from app.services.assessment_workflow import run_student_assessment

assessments_router = APIRouter(prefix="/assessments", tags=["Assessments"])


@assessments_router.post(
    "",
    response_model=AssessmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_assessment(
    payload: AssessmentCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    assessment, error = await run_student_assessment(
        db=db,
        student_id=payload.student_id,
        capabilities=list(payload.capabilities),
        request_notes=payload.request_notes,
        knowledge_question=payload.knowledge_question,
        loan_amount=payload.loan_amount,
        loan_currency=payload.loan_currency,
        loan_tenure_months=payload.loan_tenure_months,
    )
    if error == "student":
        raise HTTPException(status_code=404, detail="Student not found.")

    result = await db.execute(
        select(Assessment)
        .options(selectinload(Assessment.events))
        .where(Assessment.id == assessment.id)
    )
    return result.scalar_one()


@assessments_router.get("", response_model=list[AssessmentResponse])
async def list_assessments(
    student_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Assessment)
        .options(selectinload(Assessment.events))
        .order_by(Assessment.created_at.desc())
        .limit(limit)
    )
    if student_id:
        query = query.where(Assessment.student_id == student_id)
    return list((await db.execute(query)).scalars().unique().all())


@assessments_router.get("/{assessment_id}", response_model=AssessmentResponse)
async def get_assessment(
    assessment_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Assessment)
        .options(selectinload(Assessment.events))
        .where(Assessment.id == assessment_id)
    )
    assessment = result.scalar_one_or_none()
    if assessment is None:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    return assessment


@assessments_router.post(
    "/{assessment_id}/review",
    response_model=AssessmentResponse,
)
async def review_assessment(
    assessment_id: uuid.UUID,
    payload: AssessmentReviewRequest,
    db: AsyncSession = Depends(get_db),
):
    assessment = await db.get(Assessment, assessment_id)
    if assessment is None:
        raise HTTPException(status_code=404, detail="Assessment not found.")

    assessment.review_decision = payload.decision
    assessment.reviewer_name = payload.reviewer_name
    assessment.review_comments = payload.comments
    assessment.reviewed_at = datetime.now(timezone.utc)
    assessment.status = payload.decision

    await db.commit()

    result = await db.execute(
        select(Assessment)
        .options(selectinload(Assessment.events))
        .where(Assessment.id == assessment_id)
    )
    return result.scalar_one()
