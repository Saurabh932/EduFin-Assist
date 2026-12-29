
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.university_matching import UniversityMatchingResponse
from app.services.university_matching import match_student_with_programmes


matching_router = APIRouter(tags=["University Matching"])


@matching_router.get(
    "/students/{student_id}/programme-matches",
    response_model=UniversityMatchingResponse,
)
async def get_student_programme_matches(
    student_id: UUID,
    country: str | None = Query(default=None, min_length=2),
    degree_level: str | None = Query(default=None),
    field_of_study: str | None = Query(default=None),
    max_tuition_fee: Decimal | None = Query(default=None, ge=0),
    tuition_currency: str | None = Query(default=None, min_length=3, max_length=3),
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await match_student_with_programmes(
            db=db,
            student_id=student_id,
            country=country,
            degree_level=degree_level,
            field_of_study=field_of_study,
            max_tuition_fee=max_tuition_fee,
            tuition_currency=tuition_currency,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    return result
