from pathlib import Path
from dataclasses import dataclass
from typing import Any

import pymupdf
from docx import Document as DocxDocument

from app.models.enums import DocumentType


@dataclass(frozen=True)
class ExtractedSection:
    text: str
    page_number: int | None
    metadata: dict[str, Any]


def extract_document_sections(
    file_path: str,
) -> list[ExtractedSection]:
    extension = Path(file_path).suffix.lower()
    sections: list[ExtractedSection] = []

    if extension == ".pdf":
        with pymupdf.open(file_path) as pdf:
            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text("text").strip()

                if text:
                    sections.append(
                        ExtractedSection(
                            text=text,
                            page_number=page_number,
                            metadata={"content_type": "pdf"},
                        )
                    )

    elif extension == ".docx":
        text = extract_docx_text(file_path)

        if text:
            sections.append(
                ExtractedSection(
                    text=text,
                    page_number=None,
                    metadata={"content_type": "docx"},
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
    pages: list[str] = []

    with pymupdf.open(file_path) as pdf:
        for page in pdf:
            text = page.get_text("text")
            pages.append(text)

    return "\n\n".join(pages).strip()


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
    Basic filename-based classification.
    AI-based classification will replace or enhance this later.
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