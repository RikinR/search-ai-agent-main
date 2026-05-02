"""Central configuration from environment (.env supported via python-dotenv)."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


def _truthy(name: str, default: bool = False) -> bool:
    v = os.getenv(name)
    if v is None:
        return default
    return v.strip().lower() in ("1", "true", "yes", "on")


def _int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw, 10)
    except ValueError:
        logger.warning("Invalid integer for %s=%r; using default %s", name, raw, default)
        return default


@dataclass(frozen=True)
class Settings:
    groq_api_key: str | None
    groq_model: str
    flask_debug: bool
    port: int
    max_search_results: int
    max_scrape_chars: int
    http_timeout_seconds: int
    log_level: str


def get_settings() -> Settings:
    return Settings(
        groq_api_key=(os.getenv("GROQ_API_KEY") or "").strip() or None,
        groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip(),
        flask_debug=_truthy("FLASK_DEBUG", default=False),
        port=_int("PORT", 5000),
        max_search_results=_int("MAX_SEARCH_RESULTS", 5),
        max_scrape_chars=_int("MAX_SCRAPE_CHARS", 800),
        http_timeout_seconds=_int("HTTP_TIMEOUT_SECONDS", 8),
        log_level=os.getenv("LOG_LEVEL", "INFO").strip().upper(),
    )


def configure_logging() -> None:
    settings = get_settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
