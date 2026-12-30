import uuid
from pathlib import Path
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.student import Student
from app.models.document import Document
from app.models.enums import DocumentStatus, DocumentType, AcademicSourceType
from app.schemas.student import (
    StudentCreate,
    StudentResponse,
    StudentUpdate,
)
from app.schemas.document import (
    DocumentResponse,
    DocumentExtractionResponse,
)
from app.services.document_storage import (
    read_and_validate_upload,
    save_document,
    delete_document_file,
)
from app.services.document_extractor import (
    classify_document,
    classify_document_with_llm,
    extract_document_text,
)
from app.schemas.academic_record import (
    AcademicRecordCreate,
    AcademicRecordResponse,
    AcademicRecordUpdate,
)
from app.schemas.language_test import (
    LanguageTestCreate,
    LanguageTestResponse,
    LanguageTestUpdate,
)

from app.services.academic_record import (
    create_academic_record,
    list_academic_records,
    update_academic_record_verification,
)
from app.services.language_test import (
    create_language_test,
    list_language_tests,
    update_language_test_verification,
)
from app.models.extraction import ExtractionResult
from app.models.review import DocumentReview
from app.models.enums import ReviewDecision

from app.schemas.extraction import (
    ApplyExtractionRequest,
    ApplyExtractionResponse,
    ExtractionResultResponse,
)
from app.schemas.review import (
    DocumentReviewRequest,
    DocumentReviewResponse,
)

from app.services.extraction_workflow import (
    ExtractionWorkflow,
    ExtractionWorkflowError,
)
from app.services.ai_extraction import AIExtractionError

from app.api.v1.knowledge import knowledge_router
from app.api.v1.university_catalogue import university_catalogue_router
from app.api.v1.eligibility import eligibility_router
from app.api.v1.university_matching import matching_router
from app.api.v1.scholarship_catalogue import scholarship_catalogue_router
from app.api.v1.scholarship_eligibility import (
    scholarship_eligibility_router,
)
from app.api.v1.finance import finance_router
from app.api.v1.assessments import assessments_router


api_router = APIRouter()


@api_router.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": "edufin-assist-backend",
    }


# --------------------------------------------------
# STUDENT ENDPOINTS
# --------------------------------------------------

@api_router.post(
    "/students",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Students"],
)
async def create_student(
    payload: StudentCreate,
    db: AsyncSession = Depends(get_db),
):
    student = Student(**payload.model_dump())

    db.add(student)

    try:
        await db.commit()
        await db.refresh(student)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A student with this email already exists.",
        )

    return student


@api_router.get(
    "/students",
    response_model=list[StudentResponse],
    tags=["Students"],
)
async def list_students(
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Student).order_by(Student.created_at.desc())
    )

    return result.scalars().all()


@api_router.get(
    "/students/{student_id}",
    response_model=StudentResponse,
    tags=["Students"],
)
async def get_student(
    student_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    student = await db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    return student


@api_router.patch(
    "/students/{student_id}",
    response_model=StudentResponse,
    tags=["Students"],
)
async def update_student(
    student_id: uuid.UUID,
    payload: StudentUpdate,
    db: AsyncSession = Depends(get_db),
):
    student = await db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    updates = payload.model_dump(exclude_unset=True)

    for non_nullable in (
        "residency_verification_status",
        "financial_need_verification_status",
    ):
        if non_nullable in updates and updates[non_nullable] is None:
            del updates[non_nullable]

    for field, value in updates.items():
        setattr(student, field, value)

    try:
        await db.commit()
        await db.refresh(student)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The updated email is already associated with another student.",
        )

    return student


# --------------------------------------------------
# DOCUMENT ENDPOINTS
# --------------------------------------------------

@api_router.post(
    "/students/{student_id}/documents",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Documents"],
)
async def upload_document(
    student_id: uuid.UUID,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    student = await db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    file_bytes, original_filename, sha256 = (
        await read_and_validate_upload(file)
    )

    duplicate_result = await db.execute(
        select(Document).where(
            Document.student_id == student_id,
            Document.sha256 == sha256,
        )
    )

    if duplicate_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This document has already been uploaded for this student.",
        )

    extension = Path(original_filename).suffix.lower()

    stored_filename, storage_path = save_document(
        file_bytes,
        extension,
    )

    document = Document(
        student_id=student_id,
        original_filename=original_filename,
        stored_filename=stored_filename,
        storage_path=storage_path,
        mime_type=file.content_type,
        file_size=len(file_bytes),
        sha256=sha256,
        document_type=classify_document(original_filename),
        status=DocumentStatus.UPLOADED,
    )

    try:
        db.add(document)
        await db.commit()
        await db.refresh(document)
    except Exception:
        await db.rollback()
        delete_document_file(storage_path)
        raise

    return document


@api_router.get(
    "/students/{student_id}/documents",
    response_model=list[DocumentResponse],
    tags=["Documents"],
)
async def list_student_documents(
    student_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    student = await db.get(Student, student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    result = await db.execute(
        select(Document)
        .where(Document.student_id == student_id)
        .order_by(Document.uploaded_at.desc())
    )

    return result.scalars().all()


@api_router.get(
    "/documents/{document_id}",
    response_model=DocumentResponse,
    tags=["Documents"],
)
async def get_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    document = await db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    return document


@api_router.delete(
    "/documents/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Documents"],
)
async def delete_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    document = await db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    storage_path = document.storage_path
    await db.delete(document)
    await db.commit()
    delete_document_file(storage_path)
    return None


@api_router.post(
    "/documents/{document_id}/process",
    response_model=DocumentExtractionResponse,
    tags=["Documents"],
)
async def process_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    document = await db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    if document.status == DocumentStatus.PARSED:
        return DocumentExtractionResponse(
            document_id=document.id,
            status=document.status,
            extracted_text=document.extracted_text,
            message="Document has already been parsed.",
        )

    document.status = DocumentStatus.PROCESSING
    document.error_message = None

    await db.commit()

    try:
        extracted_text = extract_document_text(document.storage_path)

        document.extracted_text = extracted_text
        if document.document_type == DocumentType.UNKNOWN:
            inferred_type, _ = await classify_document_with_llm(
                text=extracted_text,
                filename=document.original_filename,
            )
            document.document_type = inferred_type
        document.status = DocumentStatus.PARSED
        document.processed_at = datetime.now(timezone.utc)

        await db.commit()
        await db.refresh(document)

        return DocumentExtractionResponse(
            document_id=document.id,
            status=document.status,
            extracted_text=document.extracted_text,
            message="Document text extracted successfully.",
        )

    except Exception as exc:
        await db.rollback()

        document = await db.get(Document, document_id)
        document.status = DocumentStatus.FAILED
        document.error_message = str(exc)

        await db.commit()

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Document processing failed. The file may be unreadable or image-based.",
        )


@api_router.get(
    "/documents/{document_id}/extraction",
    response_model=DocumentExtractionResponse,
    tags=["Documents"],
)
async def get_document_extraction(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    document = await db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    return DocumentExtractionResponse(
        document_id=document.id,
        status=document.status,
        extracted_text=document.extracted_text,
        message="Extracted text retrieved.",
    )


# --------------------------------------------------
# AI EXTRACTION ENDPOINTS
# --------------------------------------------------

@api_router.post(
    "/documents/{document_id}/extract",
    response_model=ExtractionResultResponse,
    tags=["AI Extraction"],
)
async def extract_document_information(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    document = await db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    workflow = ExtractionWorkflow()

    try:
        extraction = await workflow.process(document, db)

    except ExtractionWorkflowError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    except AIExtractionError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        )

    return ExtractionResultResponse(
        document_id=str(extraction.document_id),
        document_type=document.document_type,
        extracted_data=extraction.extracted_data,
        field_confidence=extraction.field_confidence,
        missing_fields=extraction.missing_fields,
        inconsistencies=extraction.inconsistencies,
        model_name=extraction.model_name,
        prompt_version=extraction.prompt_version,
    )


@api_router.get(
    "/documents/{document_id}/ai-extraction",
    response_model=ExtractionResultResponse,
    tags=["AI Extraction"],
)
async def get_ai_extraction(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    document = await db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    workflow = ExtractionWorkflow()

    extraction = await workflow.get_latest(document_id, db)

    if extraction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No AI extraction result exists for this document.",
        )

    return ExtractionResultResponse(
        document_id=str(extraction.document_id),
        document_type=document.document_type,
        extracted_data=extraction.extracted_data,
        field_confidence=extraction.field_confidence,
        missing_fields=extraction.missing_fields,
        inconsistencies=extraction.inconsistencies,
        model_name=extraction.model_name,
        prompt_version=extraction.prompt_version,
    )


# --------------------------------------------------
# HUMAN REVIEW ENDPOINT
# --------------------------------------------------

@api_router.post(
    "/documents/{document_id}/review",
    response_model=DocumentReviewResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Document Review"],
)
async def review_document(
    document_id: uuid.UUID,
    payload: DocumentReviewRequest,
    db: AsyncSession = Depends(get_db),
):
    document = await db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    if document.status != DocumentStatus.REVIEW_REQUIRED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Document is not currently awaiting review.",
        )

    if payload.decision == ReviewDecision.CORRECTED:
        if payload.corrected_data is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Corrected data is required for a corrected decision.",
            )

    elif payload.corrected_data is not None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Corrected data is only allowed for a corrected decision.",
        )

    review = DocumentReview(
        document_id=document.id,
        decision=payload.decision,
        reviewer_name=payload.reviewer_name,
        comments=payload.comments,
        corrected_data=payload.corrected_data,
    )

    if payload.decision == ReviewDecision.APPROVED:
        document.status = DocumentStatus.APPROVED

    elif payload.decision == ReviewDecision.REJECTED:
        document.status = DocumentStatus.REJECTED

    elif payload.decision == ReviewDecision.CORRECTED:
        document.status = DocumentStatus.CORRECTED

    db.add(review)
    await db.commit()
    await db.refresh(review)

    return DocumentReviewResponse(
        id=str(review.id),
        document_id=str(review.document_id),
        decision=review.decision,
        reviewer_name=review.reviewer_name,
        comments=review.comments,
        corrected_data=review.corrected_data,
    )


@api_router.post(
    "/documents/{document_id}/apply-extraction",
    response_model=ApplyExtractionResponse,
    status_code=status.HTTP_200_OK,
    tags=["Document Review"],
)
async def apply_document_extraction(
    document_id: uuid.UUID,
    payload: ApplyExtractionRequest,
    db: AsyncSession = Depends(get_db),
):
    document = await db.get(Document, document_id)
    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    student = await db.get(Student, document.student_id)
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    updated_profile = False
    created_academic_id: str | None = None
    created_language_id: str | None = None

    # Applying confirmed extracted details acts as the human-in-the-loop approval step.
    if document.status == DocumentStatus.REVIEW_REQUIRED:
        document.status = DocumentStatus.APPROVED
        db.add(
            DocumentReview(
                document_id=document.id,
                decision=ReviewDecision.APPROVED,
                reviewer_name="Counsellor (Apply to Profile)",
                comments="Approved while applying extracted details to student profile.",
                corrected_data=None,
            )
        )
        await db.commit()
        await db.refresh(document)

    if payload.eligibility_profile is not None:
        ep = payload.eligibility_profile
        if ep.nationality is not None and ep.nationality.strip():
            student.nationality = ep.nationality.strip()
            updated_profile = True
        if ep.country_of_residence is not None and ep.country_of_residence.strip():
            student.country_of_residence = ep.country_of_residence.strip()
            updated_profile = True
        if ep.financial_need_declared is not None:
            student.financial_need_declared = ep.financial_need_declared
            updated_profile = True
        if updated_profile:
            await db.commit()
            await db.refresh(student)

    if payload.academic_record is not None:
        try:
            academic_payload = AcademicRecordCreate.model_validate(
                payload.academic_record
            )
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid academic record: {exc}",
            ) from exc

        record = await create_academic_record(
            student_id=student.id,
            payload=academic_payload,
            db=db,
            source_type=AcademicSourceType.DOCUMENT,
            source_document_id=document.id,
        )
        created_academic_id = str(record.id)

    if payload.language_test is not None:
        try:
            language_payload = LanguageTestCreate.model_validate(
                payload.language_test
            )
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid language test: {exc}",
            ) from exc

        test = await create_language_test(
            student_id=student.id,
            payload=language_payload,
            db=db,
            source_type=AcademicSourceType.DOCUMENT,
            source_document_id=document.id,
        )
        created_language_id = str(test.id)

    parts = []
    if updated_profile:
        parts.append("eligibility profile")
    if created_academic_id:
        parts.append("academic record")
    if created_language_id:
        parts.append("language test")

    if not parts:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No sections selected to apply.",
        )

    return ApplyExtractionResponse(
        document_id=str(document.id),
        updated_eligibility_profile=updated_profile,
        created_academic_record_id=created_academic_id,
        created_language_test_id=created_language_id,
        message=f"Applied {', '.join(parts)} to student profile.",
    )


# --------------------------------------------------
# KNOWLEDGE BASE / RAG ENDPOINTS
# --------------------------------------------------

api_router.include_router(knowledge_router)
api_router.include_router(university_catalogue_router)
api_router.include_router(eligibility_router)
api_router.include_router(matching_router)
api_router.include_router(scholarship_catalogue_router)
api_router.include_router(scholarship_eligibility_router)
api_router.include_router(finance_router)
api_router.include_router(assessments_router)

# --------------------------------------------------
# STUDENT ACADEMIC & LANGUAGE RECORD ENDPOINTS
# --------------------------------------------------

@api_router.post(
    "/students/{student_id}/academic-records",
    response_model=AcademicRecordResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Student Records"],
)
async def create_student_academic_record(
    student_id: uuid.UUID,
    payload: AcademicRecordCreate,
    source_type: AcademicSourceType = AcademicSourceType.MANUAL,
    source_document_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
):
    return await create_academic_record(
        student_id=student_id,
        payload=payload,
        db=db,
        source_type=source_type,
        source_document_id=source_document_id,
    )


@api_router.get(
    "/students/{student_id}/academic-records",
    response_model=list[AcademicRecordResponse],
    tags=["Student Records"],
)
async def get_student_academic_records(
    student_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    return await list_academic_records(
        student_id=student_id,
        db=db,
    )


@api_router.patch(
    "/students/{student_id}/academic-records/{record_id}",
    response_model=AcademicRecordResponse,
    tags=["Student Records"],
)
async def verify_student_academic_record(
    student_id: uuid.UUID,
    record_id: uuid.UUID,
    payload: AcademicRecordUpdate,
    db: AsyncSession = Depends(get_db),
):
    return await update_academic_record_verification(
        student_id=student_id,
        record_id=record_id,
        payload=payload,
        db=db,
    )


@api_router.post(
    "/students/{student_id}/language-tests",
    response_model=LanguageTestResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Student Records"],
)
async def create_student_language_test(
    student_id: uuid.UUID,
    payload: LanguageTestCreate,
    source_type: AcademicSourceType = AcademicSourceType.MANUAL,
    source_document_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
):
    return await create_language_test(
        student_id=student_id,
        payload=payload,
        db=db,
        source_type=source_type,
        source_document_id=source_document_id,
    )


@api_router.get(
    "/students/{student_id}/language-tests",
    response_model=list[LanguageTestResponse],
    tags=["Student Records"],
)
async def get_student_language_tests(
    student_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    return await list_language_tests(
        student_id=student_id,
        db=db,
    )


@api_router.patch(
    "/students/{student_id}/language-tests/{test_id}",
    response_model=LanguageTestResponse,
    tags=["Student Records"],
)
async def verify_student_language_test(
    student_id: uuid.UUID,
    test_id: uuid.UUID,
    payload: LanguageTestUpdate,
    db: AsyncSession = Depends(get_db),
):
    return await update_language_test_verification(
        student_id=student_id,
        test_id=test_id,
        payload=payload,
        db=db,
    )
