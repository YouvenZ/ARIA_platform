from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    APP_NAME: str = "ARIA"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://aria:aria@localhost:5432/aria"
    DATABASE_SYNC_URL: str = "postgresql://aria:aria@localhost:5432/aria"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    SECRET_KEY: str = "aria-dev-secret-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # MinIO / Object Storage
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "aria"
    MINIO_SECRET_KEY: str = "ariapassword"
    MINIO_BUCKET: str = "aria-storage"

    # LLM — LiteLLM provider-agnostic configuration
    # Set LLM_PROVIDER to switch between: anthropic | openai | ollama | together | groq | gemini | azure
    LLM_PROVIDER: str = "anthropic"
    LLM_MODEL: str = ""          # Override model slug; empty = use provider default
    LLM_API_KEY: str = ""        # Master key; falls back to provider-specific vars below
    LLM_BASE_URL: str = ""       # Required for Ollama / self-hosted endpoints
    LLM_TIMEOUT: int = 60

    # Provider-specific API keys (LiteLLM reads these automatically)
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    TOGETHER_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    GEMINI_API_KEY: str = ""

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
