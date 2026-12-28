# Deployment

Docker Compose runs the API with PostgreSQL and Redis. Qdrant runs embedded inside the API container.

```mermaid
flowchart LR
    B([Browser]) -->|port 8000| API
    subgraph Compose[Docker Compose]
        API[api<br/>FastAPI and embedded Qdrant]
        DB[(db<br/>PostgreSQL 17)]
        RD[(redis<br/>Redis 7)]
        VOL[(data volume<br/>index and checkpoints)]
        API --> DB
        API --> RD
        API --> VOL
    end
    API --> LLM[LLM provider]
```

[Back to README](../README.md)
