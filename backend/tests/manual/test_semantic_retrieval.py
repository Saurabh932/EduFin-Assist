
import asyncio
from uuid import UUID

from app.db.session import AsyncSessionLocal
from app.services.knowledge_retrieval import retrieve_semantic_chunks


# Existing four-page sample PDF already indexed in PostgreSQL and Qdrant.
DOCUMENT_ID = UUID("8c2682e6-2e6a-4e5b-9c0a-262b3c3900e1")


async def main():
    print("Starting semantic retrieval test...\n")

    query = (
        "Student academic background, educational qualifications, "
        "and personal profile details"
    )

    async with AsyncSessionLocal() as db:
        results = await retrieve_semantic_chunks(
            db=db,
            query=query,
            limit=5,
            document_id=DOCUMENT_ID,
        )

    print(f"Query: {query}")
    print(f"Retrieved chunks: {len(results)}\n")

    for index, result in enumerate(results, start=1):
        print("=" * 70)
        print(f"Result #{index}")
        print(f"Filename: {result['filename']}")
        print(f"Chunk ID: {result['chunk_id']}")
        print(f"Page: {result['page_number']}")
        print(f"Chunk index: {result['chunk_index']}")
        print(f"Token count: {result['token_count']}")
        print(f"Similarity score: {result['score']:.4f}")
        print("\nContent:")
        print(result["content"][:500])
        print()

    assert results, "No semantic retrieval results were returned."

    assert all(result["content"].strip() for result in results), (
        "A retrieved chunk has empty content."
    )

    assert all(result["filename"] for result in results), (
        "A retrieved chunk has no source filename."
    )

    assert all(result["document_id"] == str(DOCUMENT_ID) for result in results), (
        "A result belongs to an unexpected document."
    )

    scores = [result["score"] for result in results]
    assert scores == sorted(scores, reverse=True), (
        "Results are not ordered by descending similarity score."
    )

    print("=" * 70)
    print("All semantic retrieval checks passed!")


if __name__ == "__main__":
    asyncio.run(main())
