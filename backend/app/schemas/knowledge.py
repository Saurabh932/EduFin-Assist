from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import KnowledgeDocumentStatus


# ---------------------------------------------------------
# Knowledge document schemas
# ---------------------------------------------------------

class KnowledgeDocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    original_filename: str
    mime_type: str
    file_size: int
    status: KnowledgeDocumentStatus
    error_message: str | None = None
    chunk_count: int
    embedding_model: str | None = None
    created_at: datetime
    updated_at: datetime


class KnowledgeDocumentListResponse(BaseModel):
    items: list[KnowledgeDocumentResponse]
    total: int
    limit: int
    offset: int


# ---------------------------------------------------------
# Knowledge query schemas
# ---------------------------------------------------------

class KnowledgeQueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    document_id: UUID | None = None
    top_k: int = Field(default=5, ge=1, le=10)


class KnowledgeCitation(BaseModel):
    source_id: str
    chunk_id: UUID
    document_id: UUID
    filename: str
    page_number: int | None = None
    relevance_score: float | None = None


class KnowledgeQueryResponse(BaseModel):
    question: str
    answer: str
    insufficient_evidence: bool
    citations: list[KnowledgeCitation] = Field(default_factory=list)