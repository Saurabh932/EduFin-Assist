
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.student import Student
from app.models.programme import Programme
from app.models.university import University

from app.schemas.university_matching import (
    ProgrammeMatch,
    UniversityMatchingResponse,
)
from app.services.eligibility_engine import (
    evaluate_student_eligibility,
    NEEDS_REVIEW,
    NOT_ELIGIBLE,
)


STATUS_PRIORITY = {
    "eligible": 0,
    NEEDS_REVIEW: 1,
    NOT_ELIGIBLE: 2,
}


def unresolved_count(eligibility) -> int:
    """
    Count unresolved groups and requirements.

    A group can need review because its admission policy
    has not been verified, even if its student requirements pass.
    """
    count = 0

    for category in eligibility.categories:
        for group in category.groups:
            if group.status == NEEDS_REVIEW:
                count += 1

            count += sum(
                1
                for requirement in group.requirements
                if requirement.status == NEEDS_REVIEW
            )

    return count


async def match_student_with_programmes(
    db: AsyncSession,
    student_id: UUID,
    country: str | None = None,
    degree_level: str | None = None,
    field_of_study: str | None = None,
    max_tuition_fee: Decimal | None = None,
    tuition_currency: str | None = None,
):
    student = await db.get(Student, student_id)

    if not student:
        return None

    if max_tuition_fee is not None and not tuition_currency:
        raise ValueError(
            "tuition_currency is required when max_tuition_fee is provided."
        )

    statement = (
        select(Programme)
        .join(Programme.university)
        .options(selectinload(Programme.university))
        .where(
            Programme.is_active.is_(True),
            University.is_active.is_(True),
        )
    )

    if country:
        statement = statement.where(
            University.country.ilike(country.strip())
        )

    if degree_level:
        statement = statement.where(
            Programme.degree_level.ilike(degree_level.strip())
        )

    if field_of_study:
        statement = statement.where(
            Programme.field_of_study.ilike(
                f"%{field_of_study.strip()}%"
            )
        )

    if tuition_currency:
        statement = statement.where(
            Programme.tuition_currency == tuition_currency.upper()
        )

    if max_tuition_fee is not None:
        statement = statement.where(
            Programme.tuition_fee.is_not(None),
            Programme.tuition_fee <= max_tuition_fee,
        )

    statement = statement.order_by(
        University.name,
        Programme.name,
    )

    result = await db.execute(statement)
    programmes = result.scalars().all()

    evaluated_matches = []

    for programme in programmes:
        eligibility, error = await evaluate_student_eligibility(
            db=db,
            student_id=student_id,
            programme_id=programme.id,
        )

        if error or eligibility is None:
            continue

        evaluated_matches.append(eligibility)

    # Rank by eligibility first, then fewer unresolved items.
    # Programme name is a stable final tie-breaker.
    evaluated_matches.sort(
        key=lambda item: (
            STATUS_PRIORITY[item.status],
            unresolved_count(item),
            item.university_name.lower(),
            item.programme_name.lower(),
        )
    )

    matches = [
        ProgrammeMatch(
            rank=index,
            eligibility=eligibility,
        )
        for index, eligibility in enumerate(
            evaluated_matches,
            start=1,
        )
    ]

    return UniversityMatchingResponse(
        student_id=student_id,
        total_matches=len(matches),
        matches=matches,
    )
