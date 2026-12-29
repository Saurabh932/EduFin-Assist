
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.enums import (
    AcademicSourceType,
    DocumentStatus,
    VerificationStatus,
)
from app.models.student import Student
from app.models.student_language_test import StudentLanguageTest
from app.schemas.language_test import LanguageTestCreate


async def create_language_test(
    student_id: uuid.UUID,
    payload: LanguageTestCreate,
    db: AsyncSession,
    source_type: AcademicSourceType = AcademicSourceType.MANUAL,
    source_document_id: uuid.UUID | None = None,
) -> StudentLanguageTest:
    """Create a language test record for a student."""

    student = await db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    if source_type == AcademicSourceType.MANUAL:

        if source_document_id is not None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Manual records cannot reference a source document.",
            )

    elif source_type == AcademicSourceType.DOCUMENT:

        if source_document_id is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Document-derived records require a source document.",
            )

        result = await db.execute(
            select(Document).where(
                Document.id == source_document_id,
                Document.student_id == student_id,
            )
        )

        document = result.scalar_one_or_none()

        if document is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Source document not found for this student.",
            )

        if document.status not in (
            DocumentStatus.APPROVED,
            DocumentStatus.CORRECTED,
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Source document must be approved or corrected "
                    "before creating a language test record."
                ),
            )

    else:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Unsupported language test source type.",
        )

    record = StudentLanguageTest(
        student_id=student_id,
        **payload.model_dump(),
        source_document_id=source_document_id,
        verification_status=VerificationStatus.UNVERIFIED,
        verified_by=None,
        verified_at=None,
    )

    db.add(record)

    try:
        await db.commit()
        await db.refresh(record)

    except Exception:
        await db.rollback()
        raise

    return record


async def list_language_tests(
    student_id: uuid.UUID,
    db: AsyncSession,
) -> list[StudentLanguageTest]:
    """Return all language test records belonging to a student."""

    student = await db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    result = await db.execute(
        select(StudentLanguageTest)
        .where(StudentLanguageTest.student_id == student_id)
        .order_by(StudentLanguageTest.created_at.desc())
    )

    return list(result.scalars().all())
