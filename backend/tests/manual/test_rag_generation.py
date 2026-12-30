import asyncio
from uuid import UUID, uuid4

from app.db.session import AsyncSessionLocal
from app.services.knowledge_qa import answer_knowledge_question


SAMPLE_DOCUMENT_ID = UUID(
    "8c2682e6-2e6a-4e5b-9c0a-262b3c3900e1"
)


async def test_supported_question():
    async with AsyncSessionLocal() as db:
        result = await answer_knowledge_question(
            db=db,
            question="What is the student's estimated education budget?",
            top_k=5,
            document_id=SAMPLE_DOCUMENT_ID,
        )

        print("\nSUPPORTED QUESTION")
        print("Answer:", result.answer)
        print("Insufficient evidence:", result.insufficient_evidence)
        print("Citations:", result.citations)

        assert result.answer
        assert result.insufficient_evidence is False
        assert len(result.citations) > 0

        for citation in result.citations:
            assert citation.source_id
            assert citation.chunk_id
            assert citation.document_id == SAMPLE_DOCUMENT_ID
            assert citation.filename


async def test_missing_document_returns_insufficient_evidence():
    async with AsyncSessionLocal() as db:
        result = await answer_knowledge_question(
            db=db,
            question="What information is available?",
            top_k=5,
            document_id=uuid4(),
        )

        print("\nMISSING DOCUMENT QUESTION")
        print("Answer:", result.answer)
        print("Insufficient evidence:", result.insufficient_evidence)

        assert result.insufficient_evidence is True
        assert result.citations == []
        assert result.answer


async def main():
    await test_supported_question()
    await test_missing_document_returns_insufficient_evidence()

    print("\nAll RAG generation tests passed.")


if __name__ == "__main__":
    asyncio.run(main())