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
from app.models.student_academic_record import StudentAcademicRecord
from app.schemas.academic_record import AcademicRecordCreate


async def create_academic_record(
    student_id: uuid.UUID,
    payload: AcademicRecordCreate,
    db: AsyncSession,
    source_type: AcademicSourceType = AcademicSourceType.MANUAL,
    source_document_id: uuid.UUID | None = None,
) -> StudentAcademicRecord:
    """
    Create a student's academic record.

    Manual records do not require a source document.
    Document-derived records must reference an approved
    or corrected document belonging to the same student.

    All newly created records remain unverified.
    """

    # 1. Verify that the student exists.
    student = await db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    # 2. Validate provenance.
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
                    "before creating an academic record."
                ),
            )

    else:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Unsupported academic record source type.",
        )

    # 3. Create the academic record.
    record = StudentAcademicRecord(
        student_id=student_id,
        **payload.model_dump(),
        source_type=source_type,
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


async def list_academic_records(
    student_id: uuid.UUID,
    db: AsyncSession,
) -> list[StudentAcademicRecord]:
    """
    Return all academic records belonging to a student.
    """

    student = await db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    result = await db.execute(
        select(StudentAcademicRecord)
        .where(StudentAcademicRecord.student_id == student_id)
        .order_by(StudentAcademicRecord.created_at.desc())
    )

    return list(result.scalars().all())