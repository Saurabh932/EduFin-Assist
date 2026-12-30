import logging
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    Response,
    UploadFile,
    status,
)

logger = logging.getLogger("edufin.knowledge")
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache import (
    cache_delete_pattern,
    cache_get_json,
    cache_set_json,
    make_cache_key,
)
from app.db.session import get_db
from app.models.knowledge_document import KnowledgeDocument
from app.schemas.knowledge import (
    KnowledgeDocumentListResponse,
    KnowledgeDocumentResponse,
    KnowledgeQueryRequest,
    KnowledgeQueryResponse,
)
from app.services.knowledge_ingestion import (
    ingest_knowledge_document,
)
from app.services.knowledge_qa import (
    KnowledgeGenerationError,
    answer_knowledge_question,
)


knowledge_router = APIRouter(
    prefix="/knowledge",
    tags=["Knowledge"],
)


# ---------------------------------------------------------
# Upload and index a knowledge document
# ---------------------------------------------------------

@knowledge_router.post(
    "/documents",
    response_model=KnowledgeDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_knowledge_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> KnowledgeDocument:

    try:
        document = await ingest_knowledge_document(
            db=db,
            file=file,
        )
        await cache_delete_pattern("edufin:knowledge_qa:*")
        return document

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Knowledge document processing failed.",
        ) from exc

    finally:
        await file.close()


# ---------------------------------------------------------
# List knowledge documents
# ---------------------------------------------------------

@knowledge_router.get(
    "/documents",
    response_model=KnowledgeDocumentListResponse,
    status_code=status.HTTP_200_OK,
)
async def list_knowledge_documents(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> KnowledgeDocumentListResponse:

    total = await db.scalar(
        select(func.count())
        .select_from(KnowledgeDocument)
    )

    result = await db.scalars(
        select(KnowledgeDocument)
        .order_by(KnowledgeDocument.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    documents = list(result.all())

    return KnowledgeDocumentListResponse(
        items=documents,
        total=total or 0,
        limit=limit,
        offset=offset,
    )


# ---------------------------------------------------------
# Get a single knowledge document
# ---------------------------------------------------------

@knowledge_router.get(
    "/documents/{document_id}",
    response_model=KnowledgeDocumentResponse,
    status_code=status.HTTP_200_OK,
)
async def get_knowledge_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> KnowledgeDocument:

    document = await db.scalar(
        select(KnowledgeDocument).where(
            KnowledgeDocument.id == document_id
        )
    )

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge document not found.",
        )

    return document


# ---------------------------------------------------------
# Ask a question against the knowledge base
# ---------------------------------------------------------

@knowledge_router.post(
    "/query",
    response_model=KnowledgeQueryResponse,
    status_code=status.HTTP_200_OK,
)
async def query_knowledge_base(
    request: KnowledgeQueryRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> KnowledgeQueryResponse:

    cache_key = make_cache_key(
        "knowledge_qa",
        request.question.strip().lower(),
        request.top_k,
        request.document_id,
    )
    cached = await cache_get_json(cache_key)
    if cached is not None:
        response.headers["X-Cache"] = "HIT"
        logger.info("Knowledge QA cache HIT key=%s", cache_key)
        return KnowledgeQueryResponse.model_validate(cached)

    response.headers["X-Cache"] = "MISS"
    logger.info("Knowledge QA cache MISS key=%s", cache_key)

    try:
        qa_response = await answer_knowledge_question(
            db=db,
            question=request.question,
            top_k=request.top_k,
            document_id=request.document_id,
        )
        stored = await cache_set_json(cache_key, qa_response.model_dump(mode="json"))
        if stored:
            logger.info("Knowledge QA cache STORED key=%s", cache_key)
        return qa_response

    except KnowledgeGenerationError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc