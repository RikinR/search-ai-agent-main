"""Fetch and extract readable text from HTML pages."""

from __future__ import annotations

import logging
import re

import requests
from bs4 import BeautifulSoup

from backend.config import get_settings

logger = logging.getLogger(__name__)

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}


def scrape_url(url: str, max_chars: int | None = None) -> str:
    """Fetch ``url`` and return truncated plain text, or empty string on failure."""
    settings = get_settings()
    cap = max_chars if max_chars is not None else settings.max_scrape_chars
    timeout = settings.http_timeout_seconds

    try:
        resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
        resp.raise_for_status()
    except Exception:
        logger.debug("Scrape failed for url=%s", url, exc_info=True)
        return ""

    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(
        ["script", "style", "nav", "footer", "header", "aside", "form", "noscript", "iframe"]
    ):
        tag.decompose()

    text = soup.get_text(separator=" ", strip=True)
    text = re.sub(r"\s{2,}", " ", text)
    return text[:cap]
