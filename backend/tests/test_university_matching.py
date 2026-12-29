
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.services.university_matching import (
    STATUS_PRIORITY,
    match_student_with_programmes,
    unresolved_count,
)


def test_eligibility_status_priority():
    assert STATUS_PRIORITY["eligible"] < STATUS_PRIORITY["needs_review"]
    assert STATUS_PRIORITY["needs_review"] < STATUS_PRIORITY["not_eligible"]


def test_unresolved_count_counts_groups_and_requirements():
    eligibility = SimpleNamespace(
        categories=[
            SimpleNamespace(
                groups=[
                    SimpleNamespace(
                        status="needs_review",
                        requirements=[
                            SimpleNamespace(status="needs_review"),
                            SimpleNamespace(status="eligible"),
                        ],
                    ),
                    SimpleNamespace(
                        status="eligible",
                        requirements=[
                            SimpleNamespace(status="needs_review"),
                        ],
                    ),
                ]
            )
        ]
    )

    assert unresolved_count(eligibility) == 3


@pytest.mark.asyncio
async def test_matching_requires_currency_with_maximum_tuition():
    db = AsyncMock()
    db.get.return_value = SimpleNamespace(id=uuid4())

    with pytest.raises(
        ValueError,
        match="tuition_currency is required",
    ):
        await match_student_with_programmes(
            db=db,
            student_id=uuid4(),
            max_tuition_fee=Decimal("20000"),
            tuition_currency=None,
        )

    db.execute.assert_not_called()
