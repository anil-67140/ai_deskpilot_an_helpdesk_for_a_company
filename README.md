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
- **Ticket workflow:** admins move tickets from open to in progress to closed
- **Guardrails:** basic prompt-injection blocking, secret redaction and a limit of 5 failed logins per minute
- **Audit and usage:** audit log, plus response time, tokens and failures on the admin dashboard
- **Resilience:** LLM retries, an optional fallback model and keyword routing if the model reply is unusable
- **Operations:** optional Redis cache and Langfuse tracing, Docker Compose, GitHub Actions

## Documentation

| Page | What it covers |
|---|---|
| [Architecture](docs/architecture.md) | Components and how they connect |
| [Agent flow](docs/agent-flow.md) | How a request is routed |
| [Retrieval pipeline](docs/retrieval-pipeline.md) | Indexing, search and answering |
| [Approval flow](docs/approval-flow.md) | Admin approval for password reset |
| [Ticket lifecycle](docs/ticket-lifecycle.md) | Ticket states and who can change them |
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
| POST | `/tickets/{ticket_id}/advance` | Admin | Move a ticket to its next state |
| GET | `/dashboard` | Signed in | Questions, tickets and approvals |

## Testing and evaluation

```bash
uv run pytest
uv run python evals.py   # stop the server first
```

The tests cover login and the login limit, injection blocking, the approval flow, ticket creation through MCP, the ticket lifecycle and ticket privacy.

`evals.py` saves its results to `eval_report.json`:

| Check | Cases | Measures | Needs an API key |
|---|---|---|---|
| Retrieval, with and without reranking | 30 hand-written questions | hit@4, recall@4, MRR | No |
| Routing | 20 requests | accuracy | Yes |
| Grounding | up to 8 answers | LLM judge: is the answer supported? | Yes |

Retrieval relevance is decided by keyword matching.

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
eval/             evaluation questions
evals.py          retrieval, routing and grounding evaluation
docs/             diagrams
```

## Limitations

- Two fixed demo users and no user management
- The login limit is kept in memory
- Guardrails are pattern matching, not full security
- Docker Compose uses a demo database password
- Password reset is simulated

## Data

[benjaminmacklin/IT_Support](https://huggingface.co/datasets/benjaminmacklin/IT_Support) (MIT). Up to 2,000 troubleshooting entries are indexed.
