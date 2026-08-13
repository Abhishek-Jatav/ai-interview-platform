"""
Centralized application configuration.

All configuration is read from environment variables (see `.env.example`).
Nothing here should hardcode secrets — this module only defines *how* to
read them and provides safe defaults for non-secret values.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App ---
    app_name: str = "AI Meeting Intelligence Platform"
    app_env: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # --- CORS ---
    cors_origins: str = "http://localhost:3000"

    # --- Database ---
    database_url: str

    # --- Auth / JWT ---
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # --- Redis / Celery ---
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    # --- AWS S3 ---
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = "ap-south-1"
    aws_s3_bucket_name: str = ""

    # --- AI (Gemini) ---
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    # --- Speech-to-Text ---
    whisper_model_size: str = "base"
    whisper_device: str = "cpu"

    # --- Embeddings / Vector Search ---
    embedding_model_name: str = "all-MiniLM-L6-v2"
    faiss_index_path: str = "./storage/faiss_index"
    # When set, FAISS index writes/reads sync through S3 under this key
    # prefix, so a separately-deployed web service and worker (e.g. on
    # Render, where each has its own filesystem) share the same index
    # instead of the worker's embeddings being invisible to search.
    # Empty (default) = local-disk-only, correct for Docker Compose /
    # single-instance deployments where web and worker share a volume.
    faiss_s3_sync_prefix: str = ""

    # --- File Upload Limits ---
    max_upload_size_mb: int = 500
    allowed_upload_extensions: str = ".mp3,.wav,.m4a,.mp4,.mov,.webm"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def allowed_upload_extensions_list(self) -> list[str]:
        return [ext.strip().lower() for ext in self.allowed_upload_extensions.split(",") if ext.strip()]


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance — env is only parsed once per process."""
    return Settings()
