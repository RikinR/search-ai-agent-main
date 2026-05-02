"""DuckDuckGo text search via the ``ddgs`` library (no browser required)."""

from __future__ import annotations

import logging
from typing import Any

from ddgs import DDGS

from backend.config import get_settings

logger = logging.getLogger(__name__)


def get_search_urls(query: str, n: int | None = None) -> list[dict[str, Any]]:
    """Return up to ``n`` search hits: title, url (href), snippet (body)."""
    settings = get_settings()
    limit = n if n is not None else settings.max_search_results
    results: list[dict[str, Any]] = []

    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query):
                results.append(
                    {
                        "title": r.get("title"),
                        "url": r.get("href"),
                        "snippet": r.get("body", ""),
                    }
                )
                if len(results) >= limit:
                    break
    except Exception:
        logger.exception("DuckDuckGo search failed for query=%r", query[:80])

    return results
