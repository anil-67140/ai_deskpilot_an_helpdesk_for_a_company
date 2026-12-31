# Ticket lifecycle

Any signed-in user can create a ticket through the assistant. Only an admin can move it forward.

```mermaid
stateDiagram-v2
    [*] --> open: user asks for a ticket
    open --> in_progress: admin starts
    in_progress --> closed: admin closes
    closed --> [*]
```

`POST /tickets/{ticket_id}/advance` moves a ticket one step and writes the change to the audit log. Employees see only their own tickets; admins see all of them.

[Back to README](../README.md)
