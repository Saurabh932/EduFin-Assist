import json
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from langchain_core.documents import Document as LCDocument

from app.core import cache
from app.models.enums import DocumentType
from app.services.document_extractor import (
    ExtractedSection,
    classify_document_with_llm,
    extract_document_sections,
)
from app.services.langchain_rag import (
    EduFinHybridRetriever,
    build_policy_analysis_prompt_template,
    build_rag_prompt_template,
    documents_to_source_context,
)
from app.services.lender_policy_analysis import analyze_lender_policies
from app.services.llm_provider import LLMProviderError


@pytest.mark.asyncio
async def test_classify_document_with_llm_success():
    provider = SimpleNamespace(
        generate_json=AsyncMock(
            return_value=json.dumps(
                {"document_type": "academic_transcript", "confidence": 0.92}
            )
        )
    )
    doc_type, mode = await classify_document_with_llm(
        text="Official University Transcript - Semester Grades GPA 3.8",
        filename="scan_001.pdf",
        provider=provider,
    )
    assert doc_type == DocumentType.ACADEMIC_TRANSCRIPT
    assert mode == "llm"


@pytest.mark.asyncio
async def test_classify_document_with_llm_falls_back_to_filename():
    provider = SimpleNamespace(
        generate_json=AsyncMock(side_effect=LLMProviderError("Ollama offline"))
    )
    doc_type, mode = await classify_document_with_llm(
        text="Some extracted text",
        filename="student_passport_copy.pdf",
        provider=provider,
    )
    assert doc_type == DocumentType.PASSPORT
    assert mode == "filename_fallback"


def test_extract_document_sections_falls_back_to_docling_and_ocr():
    docling_section = [
        ExtractedSection(
            text="Parsed by Docling",
            page_number=None,
            metadata={"content_type": "pdf", "extractor": "docling"},
        )
    ]
    ocr_section = [
        ExtractedSection(
            text="Parsed by OCR",
            page_number=1,
            metadata={"content_type": "pdf", "extractor": "ocr"},
        )
    ]

    with (
        patch(
            "app.services.document_extractor._extract_pdf_with_pymupdf",
            return_value=[],
        ),
        patch(
            "app.services.document_extractor._extract_pdf_with_docling",
            return_value=docling_section,
        ),
    ):
        result = extract_document_sections("sample.pdf")
        assert result == docling_section

    with (
        patch(
            "app.services.document_extractor._extract_pdf_with_pymupdf",
            return_value=[],
        ),
        patch(
            "app.services.document_extractor._extract_pdf_with_docling",
            return_value=[],
        ),
        patch(
            "app.services.document_extractor._extract_pdf_with_ocr",
            return_value=ocr_section,
        ),
    ):
        result = extract_document_sections("scanned.pdf")
        assert result == ocr_section

    with (
        patch(
            "app.services.document_extractor._extract_pdf_with_pymupdf",
            return_value=[],
        ),
        patch(
            "app.services.document_extractor._extract_pdf_with_docling",
            return_value=[],
        ),
        patch(
            "app.services.document_extractor._extract_pdf_with_ocr",
            return_value=[],
        ),
    ):
        with pytest.raises(ValueError, match="No readable text"):
            extract_document_sections("empty.pdf")


def test_make_cache_key_is_deterministic_and_namespaced():
    k1 = cache.make_cache_key("knowledge_qa", "what is ielts", 5, None)
    k2 = cache.make_cache_key("knowledge_qa", "what is ielts", 5, None)
    k3 = cache.make_cache_key("knowledge_qa", "different question", 5, None)
    assert k1 == k2
    assert k1 != k3
    assert k1.startswith("edufin:knowledge_qa:")


@pytest.mark.asyncio
async def test_redis_cache_roundtrip_and_fail_open():
    store: dict[str, str] = {}

    class FakeRedis:
        async def get(self, key: str):
            return store.get(key)

        async def set(self, key: str, value: str, ex: int | None = None):
            store[key] = value

        async def delete(self, key: str):
            store.pop(key, None)

        async def scan_iter(self, match: str):
            prefix = match.rstrip("*")
            for k in list(store.keys()):
                if k.startswith(prefix):
                    yield k

    with patch("app.core.cache.get_redis_client", new=AsyncMock(return_value=FakeRedis())):
        assert await cache.cache_set_json("edufin:test:1", {"ok": True}, ttl_seconds=60)
        assert await cache.cache_get_json("edufin:test:1") == {"ok": True}
        assert await cache.cache_delete_pattern("edufin:test:*") == 1
        assert await cache.cache_get_json("edufin:test:1") is None

    with patch("app.core.cache.get_redis_client", new=AsyncMock(return_value=None)):
        assert await cache.cache_get_json("edufin:test:missing") is None
        assert await cache.cache_set_json("edufin:test:missing", {"x": 1}) is False


@pytest.mark.asyncio
async def test_langchain_retriever_and_prompt_templates():
    chunk_id = uuid4()
    doc_id = uuid4()
    fake_chunks = [
        {
            "chunk_id": chunk_id,
            "document_id": doc_id,
            "filename": "policy.pdf",
            "page_number": 2,
            "rrf_score": 0.032,
            "semantic_score": 0.81,
            "bm25_score": 3.4,
            "content": "Minimum IELTS score is 6.5 overall.",
        }
    ]
    retriever = EduFinHybridRetriever(db=SimpleNamespace(), top_k=3)

    with patch(
        "app.services.langchain_rag.retrieve_hybrid_chunks",
        new=AsyncMock(return_value=fake_chunks),
    ):
        docs = await retriever.ainvoke("IELTS requirement")

    assert len(docs) == 1
    assert isinstance(docs[0], LCDocument)
    assert docs[0].metadata["filename"] == "policy.pdf"

    context, source_map = documents_to_source_context(docs)
    assert "[S1]" in context
    assert source_map["S1"]["chunk_id"] == str(chunk_id)

    rag_messages = build_rag_prompt_template("System rule").format_messages(
        question="What is the IELTS requirement?",
        context=context,
    )
    assert len(rag_messages) == 2
    assert "What is the IELTS requirement?" in rag_messages[1].content

    policy_messages = build_policy_analysis_prompt_template().format_messages(
        student_context="{}",
        comparisons_json="[]",
        policies_json="[]",
        policy_excerpts="None",
    )
    assert len(policy_messages) == 2


@pytest.mark.asyncio
async def test_analyze_lender_policies_llm_and_deterministic_fallback():
    student_id = uuid4()
    product_id = uuid4()
    fake_student = SimpleNamespace(
        nationality="India",
        country_of_residence="India",
    )
    fake_policy = SimpleNamespace(
        policy_version="v1.0",
        title="Co-applicant rule",
        summary="Indian co-applicant with steady income required.",
        eligible_nationality="India",
        requires_co_applicant=True,
        requires_collateral=False,
        last_verified_at=None,
    )
    fake_product = SimpleNamespace(
        id=product_id,
        name="Global Study Loan",
        collateral_required=False,
        co_applicant_required=True,
        moratorium_months=12,
        policies=[fake_policy],
    )
    fake_comparison_response = SimpleNamespace(
        comparisons=[
            SimpleNamespace(
                loan_product_id=product_id,
                lender_name="EduBank",
                product_name="Global Study Loan",
                currency="EUR",
                status="needs_review",
                estimated_emi_min=Decimal("300.00"),
                estimated_emi_max=Decimal("340.00"),
                summary="Co-applicant required",
            )
        ]
    )

    class FakeResult:
        def scalars(self):
            return self

        def unique(self):
            return self

        def all(self):
            return [fake_product]

    fake_db = SimpleNamespace(
        get=AsyncMock(return_value=fake_student),
        execute=AsyncMock(return_value=FakeResult()),
    )

    fake_llm_ok = SimpleNamespace(
        generate_json=AsyncMock(
            return_value=json.dumps(
                {
                    "summary": "EduBank offers a potential loan requiring a co-applicant.",
                    "key_conditions": ["Co-applicant required"],
                    "risks_and_caveats": ["Policy v1.0 lacks verification timestamp"],
                    "recommended_documents": ["Co-applicant income proof"],
                }
            )
        )
    )

    with (
        patch(
            "app.services.lender_policy_analysis.compare_student_loans",
            new=AsyncMock(return_value=(fake_comparison_response, None)),
        ),
        patch(
            "app.services.langchain_rag.retrieve_hybrid_chunks",
            new=AsyncMock(return_value=[]),
        ),
    ):
        res, err = await analyze_lender_policies(
            db=fake_db,
            student_id=student_id,
            provider=fake_llm_ok,
        )
        assert err is None
        assert res.analysis_mode == "llm_rag"
        assert res.referenced_products == ["EduBank — Global Study Loan"]

        fake_llm_down = SimpleNamespace(
            generate_json=AsyncMock(side_effect=LLMProviderError("Offline"))
        )
        fallback_res, err = await analyze_lender_policies(
            db=fake_db,
            student_id=student_id,
            provider=fake_llm_down,
        )
        assert err is None
        assert fallback_res.analysis_mode == "deterministic_fallback"
        assert any("co-applicant" in c.lower() for c in fallback_res.key_conditions)
        assert any("verification timestamp" in r.lower() for r in fallback_res.risks_and_caveats)
