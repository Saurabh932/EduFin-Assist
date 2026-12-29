
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.eligibility import EligibilityResponse
from app.services.eligibility_engine import evaluate_student_eligibility


eligibility_router = APIRouter(tags=["University Eligibility"])


@eligibility_router.get(
    "/students/{student_id}/programmes/{programme_id}/eligibility",
    response_model=EligibilityResponse,
)
async def check_student_eligibility(
    student_id: UUID,
    programme_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    result, error = await evaluate_student_eligibility(
        db=db,
        student_id=student_id,
        programme_id=programme_id,
    )

    if error == "student":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    if error == "programme":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active programme not found.",
        )

    return result
