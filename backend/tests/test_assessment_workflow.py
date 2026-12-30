from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.assessment import AssessmentCreateRequest
from app.services.assessment_workflow import build_assessment_graph


def test_assessment_request_requires_currency_with_loan_amount():
    with pytest.raises(ValidationError):
        AssessmentCreateRequest(
            student_id=uuid4(),
            capabilities=["finance"],
            loan_amount=Decimal("25000"),
            loan_currency=None,
        )


@pytest.mark.asyncio
async def test_langgraph_workflow_runs_multiple_nodes_and_skips_unrequested():
    student_id = uuid4()
    fake_student = SimpleNamespace(
        first_name="Aarav",
        last_name="Mehta",
        nationality="India",
        country_of_residence="India",
    )
    fake_db = SimpleNamespace(get=AsyncMock(return_value=fake_student))

    fake_uni = SimpleNamespace(total_matches=1, matches=[
        SimpleNamespace(
            rank=1,
            eligibility=SimpleNamespace(
                programme_id=uuid4(),
                programme_name="MSc CS",
                university_name="Demo Uni",
                status="eligible",
                summary="All good",
            ),
        )
    ])
    fake_sch = SimpleNamespace(total=1, matches=[
        SimpleNamespace(
            scholarship_id=uuid4(),
            scholarship_name="Demo Grant",
            provider_name="Demo Org",
            status="eligible",
            summary="Eligible",
        )
    ])
    fake_fin = SimpleNamespace(total=1, comparisons=[
        SimpleNamespace(
            loan_product_id=uuid4(),
            product_name="Demo Loan",
            lender_name="Demo Bank",
            currency="EUR",
            status="potential_match",
            estimated_emi_min=Decimal("300.00"),
            estimated_emi_max=Decimal("320.00"),
            summary="Good fit",
        )
    ])

    fake_policy = SimpleNamespace(
        analysis_mode="deterministic_fallback",
        model_dump=lambda mode="json": {
            "analysis_mode": "deterministic_fallback",
            "summary": "Evaluated 1 loan product deterministically.",
        },
    )

    with (
        patch(
            "app.services.assessment_workflow.match_student_with_programmes",
            new=AsyncMock(return_value=(fake_uni, None)),
        ),
        patch(
            "app.services.assessment_workflow.match_student_scholarships",
            new=AsyncMock(return_value=(fake_sch, None)),
        ),
        patch(
            "app.services.assessment_workflow.compare_student_loans",
            new=AsyncMock(return_value=(fake_fin, None)),
        ),
        patch(
            "app.services.lender_policy_analysis.analyze_lender_policies",
            new=AsyncMock(return_value=(fake_policy, None)),
        ),
    ):
        graph = build_assessment_graph(fake_db)
        final = await graph.ainvoke(
            {
                "student_id": student_id,
                "student_name": "",
                "capabilities": ["university", "scholarship", "finance"],
                "knowledge_question": None,
                "loan_amount": Decimal("25000"),
                "loan_currency": "EUR",
                "loan_tenure_months": 120,
                "results": {},
                "warnings": [],
                "errors": [],
                "events": [],
                "requires_human_review": False,
                "final_status": "running",
            }
        )

    assert final["final_status"] == "completed"
    assert final["requires_human_review"] is False
    assert final["results"]["university"]["eligible"] == 1
    assert final["results"]["scholarship"]["eligible"] == 1
    assert final["results"]["finance"]["potential_match"] == 1
    assert final["errors"] == []
    events_by_node = {e["node_name"]: e["status"] for e in final["events"]}
    assert events_by_node["knowledge_retrieval"] == "skipped"


@pytest.mark.asyncio
async def test_langgraph_workflow_handles_partial_failure_gracefully():
    student_id = uuid4()
    fake_student = SimpleNamespace(
        first_name="Aarav",
        last_name="Mehta",
        nationality="India",
        country_of_residence="India",
    )
    fake_db = SimpleNamespace(get=AsyncMock(return_value=fake_student))

    fake_sch = SimpleNamespace(total=0, matches=[])

    with (
        patch(
            "app.services.assessment_workflow.match_student_with_programmes",
            new=AsyncMock(side_effect=RuntimeError("DB timeout")),
        ),
        patch(
            "app.services.assessment_workflow.match_student_scholarships",
            new=AsyncMock(return_value=(fake_sch, None)),
        ),
    ):
        graph = build_assessment_graph(fake_db)
        final = await graph.ainvoke(
            {
                "student_id": student_id,
                "student_name": "",
                "capabilities": ["university", "scholarship"],
                "knowledge_question": None,
                "loan_amount": None,
                "loan_currency": None,
                "loan_tenure_months": None,
                "results": {},
                "warnings": [],
                "errors": [],
                "events": [],
                "requires_human_review": False,
                "final_status": "running",
            }
        )

    assert final["final_status"] == "awaiting_review"
    assert final["requires_human_review"] is True
    assert len(final["errors"]) == 1
    assert final["errors"][0]["node"] == "university_matching"
    assert "scholarship" in final["results"]
