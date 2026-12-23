
import hashlib
from dataclasses import dataclass
from typing import Any

from transformers import AutoTokenizer

from app.core.huggingface import (
    configure_huggingface_auth,
    get_huggingface_token,
)

configure_huggingface_auth()

from transformers import AutoTokenizer
from app.services.document_extractor import ExtractedSection


EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

DEFAULT_CHUNK_SIZE = 220
DEFAULT_CHUNK_OVERLAP = 40


@dataclass(frozen=True)
class ChunkedText:
    content: str
    chunk_index: int
    page_number: int | None
    token_count: int
    content_hash: str
    source_metadata: dict[str, Any]


def get_tokenizer():
    """Load the tokenizer using centralized authentication."""
    return AutoTokenizer.from_pretrained(
        EMBEDDING_MODEL,
        token=get_huggingface_token(),
    )


def chunk_document(
    sections: list[ExtractedSection],
    source_filename: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
    tokenizer=None,
) -> list[ChunkedText]:
    """
    Convert extracted document sections into overlapping text chunks.

    Chunk indexes are sequential across the entire document.
    Page numbers are inherited from their original sections.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    if tokenizer is None:
        tokenizer = get_tokenizer()

    chunks: list[ChunkedText] = []
    chunk_index = 0
    step_size = chunk_size - overlap

    for section in sections:
        token_ids = tokenizer.encode(
            section.text,
            add_special_tokens=False,
        )

        start = 0

        while start < len(token_ids):
            end = min(start + chunk_size, len(token_ids))
            chunk_token_ids = token_ids[start:end]

            content = tokenizer.decode(
                chunk_token_ids,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=True,
            ).strip()

            if content:
                content_hash = hashlib.sha256(
                    content.encode("utf-8")
                ).hexdigest()

                metadata = {
                    **section.metadata,
                    "source_filename": source_filename,
                }

                chunks.append(
                    ChunkedText(
                        content=content,
                        chunk_index=chunk_index,
                        page_number=section.page_number,
                        token_count=len(chunk_token_ids),
                        content_hash=content_hash,
                        source_metadata=metadata,
                    )
                )

                chunk_index += 1

            if end == len(token_ids):
                break

            start += step_size

    return chunks
