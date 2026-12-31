# Data model

Five application tables. There are no foreign keys; records are linked to a person by name. LangGraph checkpoints are stored separately.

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
    AUDIT_LOG {
        int id PK
        string actor
        string action
        float created
    }
    USAGE {
        int id PK
        float ms
        int tokens
        int failures
    }
```

`audit_log` records failed logins, approval decisions and ticket changes. `usage` records the latency, tokens and failures of each question. The admin dashboard summarises the last 200.

[Back to README](../README.md)
