from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    smm_api_key: str | None = None
    smm_config_path: str = str(REPO_ROOT / "configs" / "default.yaml")

    host: str = "127.0.0.1"
    port: int = 8200
    disable_auth: bool = False

    smm_dry_run: bool = True

    ollama_base_url: str = "http://localhost:11434"
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None

    twitter_bearer_token: str | None = None
    instagram_access_token: str | None = None
    linkedin_access_token: str | None = None
    tiktok_access_token: str | None = None
    youtube_access_token: str | None = None

    reddit_client_id: str | None = None
    reddit_client_secret: str | None = None
    reddit_user_agent: str = "smm-ai/0.1"


settings = Settings()


@lru_cache(maxsize=1)
def load_main_config() -> dict[str, Any]:
    path = Path(settings.smm_config_path)
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    return data if isinstance(data, dict) else {}


def _load(name: str) -> dict[str, Any]:
    path = REPO_ROOT / "configs" / name
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    return data if isinstance(data, dict) else {}


@lru_cache(maxsize=1)
def load_platforms() -> dict[str, Any]:
    return (_load("platforms.yaml") or {}).get("platforms") or {}


@lru_cache(maxsize=1)
def load_content_policy() -> dict[str, Any]:
    return _load("content_policy.yaml")


@lru_cache(maxsize=1)
def load_schedule_rules() -> dict[str, Any]:
    return _load("schedule_rules.yaml")


def selected_plugin(category: str) -> str:
    return ((load_main_config().get("plugins") or {}).get(category)) or ""


def llm_settings(provider: str) -> dict[str, Any]:
    return (load_main_config().get("llm") or {}).get(provider) or {}


def data_settings() -> dict[str, Any]:
    return (load_main_config().get("data") or {}).get("csv") or {}


def brand() -> dict[str, Any]:
    return load_main_config().get("brand") or {}


def is_dry_run() -> bool:
    """Dry-run if env says so OR the config says so. Fail-safe to dry-run."""
    if settings.smm_dry_run:
        return True
    return bool(load_main_config().get("dry_run", True))
