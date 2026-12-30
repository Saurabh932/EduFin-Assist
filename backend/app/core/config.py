from pathlib import Path
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "EduFin Assist API"
    app_version: str = "1.0.0"
    debug: bool = False

    database_url: str
    redis_url: str
    qdrant_url: str
    cache_enabled: bool = True
    cache_ttl_seconds: int = 300

    db_echo: bool = False

    storage_dir: str = "storage/documents"
    knowledge_storage_dir: str = "storage/knowledge"

    # Hugging Face
    hf_token: SecretStr | None = None

    max_upload_size_mb: int = 10

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3:4b"
    ollama_timeout: int = 180

    # Embedding configuration
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_device: str = "cpu"
    embedding_batch_size: int = 32

    qdrant_collection_name: str = "knowledge_chunks"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()