import os

from app.core.config import settings


def get_huggingface_token() -> str | None:
    """Return the configured Hugging Face access token."""
    if settings.hf_token is None:
        return None

    return settings.hf_token.get_secret_value()


def configure_huggingface_auth() -> None:
    """Make the project token available to all Hugging Face libraries."""
    token = get_huggingface_token()

    if token:
        os.environ["HF_TOKEN"] = token