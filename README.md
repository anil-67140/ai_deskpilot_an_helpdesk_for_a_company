# DeskPilot: AI IT Helpdesk

[![CI](https://github.com/anil-67140/ai_deskpilot_an_helpdesk_for_a_company/actions/workflows/ci.yml/badge.svg)](https://github.com/anil-67140/ai_deskpilot_an_helpdesk_for_a_company/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13-blue)

DeskPilot is an IT helpdesk assistant. It answers troubleshooting questions from a knowledge base with citations, creates and lists support tickets, and holds password resets until an admin approves them.

This is a demo project: password reset is simulated.

## Features

- **Supervisor agent (LangGraph):** routes each request to knowledge, ticket or action handling
- **Hybrid RAG:** dense and BM25 search in Qdrant, fused with RRF, then cross-encoder reranking
- **Human approval:** the graph pauses before a password reset and resumes after an admin decides
- **MCP tools:** ticket and reset actions run through an MCP server
- **Roles:** JWT login for `employee` and `admin`, with a web dashboard
- **Guardrails:** basic prompt-injection blocking and secret redaction
- **Resilience:** LLM retries, an optional fallback model and keyword routing if the model reply is unusable
- **Operations:** optional Redis cache and Langfuse tracing, Docker Compose, GitHub Actions

## Documentation

| Page | What it covers |
|---|---|
| [Architecture](docs/architecture.md) | Components and how they connect |
| [Agent flow](docs/agent-flow.md) | How a request is routed |
| [Retrieval pipeline](docs/retrieval-pipeline.md) | Indexing, search and answering |
| [Approval flow](docs/approval-flow.md) | Admin approval for password reset |
| [Data model](docs/data-model.md) | Database tables |
| [Deployment](docs/deployment.md) | Docker Compose services |

## Tech stack

| Area | Tools |
|---|---|
| API and UI | FastAPI, HTML and JavaScript dashboard |
| Agent | LangGraph, MCP |
| LLM | LiteLLM (default model `groq/openai/gpt-oss-20b`) |
| Retrieval | Qdrant, FastEmbed, bge-small-en-v1.5, MiniLM reranker |
| Storage | SQLite or PostgreSQL, Redis (optional) |
| Security | JWT |
| Tooling | uv, pytest, Docker, GitHub Actions |

## Quick start

Requires Python 3.12 or 3.13, [uv](https://docs.astral.sh/uv/) and an LLM API key.

```bash
git clone https://github.com/anil-67140/ai_deskpilot_an_helpdesk_for_a_company.git
cd ai_deskpilot_an_helpdesk_for_a_company
uv sync
cp .env.example .env          # Windows: copy .env.example .env
uv run python -m app.ingest   # first time only
uv run uvicorn app.main:app
```

Before starting, set these in `.env`:

| Variable | Purpose |
|---|---|
| `LLM_API_KEY` | Key for the model provider |
| `SECRET_KEY` | Signs login tokens; at least 32 characters |
| `EMPLOYEE_PASSWORD` | Password for the `employee` user |
| `ADMIN_PASSWORD` | Password for the `admin` user |

Open the dashboard at <http://127.0.0.1:8000> or the API docs at <http://127.0.0.1:8000/docs>.

### Docker

```bash
docker compose run --rm api python -m app.ingest
docker compose up --build
```

## API

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `/login` | Public | Get a token (valid for one hour) |
| POST | `/ask` | Signed in | Ask a question or request an action |
| POST | `/approvals/{thread_id}?approved=true` | Admin | Approve or reject a reset |
| GET | `/dashboard` | Signed in | Questions, tickets and approvals |

## Testing and evaluation

```bash
uv run pytest
uv run python evals.py   # stop the server first; needs an API key
```

The tests cover login, injection blocking, the approval flow and ticket creation through MCP. The evaluation paraphrases up to 30 indexed questions and reports hit@4: how often the original guide is retrieved.

## Project structure

```
app/
  main.py         API, login and dashboard data
  graph.py        LangGraph agent
  search.py       hybrid search and reranking
  ingest.py       dataset download and indexing
  llm.py          LLM calls and fallback
  db.py           database tables
  guardrails.py   injection check and redaction
  mcp_server.py   helpdesk tools
  static/         web dashboard
tests/            API tests
evals.py          retrieval evaluation
docs/             diagrams
```

## Tickets, security and usage

```mermaid
stateDiagram-v2
  [*] --> open
  open --> in_progress: admin starts
  in_progress --> closed: admin closes
  closed --> [*]
```

Failed logins are limited to 5 per minute. Logins that fail, approval decisions and ticket changes are written to an audit log. The admin dashboard shows response time, tokens and failures.

## Evaluation

`uv run python evals.py` (stop the server first) compares hybrid search with and without reranking (hit@4, recall@4, MRR) on hand-written questions, and checks routing accuracy and answer grounding. Relevance is decided by keyword matching.

## Limitations

- Two fixed demo users; no user management. The login limit is kept in memory
- Guardrails are pattern matching, not full security
- Docker Compose uses a demo database password
- Password reset is simulated

## Data

[benjaminmacklin/IT_Support](https://huggingface.co/datasets/benjaminmacklin/IT_Support) (MIT). Up to 2,000 troubleshooting entries are indexed.
