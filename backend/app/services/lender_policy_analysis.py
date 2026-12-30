"""LLM-assisted lender policy analysis grounded in deterministic loan data & RAG.

Deterministic EMI/fee comparisons remain the single source of truth for numbers.
This service layers policy condition summaries, caveats, and document checklists
on top, falling back deterministically if Ollama or RAG is unavailable.
"""

from __future__ import annotations

import json
import logging
import uuid
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.loan_product import LoanProduct
from app.models.student import Student
from app.services.financial_intelligence import compare_student_loans
from app.services.langchain_rag import (
    EduFinHybridRetriever,
    build_policy_analysis_prompt_template,
)
from app.services.llm_provider import LLMProviderError, OllamaProvider

logger = logging.getLogger("edufin.policy_analysis")

POLICY_DISCLAIMER = (
    "Decision support only. Numeric estimates come from deterministic loan "
    "calculators; lender policies must be verified with the lender before advising."
)


class LenderPolicyAnalysisOutput(BaseModel):
    summary: str = Field(min_length=1)
    key_conditions: list[str] = Field(default_factory=list)
    risks_and_caveats: list[str] = Field(default_factory=list)
    recommended_documents: list[str] = Field(default_factory=list)


class LenderPolicyAnalysisResult(BaseModel):
    student_id: uuid.UUID
    analysis_mode: str  # "llm_rag" or "deterministic_fallback"
    summary: str
    key_conditions: list[str]
    risks_and_caveats: list[str]
    recommended_documents: list[str]
    referenced_products: list[str]
    rag_excerpt_count: int
    disclaimer: str = POLICY_DISCLAIMER


def _build_deterministic_fallback(
    student_id: uuid.UUID,
    comparisons: list[Any],
    products: list[LoanProduct],
    rag_excerpt_count: int,
) -> LenderPolicyAnalysisResult:
    product_names = [f"{c.lender_name} — {c.product_name}" for c in comparisons[:5]]
    key_conditions: list[str] = []
    risks: list[str] = []
    docs: set[str] = {"Admission offer letter", "Academic transcripts", "Valid passport"}

    for product in products[:5]:
        if product.collateral_required:
            key_conditions.append(
                f"{product.name} requires collateral security."
            )
            docs.add("Collateral valuation / ownership documents")
        if product.co_applicant_required:
            key_conditions.append(
                f"{product.name} requires a co-applicant."
            )
            docs.add("Co-applicant income proof and bank statements")
        for policy in product.policies or []:
            detail = policy.summary or policy.title
            if detail:
                version = policy.policy_version or "unversioned"
                key_conditions.append(
                    f"{product.name} ({version}): {detail}"
                )
            if not policy.last_verified_at:
                version = policy.policy_version or "unversioned"
                risks.append(
                    f"Policy {version} for {product.name} has no verification timestamp."
                )

    needs_review_count = sum(1 for c in comparisons if c.status == "needs_review")
    if needs_review_count > 0:
        risks.append(
            f"{needs_review_count} matched loan product(s) require manual counsellor review."
        )

    summary = (
        f"Evaluated {len(comparisons)} loan product(s) deterministically. "
        f"{sum(1 for c in comparisons if c.status == 'potential_match')} potential match(es) "
        f"and {needs_review_count} item(s) requiring review."
    )

    return LenderPolicyAnalysisResult(
        student_id=student_id,
        analysis_mode="deterministic_fallback",
        summary=summary,
        key_conditions=key_conditions[:8],
        risks_and_caveats=risks[:8],
        recommended_documents=sorted(docs),
        referenced_products=product_names,
        rag_excerpt_count=rag_excerpt_count,
    )


async def analyze_lender_policies(
    db: AsyncSession,
    student_id: uuid.UUID,
    loan_amount: Decimal | None = None,
    currency: str | None = None,
    tenure_months: int | None = None,
    target_country: str | None = None,
    provider: OllamaProvider | None = None,
) -> tuple[LenderPolicyAnalysisResult | None, str | None]:
    student = await db.get(Student, student_id)
    if student is None:
        return None, "student"

    comparison_res, err = await compare_student_loans(
        db=db,
        student_id=student_id,
        requested_amount=loan_amount,
        requested_currency=currency,
        requested_tenure_months=tenure_months,
        target_country=target_country,
    )
    if err:
        return None, err

    comparisons = comparison_res.comparisons
    product_ids = [c.loan_product_id for c in comparisons[:5]]

    products: list[LoanProduct] = []
    if product_ids:
        result = await db.execute(
            select(LoanProduct)
            .options(selectinload(LoanProduct.lender), selectinload(LoanProduct.policies))
            .where(LoanProduct.id.in_(product_ids))
        )
        products = list(result.scalars().unique().all())

    # Retrieve optional knowledge-base policy excerpts via LangChain retriever.
    rag_excerpts: list[str] = []
    try:
        retriever = EduFinHybridRetriever(db=db, top_k=3)
        query_terms = [
            "education loan policy collateral co-applicant moratorium fees",
            target_country or student.country_of_residence or "",
        ]
        docs = await retriever.ainvoke(" ".join(query_terms).strip())
        rag_excerpts = [
            f"[{d.metadata.get('filename')}] {d.page_content[:500]}" for d in docs
        ]
    except Exception as exc:
        logger.debug("RAG policy excerpt retrieval unavailable: %s", exc)

    if not comparisons:
        return (
            _build_deterministic_fallback(student_id, comparisons, products, len(rag_excerpts)),
            None,
        )

    # Prepare compact, grounded inputs for LangChain prompt template.
    student_context = json.dumps(
        {
            "nationality": student.nationality,
            "country_of_residence": student.country_of_residence,
            "target_country": target_country,
            "requested_amount": str(loan_amount) if loan_amount is not None else None,
            "requested_currency": currency,
            "requested_tenure_months": tenure_months,
        }
    )
    comparisons_payload = [
        {
            "lender": c.lender_name,
            "product": c.product_name,
            "currency": c.currency,
            "status": c.status,
            "estimated_emi_min": str(c.estimated_emi_min) if c.estimated_emi_min is not None else None,
            "estimated_emi_max": str(c.estimated_emi_max) if c.estimated_emi_max is not None else None,
            "summary": c.summary,
        }
        for c in comparisons[:5]
    ]
    policies_payload = [
        {
            "product": p.name,
            "collateral_required": p.collateral_required,
            "co_applicant_required": p.co_applicant_required,
            "moratorium_months": p.moratorium_months,
            "policies": [
                {
                    "version": pol.policy_version,
                    "title": pol.title,
                    "summary": pol.summary,
                    "eligible_nationality": pol.eligible_nationality,
                    "requires_co_applicant": pol.requires_co_applicant,
                    "requires_collateral": pol.requires_collateral,
                    "verified": pol.last_verified_at is not None,
                }
                for pol in (p.policies or [])
            ],
        }
        for p in products
    ]

    prompt_template = build_policy_analysis_prompt_template()
    messages = prompt_template.format_messages(
        student_context=student_context,
        comparisons_json=json.dumps(comparisons_payload, indent=2),
        policies_json=json.dumps(policies_payload, indent=2),
        policy_excerpts="\n---\n".join(rag_excerpts) if rag_excerpts else "None indexed.",
    )
    system_prompt = messages[0].content
    user_prompt = messages[1].content

    llm = provider or OllamaProvider()
    try:
        raw = await llm.generate_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_schema=LenderPolicyAnalysisOutput.model_json_schema(),
        )
        parsed = LenderPolicyAnalysisOutput.model_validate_json(raw)
        return (
            LenderPolicyAnalysisResult(
                student_id=student_id,
                analysis_mode="llm_rag",
                summary=parsed.summary,
                key_conditions=parsed.key_conditions,
                risks_and_caveats=parsed.risks_and_caveats,
                recommended_documents=parsed.recommended_documents,
                referenced_products=[
                    f"{c.lender_name} — {c.product_name}" for c in comparisons[:5]
                ],
                rag_excerpt_count=len(rag_excerpts),
            ),
            None,
        )
    except (LLMProviderError, ValueError, TypeError) as exc:
        logger.warning(
            "LLM lender policy analysis unavailable; using deterministic fallback: %s",
            exc,
        )
        return (
            _build_deterministic_fallback(
                student_id, comparisons, products, len(rag_excerpts)
            ),
            None,
        )
