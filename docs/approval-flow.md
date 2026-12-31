# Approval flow

A password reset does not run until an admin decides. LangGraph saves the paused state in a checkpoint and resumes it later.

```mermaid
sequenceDiagram
    actor Employee
    actor Admin
    participant API as FastAPI
    participant Agent as LangGraph
    participant DB as Database
    participant MCP as MCP server
    Employee->>API: POST /ask "reset my password"
    API->>Agent: Run graph
    Agent-->>API: Interrupt (state saved)
    API->>DB: Store pending approval
    API-->>Employee: pending_approval
    Admin->>API: POST /approvals/{thread_id}
    API->>Agent: Resume with decision
    alt Approved
        Agent->>MCP: reset_password
        MCP-->>Agent: Simulated result
    else Rejected
        Agent->>Agent: Prepare rejection message
    end
    Agent-->>API: Answer
    API->>DB: Mark approved or rejected, write audit log
    API-->>Admin: Result
```

[Back to README](../README.md)
