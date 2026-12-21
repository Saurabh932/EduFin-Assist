from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.extraction import ExtractionResult
from app.models.enums import DocumentStatus
from app.services.ai_extraction import (
    AIExtractionService,
    AIExtractionError,
)


class ExtractionWorkflowError(Exception):
    pass


class ExtractionWorkflow:

    def __init__(self) -> None:
        self.ai_service = AIExtractionService()

    async def process(
        self,
        document: Document,
        db: AsyncSession,
    ) -> ExtractionResult:

        if document.status not in {
            DocumentStatus.PARSED,
            DocumentStatus.EXTRACTED,
            DocumentStatus.REVIEW_REQUIRED,
        }:
            raise ExtractionWorkflowError(
                "Document must be parsed before AI extraction."
            )

        if not document.extracted_text:
            raise ExtractionWorkflowError(
                "No extracted text is available."
            )

        try:
            payload = await self.ai_service.extract(
                document.extracted_text
            )
        except AIExtractionError:
            raise

        extraction = ExtractionResult(
            document_id=document.id,
            extracted_data=payload.extracted_data.model_dump(
                exclude_none=True
            ),
            field_confidence=payload.field_confidence,
            missing_fields=payload.missing_fields,
            inconsistencies=payload.inconsistencies,
            model_name=self.ai_service.provider.model,
            prompt_version="v1",
        )

        document.document_type = payload.document_type
        document.status = DocumentStatus.REVIEW_REQUIRED

        db.add(extraction)
        await db.commit()
        await db.refresh(extraction)

        return extraction

    async def get_latest(
        self,
        document_id,
        db: AsyncSession,
    ) -> ExtractionResult | None:

        result = await db.execute(
            select(ExtractionResult)
            .where(ExtractionResult.document_id == document_id)
            .order_by(ExtractionResult.created_at.desc())
            .limit(1)
        )

        return result.scalar_one_or_none()