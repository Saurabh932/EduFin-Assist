
from functools import lru_cache
from typing import Any
from uuid import UUID

from qdrant_client import AsyncQdrantClient, models

from app.core.config import settings
from app.models.knowledge_chunk import KnowledgeChunk
from app.services.embedding_service import generate_embeddings


@lru_cache(maxsize=1)
def get_qdrant_client() -> AsyncQdrantClient:
    """Return a reusable asynchronous Qdrant client."""
    return AsyncQdrantClient(url=settings.qdrant_url)


async def ensure_collection() -> None:
    """
    Create the knowledge collection if it does not already exist.

    PostgreSQL remains the source of truth.
    Qdrant is a rebuildable vector index.
    """
    client = get_qdrant_client()
    collection_name = settings.qdrant_collection_name

    exists = await client.collection_exists(
        collection_name=collection_name
    )

    if exists:
        return

    await client.create_collection(
        collection_name=collection_name,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE,
        ),
    )

    # These indexes help when filtering searches by document.
    await client.create_payload_index(
        collection_name=collection_name,
        field_name="document_id",
        field_schema=models.PayloadSchemaType.KEYWORD,
    )


async def index_chunks(chunks: list[KnowledgeChunk]) -> int:
    """
    Generate embeddings and insert knowledge chunks into Qdrant.

    The PostgreSQL chunk UUID is reused as the Qdrant point ID,
    making indexing idempotent for the same chunk records.
    """
    if not chunks:
        return 0

    await ensure_collection()

    texts = [chunk.content for chunk in chunks]
    embeddings = generate_embeddings(texts)

    if len(embeddings) != len(chunks):
        raise RuntimeError(
            "Embedding count does not match the number of chunks."
        )

    points = []

    for chunk, embedding in zip(chunks, embeddings):
        points.append(
            models.PointStruct(
                id=str(chunk.id),
                vector=embedding,
                payload={
                    "chunk_id": str(chunk.id),
                    "document_id": str(chunk.document_id),
                    "chunk_index": chunk.chunk_index,
                    "page_number": chunk.page_number,
                    "source_filename": (
                        chunk.source_metadata.get("source_filename")
                    ),
                    "content_hash": chunk.content_hash,
                },
            )
        )

    client = get_qdrant_client()

    await client.upsert(
        collection_name=settings.qdrant_collection_name,
        points=points,
        wait=True,
    )

    return len(points)


async def search_similar_chunks(
    query: str,
    limit: int = 5,
    document_id: UUID | None = None,
) -> list[dict[str, Any]]:
    """
    Search Qdrant for semantically similar knowledge chunks.

    Optionally restrict results to a particular knowledge document.
    Returns chunk references and similarity scores, not full content.
    """
    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if limit <= 0:
        raise ValueError("Limit must be greater than zero.")

    client = get_qdrant_client()
    collection_name = settings.qdrant_collection_name

    if not await client.collection_exists(
        collection_name=collection_name
    ):
        return []

    query_embedding = generate_embeddings([query])[0]

    query_filter = None

    if document_id is not None:
        query_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(
                        value=str(document_id)
                    ),
                )
            ]
        )

    response = await client.query_points(
        collection_name=collection_name,
        query=query_embedding,
        query_filter=query_filter,
        limit=limit,
        with_payload=True,
    )

    results = []

    for point in response.points:
        payload = point.payload or {}

        results.append(
            {
                "chunk_id": payload.get("chunk_id"),
                "document_id": payload.get("document_id"),
                "chunk_index": payload.get("chunk_index"),
                "page_number": payload.get("page_number"),
                "source_filename": payload.get("source_filename"),
                "score": point.score,
            }
        )

    return results


async def delete_document_vectors(document_id: UUID) -> None:
    """Delete all indexed vectors belonging to a knowledge document."""
    client = get_qdrant_client()
    collection_name = settings.qdrant_collection_name

    if not await client.collection_exists(
        collection_name=collection_name
    ):
        return

    await client.delete(
        collection_name=collection_name,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="document_id",
                        match=models.MatchValue(
                            value=str(document_id)
                        ),
                    )
                ]
            )
        ),
        wait=True,
    )

async def close_qdrant_client() -> None:
    """Close the Qdrant client during application shutdown."""
    if get_qdrant_client.cache_info().currsize:
        await get_qdrant_client().close()
        get_qdrant_client.cache_clear()