"""LangGraph stateful assessment workflow orchestrator (Feature 6).

Coordinates existing EduFin Assist services without duplicating business logic:
- university matching (Feature 3)
- scholarship matching (Feature 4)
- financial loan comparison (Feature 5)
- optional grounded knowledge QA (Feature 2)

Uses explicit conditional routing, partial-failure capture, event logging,
and a human-review gate before final approval.
"""

import time
import uuid
from decimal import Decimal
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.assessment import Assessment, WorkflowEvent
from app.models.student import Student
from app.services.financial_intelligence import compare_student_loans
from app.services.scholarship_eligibility import match_student_scholarships
from app.services.university_matching import match_student_with_programmes


class AssessmentState(TypedDict):
    student_id: uuid.UUID
    student_name: str
    capabilities: list[str]
    knowledge_question: str | None
    loan_amount: Decimal | None
    loan_currency: str | None
    loan_tenure_months: int | None
    results: dict[str, Any]
    warnings: list[str]
    errors: list[dict[str, str]]
    events: list[dict[str, Any]]
    requires_human_review: bool
    final_status: str


def _record_event(
    state: AssessmentState,
    node_name: str,
    status: str,
    message: str,
    duration_ms: int,
) -> None:
    state["events"].append(
        {
            "node_name": node_name,
            "status": status,
            "message": message,
            "duration_ms": duration_ms,
        }
    )


def build_assessment_graph(db: AsyncSession):
    """Compile a LangGraph StateGraph bound to the current async DB session."""

    async def load_profile_node(state: AssessmentState) -> AssessmentState:
        t0 = time.perf_counter()
        student = await db.get(Student, state["student_id"])
        if student is None:
            raise ValueError("Student not found.")
        state["student_name"] = f"{student.first_name} {student.last_name}"
        if not student.nationality:
            state["warnings"].append("Student nationality is missing.")
        if not student.country_of_residence:
            state["warnings"].append("Student country of residence is missing.")
        _record_event(
            state,
            "load_profile",
            "completed",
            f"Loaded profile for {state['student_name']}.",
            int((time.perf_counter() - t0) * 1000),
        )
        return state

    async def university_node(state: AssessmentState) -> AssessmentState:
        t0 = time.perf_counter()
        if "university" not in state["capabilities"]:
            _record_event(state, "university_matching", "skipped", "Not requested.", 0)
            return state
        try:
            response, err = await match_student_with_programmes(
                db=db,
                student_id=state["student_id"],
            )
            if err:
                raise RuntimeError(f"University matching failed: {err}")
            matches = response.matches
            counts = {
                "total": response.total_matches,
                "eligible": sum(1 for m in matches if m.eligibility.status == "eligible"),
                "needs_review": sum(
                    1 for m in matches if m.eligibility.status == "needs_review"
                ),
                "not_eligible": sum(
                    1 for m in matches if m.eligibility.status == "not_eligible"
                ),
                "top_matches": [
                    {
                        "rank": m.rank,
                        "programme_id": str(m.eligibility.programme_id),
                        "programme_name": m.eligibility.programme_name,
                        "university_name": m.eligibility.university_name,
                        "status": m.eligibility.status,
                        "summary": m.eligibility.summary,
                    }
                    for m in matches[:5]
                ],
            }
            state["results"]["university"] = counts
            if counts["needs_review"] > 0:
                state["warnings"].append(
                    f"{counts['needs_review']} university programme(s) need review."
                )
            _record_event(
                state,
                "university_matching",
                "completed",
                f"Evaluated {counts['total']} programmes ({counts['eligible']} eligible).",
                int((time.perf_counter() - t0) * 1000),
            )
        except Exception as exc:
            state["errors"].append(
                {"node": "university_matching", "error": str(exc)}
            )
            _record_event(
                state,
                "university_matching",
                "failed",
                str(exc),
                int((time.perf_counter() - t0) * 1000),
            )
        return state

    async def scholarship_node(state: AssessmentState) -> AssessmentState:
        t0 = time.perf_counter()
        if "scholarship" not in state["capabilities"]:
            _record_event(state, "scholarship_matching", "skipped", "Not requested.", 0)
            return state
        try:
            response, err = await match_student_scholarships(
                db=db,
                student_id=state["student_id"],
            )
            if err:
                raise RuntimeError(f"Scholarship matching failed: {err}")
            matches = response.matches
            counts = {
                "total": response.total,
                "eligible": sum(1 for m in matches if m.status == "eligible"),
                "needs_review": sum(1 for m in matches if m.status == "needs_review"),
                "not_eligible": sum(1 for m in matches if m.status == "not_eligible"),
                "top_matches": [
                    {
                        "scholarship_id": str(m.scholarship_id),
                        "scholarship_name": m.scholarship_name,
                        "provider_name": m.provider_name,
                        "status": m.status,
                        "summary": m.summary,
                    }
                    for m in matches[:5]
                ],
            }
            state["results"]["scholarship"] = counts
            if counts["needs_review"] > 0:
                state["warnings"].append(
                    f"{counts['needs_review']} scholarship(s) need review."
                )
            _record_event(
                state,
                "scholarship_matching",
                "completed",
                f"Evaluated {counts['total']} scholarships ({counts['eligible']} eligible).",
                int((time.perf_counter() - t0) * 1000),
            )
        except Exception as exc:
            state["errors"].append(
                {"node": "scholarship_matching", "error": str(exc)}
            )
            _record_event(
                state,
                "scholarship_matching",
                "failed",
                str(exc),
                int((time.perf_counter() - t0) * 1000),
            )
        return state

    async def finance_node(state: AssessmentState) -> AssessmentState:
        t0 = time.perf_counter()
        if "finance" not in state["capabilities"]:
            _record_event(state, "financial_comparison", "skipped", "Not requested.", 0)
            return state
        try:
            response, err = await compare_student_loans(
                db=db,
                student_id=state["student_id"],
                requested_amount=state["loan_amount"],
                requested_currency=state["loan_currency"],
                requested_tenure_months=state["loan_tenure_months"],
            )
            if err:
                raise RuntimeError(f"Loan comparison failed: {err}")
            items = response.comparisons
            summary = {
                "total": response.total,
                "potential_match": sum(1 for c in items if c.status == "potential_match"),
                "needs_review": sum(1 for c in items if c.status == "needs_review"),
                "not_match": sum(1 for c in items if c.status == "not_match"),
                "top_products": [
                    {
                        "loan_product_id": str(c.loan_product_id),
                        "product_name": c.product_name,
                        "lender_name": c.lender_name,
                        "currency": c.currency,
                        "status": c.status,
                        "estimated_emi_min": (
                            str(c.estimated_emi_min)
                            if c.estimated_emi_min is not None
                            else None
                        ),
                        "estimated_emi_max": (
                            str(c.estimated_emi_max)
                            if c.estimated_emi_max is not None
                            else None
                        ),
                        "summary": c.summary,
                    }
                    for c in items[:5]
                ],
            }
            state["results"]["finance"] = summary
            if summary["needs_review"] > 0:
                state["warnings"].append(
                    f"{summary['needs_review']} loan product(s) need review."
                )
            _record_event(
                state,
                "financial_comparison",
                "completed",
                f"Compared {summary['total']} loan products "
                f"({summary['potential_match']} potential match).",
                int((time.perf_counter() - t0) * 1000),
            )
        except Exception as exc:
            state["errors"].append(
                {"node": "financial_comparison", "error": str(exc)}
            )
            _record_event(
                state,
                "financial_comparison",
                "failed",
                str(exc),
                int((time.perf_counter() - t0) * 1000),
            )
        return state

    async def policy_analysis_node(state: AssessmentState) -> AssessmentState:
        t0 = time.perf_counter()
        if "finance" not in state["capabilities"]:
            _record_event(state, "policy_analysis", "skipped", "Finance not requested.", 0)
            return state
        try:
            from app.services.lender_policy_analysis import analyze_lender_policies

            analysis, err = await analyze_lender_policies(
                db=db,
                student_id=state["student_id"],
                loan_amount=state["loan_amount"],
                currency=state["loan_currency"],
                tenure_months=state["loan_tenure_months"],
            )
            if err:
                raise RuntimeError(f"Policy analysis failed: {err}")
            state["results"]["policy_analysis"] = analysis.model_dump(mode="json")
            _record_event(
                state,
                "policy_analysis",
                "completed",
                f"Policy analysis completed ({analysis.analysis_mode}).",
                int((time.perf_counter() - t0) * 1000),
            )
        except Exception as exc:
            state["errors"].append(
                {"node": "policy_analysis", "error": str(exc)}
            )
            _record_event(
                state,
                "policy_analysis",
                "failed",
                f"Policy analysis unavailable: {exc}",
                int((time.perf_counter() - t0) * 1000),
            )
        return state

    async def knowledge_node(state: AssessmentState) -> AssessmentState:
        t0 = time.perf_counter()
        if "knowledge" not in state["capabilities"] or not state["knowledge_question"]:
            _record_event(
                state,
                "knowledge_retrieval",
                "skipped",
                "No knowledge question supplied.",
                0,
            )
            return state
        try:
            from app.services.knowledge_qa import answer_knowledge_question

            qa_result = await answer_knowledge_question(
                question=state["knowledge_question"],
                db=db,
            )
            state["results"]["knowledge"] = {
                "question": state["knowledge_question"],
                "answer": qa_result.answer,
                "insufficient_evidence": qa_result.insufficient_evidence,
                "citation_count": len(qa_result.citations or []),
            }
            if qa_result.insufficient_evidence:
                state["warnings"].append(
                    "Knowledge assistant reported insufficient supporting evidence."
                )
            _record_event(
                state,
                "knowledge_retrieval",
                "completed",
                f"Answered with {len(qa_result.citations or [])} citation(s).",
                int((time.perf_counter() - t0) * 1000),
            )
        except Exception as exc:
            state["errors"].append(
                {"node": "knowledge_retrieval", "error": str(exc)}
            )
            _record_event(
                state,
                "knowledge_retrieval",
                "failed",
                f"Knowledge retrieval unavailable: {exc}",
                int((time.perf_counter() - t0) * 1000),
            )
        return state

    async def validate_and_gate_node(state: AssessmentState) -> AssessmentState:
        t0 = time.perf_counter()
        needs_review = bool(state["errors"] or state["warnings"])
        state["requires_human_review"] = needs_review
        state["final_status"] = "awaiting_review" if needs_review else "completed"
        _record_event(
            state,
            "validate_and_gate",
            "awaiting_review" if needs_review else "completed",
            (
                "Human review required due to warnings, unverified items, or partial failures."
                if needs_review
                else "All requested checks completed without warnings or errors."
            ),
            int((time.perf_counter() - t0) * 1000),
        )
        return state

    graph = StateGraph(AssessmentState)
    graph.add_node("load_profile", load_profile_node)
    graph.add_node("university_matching", university_node)
    graph.add_node("scholarship_matching", scholarship_node)
    graph.add_node("financial_comparison", finance_node)
    graph.add_node("policy_analysis", policy_analysis_node)
    graph.add_node("knowledge_retrieval", knowledge_node)
    graph.add_node("validate_and_gate", validate_and_gate_node)

    graph.add_edge(START, "load_profile")
    graph.add_edge("load_profile", "university_matching")
    graph.add_edge("university_matching", "scholarship_matching")
    graph.add_edge("scholarship_matching", "financial_comparison")
    graph.add_edge("financial_comparison", "policy_analysis")
    graph.add_edge("policy_analysis", "knowledge_retrieval")
    graph.add_edge("knowledge_retrieval", "validate_and_gate")
    graph.add_edge("validate_and_gate", END)

    return graph.compile()


async def run_student_assessment(
    db: AsyncSession,
    student_id: uuid.UUID,
    capabilities: list[str],
    request_notes: str | None = None,
    knowledge_question: str | None = None,
    loan_amount: Decimal | None = None,
    loan_currency: str | None = None,
    loan_tenure_months: int | None = None,
) -> tuple[Assessment | None, str | None]:
    student = await db.get(Student, student_id)
    if student is None:
        return None, "student"

    initial_state: AssessmentState = {
        "student_id": student_id,
        "student_name": f"{student.first_name} {student.last_name}",
        "capabilities": capabilities,
        "knowledge_question": knowledge_question,
        "loan_amount": loan_amount,
        "loan_currency": loan_currency,
        "loan_tenure_months": loan_tenure_months,
        "results": {},
        "warnings": [],
        "errors": [],
        "events": [],
        "requires_human_review": False,
        "final_status": "running",
    }

    compiled = build_assessment_graph(db)
    final_state = await compiled.ainvoke(initial_state)

    assessment = Assessment(
        student_id=student_id,
        status=final_state["final_status"],
        requested_capabilities=capabilities,
        request_notes=request_notes,
        knowledge_question=knowledge_question,
        loan_amount=loan_amount,
        loan_currency=loan_currency,
        loan_tenure_months=loan_tenure_months,
        results=final_state["results"],
        warnings=final_state["warnings"],
        errors=final_state["errors"],
        requires_human_review=final_state["requires_human_review"],
    )
    db.add(assessment)
    await db.flush()

    for ev in final_state["events"]:
        db.add(
            WorkflowEvent(
                assessment_id=assessment.id,
                node_name=ev["node_name"],
                status=ev["status"],
                message=ev["message"],
                duration_ms=ev["duration_ms"],
            )
        )

    await db.commit()
    await db.refresh(assessment)
    return assessment, None
