
import asyncio
from pathlib import Path

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.knowledge_document import KnowledgeDocument
from app.models.knowledge_chunk import KnowledgeChunk
from app.models.enums import KnowledgeDocumentStatus
from app.services.knowledge_ingestion import (
    ingest_knowledge_document,
)
from app.services.vector_store import (
    get_qdrant_client,
    close_qdrant_client,
)
from app.core.config import settings

from fastapi import UploadFile


SAMPLE_FILE = Path(
    "../docs/Test/EduFinAssist_Sample_Student_Profile.pdf"
)


async def main():
    if not SAMPLE_FILE.exists():
        raise FileNotFoundError(
            f"Sample document not found: {SAMPLE_FILE}"
        )

    print("Starting knowledge ingestion test...")

    async with AsyncSessionLocal() as db:
        with SAMPLE_FILE.open("rb") as file:
            upload = UploadFile(
                filename=SAMPLE_FILE.name,
                file=file,
                headers={
                    "content-type": "application/pdf"
                },
            )

            document = await ingest_knowledge_document(
                db=db,
                file=upload,
            )

        print("\nDocument ingestion completed.")

        print("Document ID:", document.id)
        print("Filename:", document.original_filename)
        print("Status:", document.status)
        print("Chunk count:", document.chunk_count)
        print("Embedding model:", document.embedding_model)

        # Verify PostgreSQL chunk records.
        result = await db.scalars(
            select(KnowledgeChunk)
            .where(
                KnowledgeChunk.document_id == document.id
            )
            .order_by(KnowledgeChunk.chunk_index)
        )

        chunks = list(result.all())

        print("\nPostgreSQL verification:")
        print("Chunks stored:", len(chunks))

        for chunk in chunks:
            print(
                f"Chunk {chunk.chunk_index}: "
                f"Page={chunk.page_number}, "
                f"Tokens={chunk.token_count}"
            )

        # Verify Qdrant point count.
        client = get_qdrant_client()

        collection = await client.get_collection(
            collection_name=settings.qdrant_collection_name
        )

        print("\nQdrant verification:")
        print("Total collection points:", collection.points_count)

        assert document.status == KnowledgeDocumentStatus.INDEXED
        assert len(chunks) == document.chunk_count
        assert document.chunk_count > 0
        assert collection.points_count >= document.chunk_count

        print("\nAll ingestion checks passed!")

    await close_qdrant_client()


if __name__ == "__main__":
    asyncio.run(main())
