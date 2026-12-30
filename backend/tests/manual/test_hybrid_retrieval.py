
import asyncio
from uuid import UUID

from app.db.session import AsyncSessionLocal
from app.services.hybrid_retrieval import (
    retrieve_bm25_chunks,
    retrieve_hybrid_chunks,
)


DOCUMENT_ID = UUID("8c2682e6-2e6a-4e5b-9c0a-262b3c3900e1")


async def main():
    print("Starting hybrid retrieval tests...\n")

    async with AsyncSessionLocal() as db:

        # Test 1: Exact keyword / financial information.
        keyword_query = "INR 22,00,000 education budget"

        print("=" * 70)
        print("TEST 1: BM25 KEYWORD RETRIEVAL")
        print("=" * 70)
        print(f"Query: {keyword_query}\n")

        bm25_results = await retrieve_bm25_chunks(
            db=db,
            query=keyword_query,
            limit=5,
            document_id=DOCUMENT_ID,
        )

        print(f"BM25 results: {len(bm25_results)}\n")

        for index, result in enumerate(bm25_results, start=1):
            print(f"Result #{index}")
            print(f"Filename: {result['filename']}")
            print(f"Page: {result['page_number']}")
            print(f"BM25 score: {result['bm25_score']:.4f}")
            print(f"Content: {result['content'][:300]}")
            print("-" * 70)

        assert bm25_results, "BM25 did not return any matching chunks."

        assert any(
            "22" in result["content"]
            for result in bm25_results
        ), "Expected financial figure was not found in BM25 results."

        # Test 2: Combined semantic and keyword retrieval.
        hybrid_query = (
            "What is the student's educational background "
            "and preferred study budget?"
        )

        print("\n" + "=" * 70)
        print("TEST 2: HYBRID RETRIEVAL")
        print("=" * 70)
        print(f"Query: {hybrid_query}\n")

        hybrid_results = await retrieve_hybrid_chunks(
            db=db,
            query=hybrid_query,
            limit=5,
            document_id=DOCUMENT_ID,
            candidate_limit=10,
        )

        print(f"Hybrid results: {len(hybrid_results)}\n")

        for index, result in enumerate(hybrid_results, start=1):
            print(f"Result #{index}")
            print(f"Filename: {result['filename']}")
            print(f"Page: {result['page_number']}")
            print(f"Semantic score: {result['semantic_score']}")
            print(f"BM25 score: {result['bm25_score']}")
            print(f"RRF score: {result['rrf_score']:.6f}")
            print(f"Content: {result['content'][:300]}")
            print("-" * 70)

        assert hybrid_results, "Hybrid retrieval returned no results."

        # Validate unique chunks.
        chunk_ids = [
            result["chunk_id"]
            for result in hybrid_results
        ]

        assert len(chunk_ids) == len(set(chunk_ids)), (
            "Duplicate chunks found in hybrid results."
        )

        # Validate descending RRF ranking.
        rrf_scores = [
            result["rrf_score"]
            for result in hybrid_results
        ]

        assert rrf_scores == sorted(rrf_scores, reverse=True), (
            "Hybrid results are not ordered by RRF score."
        )

        # Validate source information and content.
        assert all(
            result["content"].strip()
            and result["filename"]
            and result["document_id"] == str(DOCUMENT_ID)
            for result in hybrid_results
        ), "A hybrid result is missing required source information."

    print("\n" + "=" * 70)
    print("ALL HYBRID RETRIEVAL TESTS PASSED!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
