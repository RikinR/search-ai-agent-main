"""Orchestrates search → scrape → context → LLM answer."""

from __future__ import annotations

from typing import Any

from backend.llm import get_llm_answer
from backend.scrape import scrape_url
from backend.search import get_search_urls


def build_context(query: str) -> tuple[list[dict[str, Any]], str]:
    """Collect sources and a single text block for the LLM."""
    sources = get_search_urls(query)
    chunks: list[str] = []

    for src in sources:
        url = src.get("url")
        if not url:
            continue

        body = scrape_url(url)
        if body:
            src["body"] = body
            chunks.append(f"SOURCE: {src['title']}\nURL: {src['url']}\n\n{body}")
        else:
            src["body"] = src.get("snippet", "")
            chunks.append(
                f"SOURCE: {src['title']}\nURL: {src['url']}\n\n{src.get('snippet', '')}"
            )

    context = "\n\n---\n\n".join(chunks)
    return sources, context


def search_and_answer(query: str) -> dict[str, Any]:
    """Run the full pipeline and return JSON-serializable fields for the API."""
    sources, context = build_context(query)

    if not context.strip() or not sources:
        return {
            "answer": "Could not fetch search results. Try a different query or check your network.",
            "sources": [],
            "query": query,
        }

    answer = get_llm_answer(query, context)

    return {
        "answer": answer,
        "sources": [
            {"title": s["title"], "url": s["url"], "snippet": s.get("snippet", "")}
            for s in sources
        ],
        "query": query,
    }
