
import re
from typing import Any
from uuid import UUID

from rank_bm25 import BM25Okapi
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import KnowledgeDocumentStatus
from app.models.knowledge_chunk import KnowledgeChunk
from app.models.knowledge_document import KnowledgeDocument
from app.services.knowledge_retrieval import retrieve_semantic_chunks


RRF_K = 60


def tokenize_text(text: str) -> list[str]:
    """
    Convert text into lowercase word tokens.

    Keeps Unicode letters and numbers, so names and non-English
    text are not unnecessarily discarded.
    """
    return re.findall(r"\w+", text.lower(), flags=re.UNICODE)


async def retrieve_bm25_chunks(
    db: AsyncSession,
    query: str,
    limit: int = 10,
    document_id: UUID | None = None,
) -> list[dict[str, Any]]:
    """
    Retrieve knowledge chunks using BM25 keyword relevance.

    The searchable corpus contains chunks belonging only to
    successfully indexed knowledge documents.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if limit <= 0:
        raise ValueError("Limit must be greater than zero.")

    query_tokens = tokenize_text(query)

    if not query_tokens:
        return []

    # Load the searchable knowledge corpus from PostgreSQL.
    statement = (
        select(KnowledgeChunk, KnowledgeDocument)
        .join(
            KnowledgeDocument,
            KnowledgeChunk.document_id == KnowledgeDocument.id,
        )
        .where(
            KnowledgeDocument.status == KnowledgeDocumentStatus.INDEXED
        )
    )

    if document_id is not None:
        statement = statement.where(
            KnowledgeChunk.document_id == document_id
        )

    result = await db.execute(statement)
    rows = result.all()

    if not rows:
        return []

    # Tokenize every chunk to create the BM25 corpus.
    tokenized_corpus = [
        tokenize_text(chunk.content)
        for chunk, _ in rows
    ]

    # Ignore empty chunks.
    valid_indices = [
        index
        for index, tokens in enumerate(tokenized_corpus)
        if tokens
    ]

    if not valid_indices:
        return []

    filtered_corpus = [
        tokenized_corpus[index]
        for index in valid_indices
    ]

    bm25 = BM25Okapi(filtered_corpus)

    # Calculate BM25 relevance scores for every chunk.
    scores = bm25.get_scores(query_tokens)

    ranked_results = []

    for corpus_index, score in enumerate(scores):
        if score <= 0:
            continue

        original_index = valid_indices[corpus_index]
        chunk, document = rows[original_index]

        ranked_results.append(
            {
                "chunk_id": str(chunk.id),
                "document_id": str(chunk.document_id),
                "filename": document.original_filename,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "page_number": chunk.page_number,
                "token_count": chunk.token_count,
                "bm25_score": float(score),
                "source_metadata": chunk.source_metadata,
            }
        )

    ranked_results.sort(
        key=lambda item: item["bm25_score"],
        reverse=True,
    )

    return ranked_results[:limit]


async def retrieve_hybrid_chunks(
    db: AsyncSession,
    query: str,
    limit: int = 5,
    document_id: UUID | None = None,
    candidate_limit: int = 10,
) -> list[dict[str, Any]]:
    """
    Combine semantic and BM25 retrieval using Reciprocal Rank Fusion.

    Both retrieval methods contribute rankings.
    RRF combines those rankings without comparing their raw scores.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if limit <= 0:
        raise ValueError("Limit must be greater than zero.")

    if candidate_limit <= 0:
        raise ValueError("Candidate limit must be greater than zero.")

    query = query.strip()

    # Retrieve candidates independently from both search methods.
    semantic_results = await retrieve_semantic_chunks(
        db=db,
        query=query,
        limit=candidate_limit,
        document_id=document_id,
    )

    bm25_results = await retrieve_bm25_chunks(
        db=db,
        query=query,
        limit=candidate_limit,
        document_id=document_id,
    )

    # Each chunk is stored once, regardless of how many retrievers found it.
    combined: dict[str, dict[str, Any]] = {}

    # Add semantic rankings.
    for rank, result in enumerate(semantic_results, start=1):
        chunk_id = result["chunk_id"]

        combined[chunk_id] = {
            **result,
            "semantic_score": result["score"],
            "bm25_score": None,
            "rrf_score": 1 / (RRF_K + rank),
        }

    # Add BM25 rankings and combine RRF contributions.
    for rank, result in enumerate(bm25_results, start=1):
        chunk_id = result["chunk_id"]
        rrf_contribution = 1 / (RRF_K + rank)

        if chunk_id in combined:
            combined[chunk_id]["bm25_score"] = result["bm25_score"]
            combined[chunk_id]["rrf_score"] += rrf_contribution
        else:
            combined[chunk_id] = {
                **result,
                "semantic_score": None,
                "score": None,
                "rrf_score": rrf_contribution,
            }

    # Highest combined RRF score comes first.
    ranked_results = sorted(
        combined.values(),
        key=lambda item: item["rrf_score"],
        reverse=True,
    )

    return ranked_results[:limit]
