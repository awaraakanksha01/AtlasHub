from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    app_name: str = "MongoForge"
    environment: str = "local"
    log_level: str = "INFO"
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_database: str = "mongoforge"
    mongodb_app_name: str = "mongoforge-api"
    mongodb_max_pool_size: int = Field(default=100, ge=1)
    mongodb_min_pool_size: int = Field(default=5, ge=0)
    mongodb_server_selection_timeout_ms: int = Field(default=5000, ge=100)
    mongodb_connect_timeout_ms: int = Field(default=5000, ge=100)
    enable_vector_search: bool = False
    vector_index_name: str = "document_vector_index"
    vector_dimensions: int = Field(default=1536, ge=1)


@lru_cache
def get_settings() -> Settings:
    return Settings()
