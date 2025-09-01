from functools import lru_cache
from pydantic import BaseSettings, Field
from typing import List

class Settings(BaseSettings):
    API_KEY: str = "change-me"
    PROVIDER: str = "openai"  # "openai" or "mistral"

    # OpenAI
    OPENAI_API_KEY: str | None = None
    LLM_MODEL: str = "gpt-4o-mini"
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    # Mistral
    MISTRAL_API_KEY: str | None = None
    MISTRAL_BASE_URL: str = "https://api.mistral.ai"
    MISTRAL_CHAT_MODEL: str = "mistral-small-latest"
    MISTRAL_EMBED_MODEL: str = "mistral-embed"

    DATA_DIR: str = "/app/data"
    CHROMA_DIR: str = "/app/data/chroma"
    UPLOAD_DIR: str = "/app/data/uploads"

    CORS_ORIGINS: str | List[str] = Field(default="http://localhost:5173")

    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def cors_origins_list(self) -> List[str]:
        if isinstance(self.CORS_ORIGINS, list):
            return self.CORS_ORIGINS
        return [o.strip() for o in str(self.CORS_ORIGINS).split(",") if o.strip()]

@lru_cache
def get_settings() -> Settings:
    return Settings()