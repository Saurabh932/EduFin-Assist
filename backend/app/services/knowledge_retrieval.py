
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import KnowledgeDocumentStatus
from app.models.knowledge_chunk import KnowledgeChunk
from app.models.knowledge_document import KnowledgeDocument
from app.services.vector_store import search_similar_chunks


async def retrieve_semantic_chunks(
    db: AsyncSession,
    query: str,
    limit: int = 5,
    document_id: UUID | None = None,
) -> list[dict[str, Any]]:
    """
    Retrieve relevant knowledge chunks using semantic similarity.

    Retrieval flow:
    1. Search Qdrant using the query embedding.
    2. Extract the matching PostgreSQL chunk IDs.
    3. Fetch authoritative chunk content from PostgreSQL.
    4. Exclude chunks whose parent document is not indexed.
    5. Restore the original Qdrant ranking.

    PostgreSQL is the source of truth.
    Qdrant is used only for similarity search.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if limit <= 0:
        raise ValueError("Limit must be greater than zero.")

    # Step 1: Find semantically similar chunks in Qdrant.
    search_results = await search_similar_chunks(
        query=query.strip(),
        limit=limit,
        document_id=document_id,
    )

    if not search_results:
        return []

    # Step 2: Extract valid chunk UUIDs and retain their scores.
    ranked_chunks: list[tuple[UUID, float]] = []

    for result in search_results:
        chunk_id = result.get("chunk_id")

        if not chunk_id:
            continue

        try:
            parsed_chunk_id = UUID(str(chunk_id))
        except (ValueError, TypeError, AttributeError):
            continue

        ranked_chunks.append(
            (parsed_chunk_id, float(result["score"]))
        )

    if not ranked_chunks:
        return []

    chunk_ids = [chunk_id for chunk_id, _ in ranked_chunks]

    # Step 3: Fetch authoritative chunk content and document details.
    statement = (
        select(KnowledgeChunk, KnowledgeDocument)
        .join(
            KnowledgeDocument,
            KnowledgeChunk.document_id == KnowledgeDocument.id,
        )
        .where(
            KnowledgeChunk.id.in_(chunk_ids),
            KnowledgeDocument.status == KnowledgeDocumentStatus.INDEXED,
        )
    )

    if document_id is not None:
        statement = statement.where(
            KnowledgeChunk.document_id == document_id
        )

    db_result = await db.execute(statement)
    rows = db_result.all()

    # Step 4: Build a lookup for the PostgreSQL records.
    chunks_by_id = {
        chunk.id: (chunk, document)
        for chunk, document in rows
    }

    # Step 5: Restore Qdrant's original ranking.
    retrieved_chunks = []

    for chunk_id, score in ranked_chunks:
        record = chunks_by_id.get(chunk_id)

        # Ignore stale Qdrant references without a valid indexed DB record.
        if record is None:
            continue

        chunk, document = record

        retrieved_chunks.append(
            {
                "chunk_id": str(chunk.id),
                "document_id": str(chunk.document_id),
                "filename": document.original_filename,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "page_number": chunk.page_number,
                "token_count": chunk.token_count,
                "score": score,
                "source_metadata": chunk.source_metadata,
            }
        )

    return retrieved_chunks
