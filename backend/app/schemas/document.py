import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import DocumentStatus, DocumentType


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    student_id: uuid.UUID
    original_filename: str
    mime_type: str
    file_size: int
    document_type: DocumentType
    status: DocumentStatus
    uploaded_at: datetime
    processed_at: datetime | None


class DocumentExtractionResponse(BaseModel):
    document_id: uuid.UUID
    status: DocumentStatus
    extracted_text: str | None
    message: str