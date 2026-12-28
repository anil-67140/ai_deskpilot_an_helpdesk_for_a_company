# Agent flow

A supervisor asks the LLM to classify each request. If the reply is unusable, keyword rules choose the route.

```mermaid
flowchart TD
    S([Request]) --> SV{Supervisor}
    SV -->|knowledge| K[Rewrite query,<br/>search and answer]
    SV -->|tickets| L[List tickets<br/>through MCP]
    SV -->|new_ticket| N[Create ticket<br/>through MCP]
    SV -->|reset_password| P[Pause for admin]
    P -->|approved| R[Simulated reset<br/>through MCP]
    P -->|rejected| X[Rejection message]
    K --> E([Response])
    L --> E
    N --> E
    R --> E
    X --> E
```

[Back to README](../README.md)
