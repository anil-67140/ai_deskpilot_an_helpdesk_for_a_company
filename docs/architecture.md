# Architecture

The browser dashboard talks to one FastAPI service. A LangGraph agent does the work behind it.

```mermaid
flowchart LR
    U([Employee or admin]) --> UI[Web dashboard]
    UI --> API[FastAPI<br/>JWT and guardrails]
    API --> AG[LangGraph agent]
    API --> DB[(SQLite or PostgreSQL)]
    AG --> CP[(SQLite<br/>checkpoints)]
    AG --> RET[Hybrid search<br/>and reranker]
    RET --> QD[(Qdrant)]
    AG --> LLM[LLM through LiteLLM]
    AG --> MCP[MCP tool server]
    MCP --> DB
    AG -.-> RC[(Redis cache<br/>optional)]
    LLM -.-> LF[Langfuse<br/>optional]
```

[Back to README](../README.md)
