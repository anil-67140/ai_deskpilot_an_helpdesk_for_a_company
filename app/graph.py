"""Supervisor routes to knowledge, ticket or action agent. Actions pause for approval."""
import asyncio, hashlib, os, sqlite3, sys
from typing import Literal, TypedDict
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import BaseModel
from app.config import settings
from app.llm import answer, ask, rewrite
from app.search import search

class State(TypedDict, total=False):
    user: str
    question: str
    history: str
    route: str
    answer: str

class Route(BaseModel):
    route: Literal["knowledge", "tickets", "new_ticket", "reset_password"]

async def _call(name: str, args: dict) -> str:
    server = StdioServerParameters(command=sys.executable, args=["-m", "app.mcp_server"], env=dict(os.environ))
    async with stdio_client(server) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        result = await session.call_tool(name, args)
        if result.isError:
            raise RuntimeError(f"tool {name} failed")
        return result.content[0].text

def tool(name: str, **args) -> str:
    return asyncio.run(_call(name, args))

def supervisor(state: State):
    q = state["question"]
    out = ask('Classify the IT request. Reply only as JSON {"route": "..."} with one of: knowledge, tickets '
              "(list my tickets), new_ticket, reset_password.", q)
    try:
        return {"route": Route.model_validate_json(out or "").route}
    except ValueError:
        low = q.lower()
        route = ("reset_password" if "reset" in low and "password" in low else
                 "new_ticket" if "create" in low and "ticket" in low else
                 "tickets" if "my ticket" in low else "knowledge")
        return {"route": route}

_cache = None
def cache():
    global _cache
    if _cache is None and settings.redis_url:
        import redis
        _cache = redis.from_url(settings.redis_url, decode_responses=True, socket_timeout=2)
    return _cache

def knowledge(state: State):
    query = rewrite(f"{state['history']}\nLatest message: {state['question']}")
    key = "answer:" + hashlib.sha256(query.lower().encode()).hexdigest()
    store = cache()
    try:
        if store and (hit := store.get(key)):
            return {"answer": hit}
    except Exception:
        store = None
    result = answer(query, search(query))
    if store:
        store.set(key, result, ex=3600)
    return {"answer": result}

def tickets(state: State):
    if state["route"] == "new_ticket":
        return {"answer": tool("create_ticket", user=state["user"], title=state["question"])}
    return {"answer": tool("list_tickets", user=state["user"])}

def action(state: State):
    if not interrupt({"action": "reset_password", "user": state["user"]}):
        return {"answer": "The admin rejected the password reset."}
    return {"answer": tool("reset_password", user=state["user"])}

builder = StateGraph(State)
for name, node in [("supervisor", supervisor), ("knowledge", knowledge), ("tickets", tickets), ("action", action)]:
    builder.add_node(name, node)
builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", lambda s: s["route"], {
    "knowledge": "knowledge", "tickets": "tickets", "new_ticket": "tickets", "reset_password": "action"})
for name in ("knowledge", "tickets", "action"):
    builder.add_edge(name, END)
graph = builder.compile(checkpointer=SqliteSaver(sqlite3.connect(settings.checkpoint_path, check_same_thread=False)))
