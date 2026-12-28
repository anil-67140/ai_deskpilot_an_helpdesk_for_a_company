import hmac, logging, os, time, uuid
from threading import Lock
import jwt, litellm
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from langgraph.types import Command
from pydantic import BaseModel, Field
from app.config import settings
from app.db import Approval, Message, Session, Ticket
from app.graph import graph
from app.guardrails import blocked, redact

logging.basicConfig(level=logging.INFO)
if os.getenv("LANGFUSE_PUBLIC_KEY"):
    litellm.callbacks = ["langfuse_otel"]

app = FastAPI(title="DeskPilot")
oauth = OAuth2PasswordBearer(tokenUrl="login")
approval_lock = Lock()

def secret() -> str:
    if len(settings.secret_key) < 32:
        raise HTTPException(500, "Set SECRET_KEY (32+ characters) in .env")
    return settings.secret_key

@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    expected = {"employee": settings.employee_password, "admin": settings.admin_password}.get(form.username)
    if not expected or not hmac.compare_digest(form.password.encode(), expected.encode()):
        raise HTTPException(401, "Wrong username or password")
    token = jwt.encode({"sub": form.username, "exp": int(time.time()) + 3600}, secret(), algorithm="HS256")
    return {"access_token": token, "token_type": "bearer"}

def current_user(token: str = Depends(oauth)) -> str:
    try:
        return jwt.decode(token, secret(), algorithms=["HS256"])["sub"]
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")

class Question(BaseModel):
    question: str = Field(min_length=3, max_length=1000)

class Reply(BaseModel):
    status: str
    answer: str
    thread_id: str

def reply(result: dict, thread_id: str) -> Reply:
    if "__interrupt__" in result:
        return Reply(status="pending_approval", answer="Waiting for admin approval.", thread_id=thread_id)
    return Reply(status="done", answer=redact(result["answer"]), thread_id=thread_id)

@app.post("/ask", response_model=Reply)
def ask_question(body: Question, user: str = Depends(current_user)):
    if blocked(body.question):
        raise HTTPException(400, "Request blocked by safety rules")
    question, thread_id, start = redact(body.question), str(uuid.uuid4()), time.perf_counter()
    with Session() as db:
        past = db.query(Message).filter_by(user=user).order_by(Message.id.desc()).limit(6).all()
        history = "\n".join(m.text for m in reversed(past))
        db.add(Message(user=user, text=question)); db.commit()
    result = graph.invoke({"user": user, "question": question, "history": history},
                          {"configurable": {"thread_id": thread_id}})
    logging.info("thread=%s route=%s ms=%.0f", thread_id, result.get("route"), (time.perf_counter() - start) * 1000)
    if "__interrupt__" in result:
        with Session() as db:
            db.add(Approval(thread_id=thread_id, user=user)); db.commit()
    return reply(result, thread_id)

@app.post("/approvals/{thread_id}", response_model=Reply)
def approve(thread_id: str, approved: bool, user: str = Depends(current_user)):
    if user != "admin":
        raise HTTPException(403, "Admin only")
    config = {"configurable": {"thread_id": thread_id}}
    with approval_lock:
        if not graph.get_state(config).interrupts:
            raise HTTPException(404, "Nothing to approve")
        result = reply(graph.invoke(Command(resume=approved), config), thread_id)
        with Session() as db:
            if row := db.get(Approval, thread_id):
                row.status = "approved" if approved else "rejected"; db.commit()
        return result

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")

@app.get("/dashboard")
def dashboard(user: str = Depends(current_user)):
    """Admins see everything; employees see only their own records."""
    with Session() as db:
        def mine(model):
            query = db.query(model)
            return query if user == "admin" else query.filter(model.user == user)
        return {"questions": mine(Message).count(),
                "tickets": [{"id": t.id, "user": t.user, "title": t.title, "status": t.status}
                            for t in mine(Ticket).order_by(Ticket.id.desc()).limit(50)],
                "approvals": [{"thread_id": a.thread_id, "user": a.user, "status": a.status}
                              for a in mine(Approval).limit(100)]}
