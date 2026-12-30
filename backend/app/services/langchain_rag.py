"""LangChain Core integration layer for EduFin Assist hybrid RAG & prompts.

Wraps the existing Qdrant + BM25 + RRF hybrid retrieval service in a standard
LangChain `BaseRetriever` and provides reusable `ChatPromptTemplate` builders
without replacing deterministic citation verification or adding heavy deps.
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from langchain_core.callbacks import (
    AsyncCallbackManagerForRetrieverRun,
    CallbackManagerForRetrieverRun,
)
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.retrievers import BaseRetriever
from pydantic import ConfigDict
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.hybrid_retrieval import retrieve_hybrid_chunks


class EduFinHybridRetriever(BaseRetriever):
    """LangChain retriever backed by EduFin Assist's Qdrant + BM25 + RRF search."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    db: Any
    top_k: int = 5
    document_id: UUID | None = None

    def _get_relevant_documents(
        self,
        query: str,
        *,
        run_manager: CallbackManagerForRetrieverRun,
    ) -> list[Document]:
        raise NotImplementedError(
            "EduFinHybridRetriever is async-only; use `await retriever.ainvoke(query)`."
        )

    async def _aget_relevant_documents(
        self,
        query: str,
        *,
        run_manager: AsyncCallbackManagerForRetrieverRun,
    ) -> list[Document]:
        chunks = await retrieve_hybrid_chunks(
            db=self.db,
            query=query,
            limit=self.top_k,
            document_id=self.document_id,
            candidate_limit=max(self.top_k * 2, 10),
        )
        return [
            Document(
                page_content=chunk["content"],
                metadata={
                    "chunk_id": str(chunk["chunk_id"]),
                    "document_id": str(chunk["document_id"]),
                    "filename": chunk.get("filename") or "Unknown document",
                    "page_number": chunk.get("page_number"),
                    "rrf_score": chunk.get("rrf_score"),
                    "semantic_score": chunk.get("semantic_score"),
                    "bm25_score": chunk.get("bm25_score"),
                },
            )
            for chunk in chunks
        ]


def documents_to_source_context(
    documents: list[Document],
) -> tuple[str, dict[str, dict[str, Any]]]:
    """Format LangChain Documents into numbered [S1]..[Sn] blocks and source map."""
    context_blocks: list[str] = []
    source_map: dict[str, dict[str, Any]] = {}

    for index, doc in enumerate(documents, start=1):
        source_id = f"S{index}"
        meta = doc.metadata
        source_map[source_id] = {
            "chunk_id": meta.get("chunk_id"),
            "document_id": meta.get("document_id"),
            "filename": meta.get("filename") or "Unknown document",
            "page_number": meta.get("page_number"),
            "rrf_score": meta.get("rrf_score"),
            "content": doc.page_content,
        }

        page_number = meta.get("page_number")
        page_information = (
            f"Page: {page_number}"
            if page_number is not None
            else "Page: Not available"
        )

        context_blocks.append(
            f"""
[{source_id}]
Document: {source_map[source_id]['filename']}
{page_information}

Content:
{doc.page_content}
""".strip()
        )

    return "\n\n---\n\n".join(context_blocks), source_map


def build_rag_prompt_template(system_prompt: str) -> ChatPromptTemplate:
    """Create a LangChain ChatPromptTemplate for grounded RAG generation."""
    return ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            (
                "human",
                (
                    "Answer the following question using the supplied sources.\n\n"
                    "QUESTION:\n{question}\n\n"
                    "KNOWLEDGE SOURCES:\n{context}\n\n"
                    "Return a JSON object with:\n"
                    "- answer\n"
                    "- insufficient_evidence\n"
                    "- citation_ids\n\n"
                    "For citation_ids, return only source IDs that directly support your answer.\n"
                    "If the evidence is insufficient, return an empty citation_ids array."
                ),
            ),
        ]
    )


def build_policy_analysis_prompt_template() -> ChatPromptTemplate:
    """Create a LangChain ChatPromptTemplate for lender policy analysis."""
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                (
                    "You are a financial workflow assistant for education counsellors. "
                    "Analyze ONLY the supplied lender policy records, deterministic loan comparisons, "
                    "and retrieved knowledge excerpts. Never invent interest rates, fees, or approval guarantees. "
                    "Keep numbers consistent with the deterministic comparison data. "
                    "Return ONLY JSON matching the requested schema."
                ),
            ),
            (
                "human",
                (
                    "STUDENT PROFILE CONTEXT:\n{student_context}\n\n"
                    "DETERMINISTIC LOAN COMPARISONS:\n{comparisons_json}\n\n"
                    "VERSIONED LENDER POLICIES:\n{policies_json}\n\n"
                    "RETRIEVED POLICY EXCERPTS:\n{policy_excerpts}\n\n"
                    "Summarize key policy conditions, caveats/risks, and recommended supporting documents."
                ),
            ),
        ]
    )
