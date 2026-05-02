# Nexus Search — AI web search assistant

A small web app that answers questions **using live web pages as context**: it searches the web, reads a few result pages, and asks an LLM to summarize **only** what it found, with citations.

If you are new to this stack, read [Concepts](#concepts-for-first-time-readers) first, then [Why these tools](#why-these-tools-and-not-something-else), then [How to run](#how-to-run).

---

## What you get

- A browser UI (`templates/` + `static/`) where you type a question.
- A Flask API (`app.py`) that runs a **pipeline**: search → fetch HTML → extract text → call Groq → return answer + source list.
- No database and no vector store: each request is **stateless** (no chat memory across requests).

---

## Concepts (for first-time readers)

### What is an LLM here?

An **LLM** (large language model) is the component that writes the final answer in natural language. This project uses **Groq**’s hosted API with a Meta **Llama** model. The model does *not* browse the web by itself; it only sees text you pass in (the scraped pages).

### What is “grounding” or “RAG-lite”?

**Grounding** means tying the answer to real documents. Here, “documents” are snippets from search results and scraped pages. There is no **embedding** step and no **vector database**—so this is not classic RAG. It is closer to: *retrieve URLs → read text → stuff into prompt* (sometimes called **fetch-then-read** or **tool-augmented QA**).

### What does DuckDuckGo do?

**DuckDuckGo** (via the Python package `ddgs`) returns a list of links and short snippets for a query. That gives the app a set of URLs to open next.

### What does scraping do?

**Scraping** means downloading a page’s HTML and stripping tags to get readable text. Many sites block bots, rate-limit, or return empty content—so scraping is **best-effort** and can fail silently for some URLs.

### What does LangChain do here?

**LangChain** is used as a thin wrapper: a prompt template, `ChatGroq`, and a string output parser. The same could be done with the Groq SDK directly; LangChain is optional glue, not magic.

---

## Why these tools (and not something else)?

| Piece | Why it is reasonable |
| ----- | -------------------- |
| **Flask** | Minimal Python web server; easy to run locally; serves API + static files. |
| **Groq** | Fast inference API; free tier for experiments; simple API key auth. |
| **DDGS** | No separate search API key for basic use; good for prototypes. |
| **BeautifulSoup** | Straightforward HTML-to-text for small snippets. |
| **LangChain** | Already wired for Groq; swapping for raw HTTP later is straightforward. |

Tradeoffs you should know: DDGS and scraping are **not** as stable as a paid search + reader API under load; the LLM can still mis-summarize if the context is noisy.

---

## Project layout

```
.
├── app.py                 # Flask app factory + routes
├── backend/
│   ├── __init__.py
│   ├── config.py          # Environment variables + logging setup
│   ├── search.py          # DuckDuckGo (DDGS) search
│   ├── scrape.py          # HTTP fetch + HTML → text
│   ├── llm.py             # Prompt + Groq (LangChain)
│   └── agent.py           # Orchestrates the pipeline
├── static/                # Frontend JS + CSS
├── templates/             # HTML
├── requirements.txt
├── .env.example           # Copy to .env and fill values
└── .gitignore
```

---

## How to run

### 1. Prerequisites

- **Python 3.10+** (3.12+ recommended).
- A **Groq API key** from [Groq Console](https://console.groq.com/).

### 2. Clone and enter the project

```bash
cd search-ai-agent-main
```

### 3. Virtual environment (recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Environment variables

Copy the example file and edit it:

```bash
cp .env.example .env
```

Set at least:

```bash
GROQ_API_KEY=your_key_here
```

Optional variables (defaults apply if omitted):

| Variable | Meaning | Default |
| -------- | ------- | ------- |
| `GROQ_API_KEY` | Groq API secret | *(required)* |
| `GROQ_MODEL` | Model id on Groq | `llama-3.3-70b-versatile` |
| `FLASK_DEBUG` | Auto-reload + debugger (`true` / `false`) | `false` |
| `PORT` | HTTP port | `5000` |
| `MAX_SEARCH_RESULTS` | How many URLs to consider | `5` |
| `MAX_SCRAPE_CHARS` | Max characters stored per page for the LLM | `800` |
| `HTTP_TIMEOUT_SECONDS` | Per-request timeout when scraping | `8` |
| `LOG_LEVEL` | Python logging level (`DEBUG`, `INFO`, …) | `INFO` |

### 5. Start the server

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) (or your chosen `PORT`).

**Production note:** `python app.py` uses Flask’s built-in server, which is **not** meant for public production traffic. For real deployment, use a WSGI server (e.g. Gunicorn) behind a reverse proxy.

---

## API

### `POST /api/search`

**Request** (JSON):

```json
{ "query": "What is photosynthesis?" }
```

**Success** (`200`):

```json
{
  "answer": "…markdown text…",
  "sources": [
    { "title": "…", "url": "https://…", "snippet": "…" }
  ],
  "query": "What is photosynthesis?"
}
```

**Errors**

- `400` — Missing/invalid JSON or empty `query`.
- `503` — Misconfiguration (e.g. missing `GROQ_API_KEY`).
- `500` — Unexpected server failure (check logs).

---

## How the request flows

1. The browser sends `POST /api/search` with `{ "query": "…" }`.
2. `backend/search.py` asks DDGS for URLs/snippets.
3. `backend/scrape.py` downloads each page (up to your limits) and extracts text.
4. `backend/agent.py` concatenates snippets into one **context** string.
5. `backend/llm.py` sends context + question to Groq and returns a string answer.
6. Flask returns JSON; the UI renders markdown (via `marked` in the browser).

---

## Troubleshooting

| Symptom | What to check |
| ------- | ------------- |
| `503` / error about `GROQ_API_KEY` | `.env` in project root; key not quoted incorrectly; restart server after edits. |
| Empty or useless answers | Some sites return little text; try another query; increase `MAX_SCRAPE_CHARS` modestly. |
| Search always empty | Network/firewall; DDGS rate limits; try again later. |
| `ModuleNotFoundError` | Activate the venv; run `pip install -r requirements.txt` again. |

---