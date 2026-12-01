"""SQLite storage for individuals, messages and replies."""

import os
import time
from typing import Any

from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

REPORT_WINDOW_MINUTES = 9
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database.sqlite")

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(bind=engine)


class Individual(Base):
    """Individual entity."""

    __tablename__ = "individuals"
    uid = Column(Integer, primary_key=True, index=True)
    datetime = Column(Integer, nullable=False)
    locale = Column(String, nullable=True)


class Message(Base):
    """Message entity."""

    __tablename__ = "messages"
    uid = Column(Integer, primary_key=True, index=True)
    datetime = Column(Integer, nullable=False)
    parameter = Column(String, nullable=True)
    session = Column(Integer, nullable=False)


class Reply(Base):
    """Reply entity."""

    __tablename__ = "replies"
    uid = Column(Integer, primary_key=True, index=True)
    datetime = Column(Integer, nullable=False)
    response = Column(String, nullable=True)
    status = Column(String, nullable=True)
    error = Column(String, nullable=True)
    prompt = Column(Integer, nullable=False)
    cache_hit = Column(Integer, nullable=False)
    duration = Column(Integer, nullable=False)


def init_db() -> None:
    """Initialize the database."""
    print(f"Creating database at: {DB_PATH}")
    Base.metadata.create_all(engine)


def add_individual(uid: int, data: dict[str, Any]) -> dict[str, Any]:
    """Add an individual record."""
    with SessionLocal() as db:
        existing = db.query(Individual).filter(Individual.uid == uid).first()
        if existing:
            return {"uid": existing.uid, "datetime": existing.datetime}
        obj = Individual(
            uid=uid,
            datetime=data.get("datetime", int(time.time())),
            locale=data.get("locale", "")
        )
        db.add(obj)
        db.commit()
        return {"uid": obj.uid, "datetime": obj.datetime}


def pop_individual(uid: int) -> bool:
    """Remove an individual by uid."""
    with SessionLocal() as db:
        obj = db.query(Individual).filter(Individual.uid == uid).first()
        if obj:
            db.delete(obj)
            db.commit()
            return True
        return False


def get_individuals() -> list[dict[str, Any]]:
    """Return all individuals."""
    with SessionLocal() as db:
        items = db.query(Individual).all()
        return [
            {"uid": i.uid, "datetime": i.datetime}
            for i in items
        ]


def add_message(uid: int, data: dict[str, Any]) -> dict[str, Any]:
    """Add a message record."""
    with SessionLocal() as db:
        existing = db.query(Message).filter(Message.uid == uid).first()
        if existing:
            return {
                "uid": existing.uid,
                "datetime": existing.datetime,
                "parameter": existing.parameter,
            }
        obj = Message(
            uid=uid,
            datetime=data.get("datetime", int(time.time())),
            parameter=data.get("parameter", ""),
            session=data.get("session", 0),
        )
        db.add(obj)
        db.commit()
        return {
            "uid": obj.uid,
            "datetime": obj.datetime,
            "parameter": obj.parameter,
        }


def pop_message(uid: int) -> bool:
    """Remove a message by uid."""
    with SessionLocal() as db:
        obj = db.query(Message).filter(Message.uid == uid).first()
        if obj:
            db.delete(obj)
            db.commit()
            return True
        return False


def get_messages(individual_id: int) -> list[dict[str, Any]]:
    """Get messages belonging to an individual."""
    with SessionLocal() as db:
        items = db.query(Message).filter(
            Message.session == individual_id
        ).all()
        return [
            {
                "uid": i.uid,
                "datetime": i.datetime,
                "parameter": i.parameter,
                "session": i.session,
            }
            for i in items
        ]


def add_reply(uid: int, data: dict[str, Any]) -> dict[str, Any]:
    """Add a reply record."""
    with SessionLocal() as db:
        existing = db.query(Reply).filter(Reply.uid == uid).first()
        if existing:
            return {"uid": existing.uid, "status": existing.status}
        obj = Reply(
            uid=uid,
            datetime=data.get("datetime", int(time.time())),
            response=data.get("response", ""),
            status=data.get("status", ""),
            error=data.get("error", ""),
            prompt=data.get("prompt", 0),
            cache_hit=data.get("cache_hit", 0),
            duration=data.get("duration", 0),
        )
        db.add(obj)
        db.commit()
        return {"uid": obj.uid, "status": obj.status}


def get_replies(message_id: int) -> list[dict[str, Any]]:
    """Get replies for a message."""
    with SessionLocal() as db:
        items = db.query(Reply).filter(Reply.prompt == message_id).all()
        return [
            {
                "uid": r.uid,
                "datetime": r.datetime,
                "response": r.response,
                "status": r.status,
                "error": r.error,
                "prompt": r.prompt,
            }
            for r in items
        ]


def get_report() -> list[dict[str, Any]]:
    """Get report of recent individuals (Formula 14)."""
    now = int(time.time())
    threshold = now - REPORT_WINDOW_MINUTES * 60
    with SessionLocal() as db:
        items = db.query(Individual).filter(
            Individual.datetime >= threshold
        ).all()
        return [{"payload": i.locale or ""} for i in items]
