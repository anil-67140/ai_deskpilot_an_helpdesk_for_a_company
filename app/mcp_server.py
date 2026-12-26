"""MCP server exposing helpdesk tools."""
from mcp.server.fastmcp import FastMCP
from app.db import Session, Ticket

mcp = FastMCP("helpdesk")

@mcp.tool()
def list_tickets(user: str) -> str:
    """List a user's tickets."""
    with Session() as db:
        rows = db.query(Ticket).filter_by(user=user).all()
        return "\n".join(f"#{t.id} {t.status}: {t.title}" for t in rows) or "You have no tickets."

@mcp.tool()
def create_ticket(user: str, title: str) -> str:
    """Create a support ticket."""
    with Session() as db:
        ticket = Ticket(user=user, title=title[:500])
        db.add(ticket); db.commit()
        return f"Created ticket #{ticket.id}."

@mcp.tool()
def reset_password(user: str) -> str:
    """Simulated password reset. Requires admin approval in the agent graph."""
    return f"Password reset (simulated) for {user}."

if __name__ == "__main__":
    mcp.run()
