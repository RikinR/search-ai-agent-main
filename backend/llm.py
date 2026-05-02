"""Groq LLM call via LangChain (prompt + model + string output)."""

from __future__ import annotations

import logging

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from backend.config import get_settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a sharp research assistant — like Perplexity AI.
Given scraped web content below, answer the user's question precisely and concisely.

Rules:
- Answer ONLY from the provided content. Do not hallucinate.
- Use clear markdown: bold key terms, bullet points where helpful.
- Cite sources inline as [1], [2], etc., matching the order of SOURCE blocks.
- End with a short "Sources" list using the same numbers.
- If the content is insufficient, say so honestly.

SCRAPED CONTENT:
{context}
"""


def get_llm_answer(query: str, context: str) -> str:
    settings = get_settings()
    if not settings.groq_api_key:
        raise ValueError("GROQ_API_KEY is not set. Copy .env.example to .env and add your key.")

    llm = ChatGroq(
        model=settings.groq_model,
        temperature=0.2,
        api_key=settings.groq_api_key,
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "{query}"),
        ]
    )

    chain = prompt | llm | StrOutputParser()
    logger.info("Invoking LLM model=%s", settings.groq_model)
    return chain.invoke({"context": context, "query": query})
