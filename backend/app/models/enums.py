
from enum import StrEnum


class DocumentStatus(StrEnum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    PARSED = "parsed"
    EXTRACTED = "extracted"
    REVIEW_REQUIRED = "review_required"
    APPROVED = "approved"
    REJECTED = "rejected"
    CORRECTED = "corrected"
    FAILED = "failed"


class DocumentType(StrEnum):
    UNKNOWN = "unknown"
    PASSPORT = "passport"
    ACADEMIC_TRANSCRIPT = "academic_transcript"
    DEGREE_CERTIFICATE = "degree_certificate"
    MARKSHEET = "marksheet"
    RESUME = "resume"
    BANK_STATEMENT = "bank_statement"
    INCOME_PROOF = "income_proof"
    OTHER = "other"


class ReviewDecision(StrEnum):
    APPROVED = "approved"
    REJECTED = "rejected"
    CORRECTED = "corrected"


class KnowledgeDocumentStatus(StrEnum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"
