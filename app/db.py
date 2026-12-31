import time
from sqlalchemy import create_engine, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from app.config import settings

class Base(DeclarativeBase): pass

class Ticket(Base):
    __tablename__ = "tickets"
    id: Mapped[int] = mapped_column(primary_key=True)
    user: Mapped[str] = mapped_column(String(50), index=True)
    title: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="open")

class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    user: Mapped[str] = mapped_column(String(50), index=True)
    text: Mapped[str] = mapped_column(Text)

engine = create_engine(settings.database_url)
Session = sessionmaker(engine)
Base.metadata.create_all(engine)

class Approval(Base):
    __tablename__ = "approvals"
    thread_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    user: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(20), default="pending")

Base.metadata.create_all(engine)

class Audit(Base):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    actor: Mapped[str] = mapped_column(String(50))
    action: Mapped[str] = mapped_column(String(200))
    created: Mapped[float] = mapped_column(default=time.time)

class Usage(Base):
    __tablename__ = "usage"
    id: Mapped[int] = mapped_column(primary_key=True)
    ms: Mapped[float]
    tokens: Mapped[int]
    failures: Mapped[int]

Base.metadata.create_all(engine)

def audit(actor: str, action: str):
    with Session() as db:
        db.add(Audit(actor=actor[:50], action=action[:200])); db.commit()
