import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pymupdf
from docx import Document as DocxDocument

from app.models.enums import DocumentType
from app.services.llm_provider import LLMProviderError, OllamaProvider

logger = logging.getLogger("edufin.document_extractor")


@dataclass(frozen=True)
class ExtractedSection:
    text: str
    page_number: int | None
    metadata: dict[str, Any]


DOCUMENT_CLASSIFICATION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "document_type": {
            "type": "string",
            "enum": [dt.value for dt in DocumentType],
        },
        "confidence": {
            "type": "number",
            "minimum": 0,
            "maximum": 1,
        },
    },
    "required": ["document_type", "confidence"],
    "additionalProperties": False,
}


def _extract_pdf_with_pymupdf(file_path: str) -> list[ExtractedSection]:
    sections: list[ExtractedSection] = []
    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()
            if text:
                sections.append(
                    ExtractedSection(
                        text=text,
                        page_number=page_number,
                        metadata={"content_type": "pdf", "extractor": "pymupdf"},
                    )
                )
    return sections


def _extract_pdf_with_docling(file_path: str) -> list[ExtractedSection]:
    """Optional Docling fallback for layout-complex or scanned PDFs."""
    try:
        from docling.document_converter import DocumentConverter
    except ImportError:
        return []

    try:
        converter = DocumentConverter()
        result = converter.convert(file_path)
        markdown = result.document.export_to_markdown().strip()
        if not markdown:
            return []
        return [
            ExtractedSection(
                text=markdown,
                page_number=None,
                metadata={"content_type": "pdf", "extractor": "docling"},
            )
        ]
    except Exception as exc:
        logger.warning("Docling extraction fallback failed: %s", exc)
        return []


def _extract_pdf_with_ocr(file_path: str) -> list[ExtractedSection]:
    """Optional pytesseract OCR fallback for scanned/image-based PDFs."""
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        return []

    sections: list[ExtractedSection] = []
    try:
        with pymupdf.open(file_path) as pdf:
            for page_number, page in enumerate(pdf, start=1):
                pixmap = page.get_pixmap(dpi=200)
                image = Image.frombytes(
                    "RGB",
                    (pixmap.width, pixmap.height),
                    pixmap.samples,
                )
                text = pytesseract.image_to_string(image).strip()
                if text:
                    sections.append(
                        ExtractedSection(
                            text=text,
                            page_number=page_number,
                            metadata={"content_type": "pdf", "extractor": "ocr"},
                        )
                    )
    except Exception as exc:
        logger.warning("OCR extraction fallback failed: %s", exc)
        return []
    return sections


def extract_document_sections(
    file_path: str,
) -> list[ExtractedSection]:
    extension = Path(file_path).suffix.lower()
    sections: list[ExtractedSection] = []

    if extension == ".pdf":
        sections = _extract_pdf_with_pymupdf(file_path)
        if not sections:
            logger.info("PyMuPDF extracted no text; attempting Docling fallback.")
            sections = _extract_pdf_with_docling(file_path)
        if not sections:
            logger.info("Docling extracted no text; attempting OCR fallback.")
            sections = _extract_pdf_with_ocr(file_path)

    elif extension == ".docx":
        text = extract_docx_text(file_path)

        if text:
            sections.append(
                ExtractedSection(
                    text=text,
                    page_number=None,
                    metadata={"content_type": "docx", "extractor": "python-docx"},
                )
            )

    else:
        raise ValueError("Unsupported document format.")

    if not sections:
        raise ValueError(
            "No readable text was found. "
            "The document may be scanned or image-based."
        )

    return sections


def extract_pdf_text(file_path: str) -> str:
    sections = _extract_pdf_with_pymupdf(file_path)
    if not sections:
        sections = _extract_pdf_with_docling(file_path)
    if not sections:
        sections = _extract_pdf_with_ocr(file_path)
    return "\n\n".join(section.text for section in sections).strip()


def extract_docx_text(file_path: str) -> str:
    document = DocxDocument(file_path)

    paragraphs = [
        paragraph.text.strip()
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    table_text = []

    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            table_text.append(" | ".join(cells))

    return "\n".join(paragraphs + table_text).strip()


def extract_document_text(file_path: str) -> str:
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        extracted_text = extract_pdf_text(file_path)

    elif extension == ".docx":
        extracted_text = extract_docx_text(file_path)

    else:
        raise ValueError("Unsupported document format.")

    if not extracted_text:
        raise ValueError(
            "No readable text was found. The document may be scanned or image-based."
        )

    return extracted_text


def classify_document(filename: str) -> DocumentType:
    """
    Deterministic filename-based classification (used on upload and as LLM fallback).
    """
    name = filename.lower()

    rules = {
        DocumentType.PASSPORT: ["passport"],
        DocumentType.ACADEMIC_TRANSCRIPT: ["transcript"],
        DocumentType.DEGREE_CERTIFICATE: ["degree", "graduation"],
        DocumentType.MARKSHEET: ["marksheet", "mark_sheet", "marks"],
        DocumentType.RESUME: ["resume", "cv"],
        DocumentType.BANK_STATEMENT: ["bank_statement", "bank statement"],
        DocumentType.INCOME_PROOF: ["income_proof", "salary_slip", "payslip"],
    }

    for document_type, keywords in rules.items():
        if any(keyword in name for keyword in keywords):
            return document_type

    return DocumentType.UNKNOWN


async def classify_document_with_llm(
    text: str,
    filename: str,
    provider: OllamaProvider | None = None,
) -> tuple[DocumentType, str]:
    """
    Classify a parsed document using the local Ollama LLM, falling back to
    filename-based rules when text is empty or the LLM is unavailable.
    """
    snippet = text.strip()[:2000]
    if not snippet:
        return classify_document(filename), "filename_fallback"

    llm = provider or OllamaProvider()
    system_prompt = (
        "You classify student documents for an education and loan platform. "
        "Choose the single best matching document_type from the schema enum. "
        "If uncertain, return 'unknown'. Return only JSON matching the schema."
    )
    user_prompt = (
        f"Filename: {filename}\n\n"
        f"Document Excerpt:\n{snippet}\n\n"
        "Classify this document."
    )

    try:
        raw = await llm.generate_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_schema=DOCUMENT_CLASSIFICATION_SCHEMA,
        )
        parsed = json.loads(raw)
        doc_type = DocumentType(parsed["document_type"])
        return doc_type, "llm"
    except (LLMProviderError, KeyError, ValueError, json.JSONDecodeError) as exc:
        logger.warning(
            "LLM document classification failed for %s; using filename fallback: %s",
            filename,
            exc,
        )
        return classify_document(filename), "filename_fallback"