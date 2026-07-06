from __future__ import annotations
from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    UNCERTAIN_ACTION: Literal["forward", "suppress"] = "forward"
    AUTO_CONFIDENCE_THRESHOLD: float = Field(default=0.85, ge=0, le=1)
    MIN_PARSE_CONFIDENCE: float = Field(default=0.60, ge=0, le=1)
    MAX_PKG_JUMP_PCT: float = Field(default=0.50, ge=0)
    ROUNDING_TOLERANCE_INR: float = Field(default=1000, ge=0)
    USE_MOCK_INTEGRATIONS: bool = True
    CD_API_URL: str = ""
    CD_API_KEY: str = ""
    CD_API_COOKIE: str = ""
    CMS_FORWARD_URL: str = ""
    CMS_API_KEY: str = ""


_settings = None
def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
