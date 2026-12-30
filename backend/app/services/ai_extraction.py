import json
import re
from typing import Any

from pydantic import ValidationError

from app.models.enums import DocumentType
from app.schemas.extraction import ExtractedStudentData, ExtractionPayload
from app.services.llm_provider import (
    LLMProviderError,
    OllamaProvider,
)


# Flat, Ollama-friendly JSON schema (avoids $defs / free-form additionalProperties
# that cause small local models like qwen3:4b to hallucinate comments or malformed keys).
OLLAMA_EXTRACTION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "document_type": {
            "type": "string",
            "enum": [dt.value for dt in DocumentType],
        },
        "full_name": {"type": ["string", "null"]},
        "date_of_birth": {"type": ["string", "null"]},
        "email": {"type": ["string", "null"]},
        "phone": {"type": ["string", "null"]},
        "nationality": {"type": ["string", "null"]},
        "country_of_residence": {"type": ["string", "null"]},
        "financial_need_declared": {"type": ["boolean", "null"]},
        "passport_number": {"type": ["string", "null"]},
        "institution_name": {"type": ["string", "null"]},
        "qualification": {"type": ["string", "null"]},
        "program": {"type": ["string", "null"]},
        "graduation_year": {"type": ["integer", "null"]},
        "overall_percentage": {"type": ["number", "null"]},
        "cgpa": {"type": ["number", "null"]},
        "language_test_type": {
            "type": ["string", "null"],
            "enum": ["ielts", "toefl", "pte", None],
        },
        "language_test_date": {"type": ["string", "null"]},
        "language_overall_score": {"type": ["number", "null"]},
        "language_listening_score": {"type": ["number", "null"]},
        "language_reading_score": {"type": ["number", "null"]},
        "language_writing_score": {"type": ["number", "null"]},
        "language_speaking_score": {"type": ["number", "null"]},
        "account_holder_name": {"type": ["string", "null"]},
        "bank_name": {"type": ["string", "null"]},
        "account_number": {"type": ["string", "null"]},
        "statement_period": {"type": ["string", "null"]},
        "co_applicant_name": {"type": ["string", "null"]},
        "annual_income": {"type": ["string", "null"]},
        "financial_year": {"type": ["string", "null"]},
        "missing_fields": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": ["document_type", "missing_fields"],
    "additionalProperties": False,
}


SYSTEM_PROMPT = """
You are a document information extraction engine.

Extract ONLY information explicitly present in the document text.
Use null for any field not present. Never invent values.
Never write comments or prose inside JSON. Return ONLY a valid JSON object matching the schema.

For document_type choose the best enum value:
- academic_transcript, degree_certificate, marksheet, passport, resume, bank_statement, income_proof, other, or unknown.

For language_test_type use "ielts", "toefl", "pte", or null.
For language_test_date use YYYY-MM-DD or null.
For financial_need_declared use true if the document states financial need, false if explicitly no, else null.
"""


class AIExtractionError(Exception):
    pass


def _search_pattern(text: str, pattern: str) -> str | None:
    match = re.search(pattern, text, flags=re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return None


def _to_float(value: str | None) -> float | None:
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _enrich_with_deterministic_patterns(
    data: dict[str, Any],
    document_text: str,
) -> dict[str, Any]:
    """Fill obvious structured fields from document text when a small LLM omits them."""
    if not data.get("nationality"):
        val = _search_pattern(document_text, r"Nationality\s*[:|]\s*([^\n|]+)")
        if val:
            data["nationality"] = val

    if not data.get("country_of_residence"):
        val = _search_pattern(document_text, r"Country\s+of\s+Residence\s*[:|]\s*([^\n|]+)")
        if val:
            data["country_of_residence"] = val

    if data.get("financial_need_declared") is None:
        fin = _search_pattern(document_text, r"Financial\s+Need\s+Declared\s*[:|]\s*([^\n|]+)")
        if fin:
            if fin.lower().startswith("yes"):
                data["financial_need_declared"] = True
            elif fin.lower().startswith("no"):
                data["financial_need_declared"] = False

    if not data.get("institution_name"):
        val = _search_pattern(document_text, r"Institution\s*[:|]\s*([^\n|]+)")
        if val:
            data["institution_name"] = val

    if not data.get("qualification"):
        val = _search_pattern(document_text, r"Degree\s*/?\s*Qualification\s*[:|]\s*([^\n|]+)")
        if val:
            data["qualification"] = val

    if data.get("cgpa") is None:
        val = _search_pattern(document_text, r"CGPA\)?\s*[:|]\s*(\d+(?:\.\d+)?)")
        parsed = _to_float(val)
        if parsed is not None:
            data["cgpa"] = parsed

    if not data.get("graduation_year"):
        val = _search_pattern(document_text, r"Completed\s*\([A-Za-z]+\s+(\d{4})\)")
        if val and val.isdigit():
            data["graduation_year"] = int(val)

    # Language tests (IELTS / TOEFL / PTE)
    if not data.get("language_test_type"):
        if re.search(r"\bIELTS\b", document_text, flags=re.IGNORECASE):
            data["language_test_type"] = "ielts"
        elif re.search(r"\bTOEFL\b", document_text, flags=re.IGNORECASE):
            data["language_test_type"] = "toefl"
        elif re.search(r"\bPTE\b", document_text, flags=re.IGNORECASE):
            data["language_test_type"] = "pte"

    if not data.get("language_test_date"):
        val = _search_pattern(document_text, r"Test\s+Date\s*[:|]\s*(\d{4}-\d{2}-\d{2})")
        if val:
            data["language_test_date"] = val

    if data.get("language_overall_score") is None:
        val = _search_pattern(
            document_text,
            r"Overall(?:\s+Band)?\s+Score\s*[:|]\s*(\d+(?:\.\d+)?)",
        )
        parsed = _to_float(val)
        if parsed is not None:
            data["language_overall_score"] = parsed

    for field_name, label in (
        ("language_listening_score", "Listening"),
        ("language_reading_score", "Reading"),
        ("language_writing_score", "Writing"),
        ("language_speaking_score", "Speaking"),
    ):
        if data.get(field_name) is None:
            val = _search_pattern(
                document_text,
                rf"\b{label}\s*[:|]\s*(\d+(?:\.\d+)?)",
            )
            parsed = _to_float(val)
            if parsed is not None:
                data[field_name] = parsed

    # Income proof fields
    if not data.get("co_applicant_name"):
        val = _search_pattern(document_text, r"Co-Applicant\s+Name\s*[:|]\s*([^\n|]+)")
        if val:
            data["co_applicant_name"] = val

    if not data.get("annual_income"):
        val = _search_pattern(
            document_text,
            r"Annual(?:\s+Gross)?\s+Income\s*[:|]\s*([^\n|]+)",
        )
        if val:
            data["annual_income"] = val

    if not data.get("financial_year"):
        val = _search_pattern(document_text, r"Financial\s+Year\s*[:|]\s*([^\n|]+)")
        if val:
            data["financial_year"] = val

    return data


class AIExtractionService:

    def __init__(self) -> None:
        self.provider = OllamaProvider()

    async def extract(self, document_text: str) -> ExtractionPayload:

        if not document_text.strip():
            raise AIExtractionError("Document text is empty.")

        user_prompt = f"""
Extract structured information from this document.

DOCUMENT TEXT:
--------------------
{document_text[:6000]}
--------------------

Return only the JSON object matching the schema.
"""

        try:
            response = await self.provider.generate_json(
                system_prompt=SYSTEM_PROMPT,
                user_prompt=user_prompt,
                json_schema=OLLAMA_EXTRACTION_SCHEMA,
            )

            parsed_json = json.loads(response)
            if not isinstance(parsed_json, dict):
                raise AIExtractionError("AI returned a non-object JSON payload.")

            doc_type_raw = parsed_json.pop("document_type", DocumentType.UNKNOWN.value)
            missing_fields = parsed_json.pop("missing_fields", []) or []
            if not isinstance(missing_fields, list):
                missing_fields = []

            enriched = _enrich_with_deterministic_patterns(parsed_json, document_text)

            try:
                doc_type = DocumentType(doc_type_raw)
            except ValueError:
                doc_type = DocumentType.UNKNOWN

            allowed_keys = set(ExtractedStudentData.model_fields.keys())
            clean_data = {k: v for k, v in enriched.items() if k in allowed_keys}

            student_data = ExtractedStudentData.model_validate(clean_data)

            return ExtractionPayload(
                document_type=doc_type,
                extracted_data=student_data,
                field_confidence={},
                missing_fields=[str(f) for f in missing_fields],
                inconsistencies=[],
            )

        except LLMProviderError as exc:
            raise AIExtractionError(str(exc)) from exc

        except (json.JSONDecodeError, ValidationError) as exc:
            raise AIExtractionError(
                "The AI response did not satisfy the extraction schema."
            ) from exc
