
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.enums import KnowledgeDocumentStatus
from app.models.knowledge_document import KnowledgeDocument
from app.models.knowledge_chunk import KnowledgeChunk
from app.services.document_storage import (
    read_and_validate_upload,
    save_document,
    delete_document_file,
)
from app.services.document_extractor import extract_document_sections
from app.services.chunking import chunk_document
from app.services.vector_store import (
    index_chunks,
    delete_document_vectors,
)


async def ingest_knowledge_document(
    db: AsyncSession,
    file: UploadFile,
) -> KnowledgeDocument:
    """
    Upload, extract, chunk, persist, and index a knowledge document.

    PostgreSQL is the source of truth.
    Qdrant stores the searchable vector representations.

    If processing or indexing fails, the document is retained
    with FAILED status for diagnosis and future retry.
    """

    # ---------------------------------------------------------
    # 1. Validate uploaded document
    # ---------------------------------------------------------

    file_bytes, original_filename, sha256 = (
        await read_and_validate_upload(file)
    )

    # ---------------------------------------------------------
    # 2. Check for duplicate documents
    # ---------------------------------------------------------

    existing = await db.scalar(
        select(KnowledgeDocument).where(
            KnowledgeDocument.sha256 == sha256
        )
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This document has already been uploaded.",
        )

    # ---------------------------------------------------------
    # 3. Save document to knowledge storage
    # ---------------------------------------------------------

    extension = Path(original_filename).suffix.lower()
    storage_dir = settings.knowledge_storage_dir

    stored_filename, storage_path = save_document(
        file_bytes=file_bytes,
        extension=extension,
        storage_dir=storage_dir,
    )

    document = KnowledgeDocument(
        original_filename=original_filename,
        stored_filename=stored_filename,
        storage_path=storage_path,
        mime_type=file.content_type or "application/octet-stream",
        file_size=len(file_bytes),
        sha256=sha256,
        status=KnowledgeDocumentStatus.PROCESSING,
    )

    # ---------------------------------------------------------
    # 4. Persist initial document record
    # ---------------------------------------------------------

    try:
        db.add(document)
        await db.commit()
        await db.refresh(document)

    except IntegrityError:
        await db.rollback()

        delete_document_file(
            storage_path,
            storage_dir=storage_dir,
        )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This document has already been uploaded.",
        )

    except Exception:
        await db.rollback()

        delete_document_file(
            storage_path,
            storage_dir=storage_dir,
        )

        raise

    # The document now exists in PostgreSQL.
    # Keep the original file and database record if processing fails.

    try:
        # -----------------------------------------------------
        # 5. Extract document text
        # -----------------------------------------------------

        sections = extract_document_sections(storage_path)

        # -----------------------------------------------------
        # 6. Generate overlapping text chunks
        # -----------------------------------------------------

        chunks = chunk_document(
            sections=sections,
            source_filename=original_filename,
        )

        if not chunks:
            raise ValueError(
                "No usable text chunks were generated."
            )

        # -----------------------------------------------------
        # 7. Persist chunks in PostgreSQL
        # -----------------------------------------------------

        db_chunks = [
            KnowledgeChunk(
                document_id=document.id,
                chunk_index=chunk.chunk_index,
                content=chunk.content,
                content_hash=chunk.content_hash,
                page_number=chunk.page_number,
                token_count=chunk.token_count,
                source_metadata=chunk.source_metadata,
            )
            for chunk in chunks
        ]

        db.add_all(db_chunks)

        document.chunk_count = len(db_chunks)

        await db.commit()

        # Reload committed records to ensure their IDs and
        # database-generated values are available.
        result = await db.scalars(
            select(KnowledgeChunk)
            .where(
                KnowledgeChunk.document_id == document.id
            )
            .order_by(KnowledgeChunk.chunk_index)
        )

        persisted_chunks = list(result.all())

        # -----------------------------------------------------
        # 8. Generate embeddings and index in Qdrant
        # -----------------------------------------------------

        indexed_count = await index_chunks(persisted_chunks)

        if indexed_count != len(persisted_chunks):
            raise RuntimeError(
                "Qdrant indexed count does not match "
                "the number of PostgreSQL chunks."
            )

        # -----------------------------------------------------
        # 9. Mark document as successfully indexed
        # -----------------------------------------------------

        document.status = KnowledgeDocumentStatus.INDEXED
        document.embedding_model = settings.embedding_model_name
        document.error_message = None

        await db.commit()
        await db.refresh(document)

        return document

    except Exception as exc:
        # -----------------------------------------------------
        # 10. Handle processing/indexing failures
        # -----------------------------------------------------

        await db.rollback()

        cleanup_error = None

        # Attempt to remove partially indexed Qdrant vectors.
        try:
            await delete_document_vectors(document.id)

        except Exception as cleanup_exc:
            cleanup_error = str(cleanup_exc)

        # Retain the document and chunks in PostgreSQL.
        # Mark the document as FAILED for future investigation.
        try:
            await db.refresh(document)

            document.status = KnowledgeDocumentStatus.FAILED
            document.error_message = str(exc)[:1500]

            if cleanup_error:
                document.error_message += (
                    f" | Qdrant cleanup failed: "
                    f"{cleanup_error[:400]}"
                )

            await db.commit()
            await db.refresh(document)

        except Exception:
            await db.rollback()

        raise
