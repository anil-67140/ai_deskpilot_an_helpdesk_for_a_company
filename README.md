# DeskPilot: AI IT helpdesk
LangGraph supervisor, hybrid RAG with reranking (Qdrant), MCP tools, admin approval, JWT roles,
conversation memory, Redis cache, guardrails, LiteLLM fallback, Langfuse tracing, Docker, CI.

## Run
```
uv sync
cp .env.example .env          # fill LLM_API_KEY, SECRET_KEY, both passwords
uv run python -m app.ingest   # first time only
uv run uvicorn app.main:app   # open http://127.0.0.1:8000/docs
uv run pytest
uv run python evals.py        # stop the server first
```
Docker: `docker compose run --rm api python -m app.ingest`, then `docker compose up --build`.

Data: benjaminmacklin/IT_Support (MIT). Password reset is simulated; this is a demo.
