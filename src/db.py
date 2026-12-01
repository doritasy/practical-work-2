"""SQLite storage for individuals, messages and replies."""

import os
import time
from typing import Any

from pony.orm import Database, PrimaryKey, Required, Optional, db_session

db = Database()
REPORT_WINDOW_MINUTES = 9


class Individual(db.Entity):
    """Individual entity."""

    uid = PrimaryKey(int)
    datetime = Required(int)
    locale = Optional(str)


class Message(db.Entity):
    """Message entity."""

    uid = PrimaryKey(int)
    datetime = Required(int)
    parameter = Optional(str)
    session = Required(int)


class Reply(db.Entity):
    """Reply entity."""

    uid = PrimaryKey(int)
    datetime = Required(int)
    response = Optional(str)
    status = Optional(str)
    error = Optional(str)
    prompt = Required(int)
    cache_hit = Required(int)
    duration = Required(int)


def init_db() -> None:
    """Initialize the database."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, "database.sqlite")
    print(f"Creating database at: {db_path}")
    db.bind(provider="sqlite", filename=db_path, create_db=True)
    db.generate_mapping(create_tables=True)


@db_session
def add_individual(uid: int, data: dict[str, Any]) -> dict[str, Any]:
    """Add an individual record."""
    existing = Individual.get(uid=uid)
    if existing:
        return {"uid": existing.uid, "datetime": existing.datetime}
    obj = Individual(
        uid=uid,
        datetime=data.get("datetime", int(time.time())),
        locale=data.get("locale", "")
    )
    return {"uid": obj.uid, "datetime": obj.datetime}


@db_session
def pop_individual(uid: int) -> bool:
    """Remove an individual by uid."""
    obj = Individual.get(uid=uid)
    if obj:
        obj.delete()
        return True
    return False


@db_session
def get_individuals() -> list[dict[str, Any]]:
    """Return all individuals."""
    return [
        {"uid": i.uid, "datetime": i.datetime}
        for i in Individual.select()
    ]


@db_session
def add_message(uid: int, data: dict[str, Any]) -> dict[str, Any]:
    """Add a message record."""
    existing = Message.get(uid=uid)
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
    return {
        "uid": obj.uid,
        "datetime": obj.datetime,
        "parameter": obj.parameter,
    }


@db_session
def pop_message(uid: int) -> bool:
    """Remove a message by uid."""
    obj = Message.get(uid=uid)
    if obj:
        obj.delete()
        return True
    return False


@db_session
def get_messages(individual_id: int) -> list[dict[str, Any]]:
    """Get messages belonging to an individual."""
    return [
        {
            "uid": i.uid,
            "datetime": i.datetime,
            "parameter": i.parameter,
            "session": i.session,
        }
        for i in Message.select(lambda x: x.session == individual_id)
    ]


@db_session
def add_reply(uid: int, data: dict[str, Any]) -> dict[str, Any]:
    """Add a reply record."""
    existing = Reply.get(uid=uid)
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
    return {"uid": obj.uid, "status": obj.status}


@db_session
def get_replies(message_id: int) -> list[dict[str, Any]]:
    """Get replies for a message."""
    return [
        {
            "uid": r.uid,
            "datetime": r.datetime,
            "response": r.response,
            "status": r.status,
            "error": r.error,
            "prompt": r.prompt,
        }
        for r in Reply.select(lambda x: x.prompt == message_id)
    ]


@db_session
def get_report() -> list[dict[str, Any]]:
    """Get report of recent individuals (Formula 14)."""
    now = int(time.time())
    threshold = now - REPORT_WINDOW_MINUTES * 60
    result = []
    for indiv in Individual.select(lambda i: i.datetime >= threshold):
        result.append({"payload": indiv.locale or ""})
    return result
