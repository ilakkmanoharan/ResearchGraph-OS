from __future__ import annotations

from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_memory_root() -> Path:
    # backend/src/researchgraph/config.py → repo root is parents[3]
    return Path(__file__).resolve().parents[3] / "researchgraph-memory"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    memory_root: Path = _default_memory_root()
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"


settings = Settings()
