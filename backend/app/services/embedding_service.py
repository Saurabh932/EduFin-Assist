
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.core.config import settings
from app.core.huggingface import (
    configure_huggingface_auth,
    get_huggingface_token,
)


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """
    Load the embedding model once and reuse it.

    lru_cache prevents loading the same model repeatedly
    during document processing and retrieval.
    """
    configure_huggingface_auth()

    model = SentenceTransformer(
        settings.embedding_model_name,
        device=settings.embedding_device,
        token=get_huggingface_token(),
    )

    return model


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Generate normalized embeddings for a batch of texts.

    Returns:
        A list of 384-dimensional embedding vectors.
    """
    if not texts:
        return []

    if any(not isinstance(text, str) or not text.strip() for text in texts):
        raise ValueError("All input texts must be non-empty strings.")

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        batch_size=settings.embedding_batch_size,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    if embeddings.ndim != 2:
        raise RuntimeError("Embedding model returned an invalid output shape.")

    expected_dimension = model.get_embedding_dimension()

    if embeddings.shape[1] != expected_dimension:
        raise RuntimeError(
            f"Expected {expected_dimension} dimensions, "
            f"received {embeddings.shape[1]}."
        )

    return embeddings.tolist()


def generate_embedding(text: str) -> list[float]:
    """Generate an embedding for a single text."""
    embeddings = generate_embeddings([text])
    return embeddings[0]
