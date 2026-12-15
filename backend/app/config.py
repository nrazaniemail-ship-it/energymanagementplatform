"""Runtime configuration, read from environment (prefix EMP_)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="EMP_", env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./dev.db"
    storage_dir: str = "./storage"
    log_level: str = "INFO"
    # Version string stamped on every bill (traceability: who/what produced the numbers).
    pipeline_version: str = "manual-0.1"


@lru_cache
def get_settings() -> Settings:
    return Settings()
