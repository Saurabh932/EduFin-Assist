
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

from app.schemas.scholarship_eligibility import (
    ScholarshipEligibilityResponse,
    ScholarshipMatchListResponse,
)

from app.services.scholarship_eligibility import (
    evaluate_student_scholarship,
    match_student_scholarships,
)


scholarship_eligibility_router = APIRouter(
    tags=["Scholarship Eligibility"]
)


@scholarship_eligibility_router.get(
    "/students/{student_id}/scholarships/{scholarship_id}/eligibility",
    response_model=ScholarshipEligibilityResponse,
)
async def evaluate_scholarship_endpoint(
    student_id: uuid.UUID,
    scholarship_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result, error = await evaluate_student_scholarship(
        db,
        student_id,
        scholarship_id,
    )

    if error == "student":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    if error == "scholarship":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active scholarship not found.",
        )

    return result


@scholarship_eligibility_router.get(
    "/students/{student_id}/scholarship-matches",
    response_model=ScholarshipMatchListResponse,
)
async def match_student_scholarships_endpoint(
    student_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result, error = await match_student_scholarships(
        db,
        student_id,
    )

    if error == "student":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    return result
