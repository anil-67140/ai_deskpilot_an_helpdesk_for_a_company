# Data model

Three application tables. They share the `user` name but have no foreign keys. LangGraph checkpoints are stored separately.

```mermaid
erDiagram
    TICKETS {
        int id PK
        string user
        text title
        string status
    }
    MESSAGES {
        int id PK
        string user
        text text
    }
    APPROVALS {
        string thread_id PK
        string user
        string status
    }
```

[Back to README](../README.md)

## Audit and usage tables

`audit_log` stores actor, action and time. `usage` stores latency, tokens and failures for each request.
