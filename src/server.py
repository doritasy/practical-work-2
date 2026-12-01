"""HTTP server with API for compression tasks."""

import os
import subprocess
import sys
from typing import Any, Optional

import uvicorn
from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse

from src import constants as const
from src import storage
from src.db import init_db

TEST_MODE = os.environ.get("TEST_MODE", "0") == "1"

init_db()

app = FastAPI()


def validate_headers(
    content_type: Optional[str] = Header(None),
    accept: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
    method: str = "GET",
) -> Optional[JSONResponse]:
    """Validate required headers."""
    if method in (const.METHOD_POST, const.METHOD_PUT, const.METHOD_PATCH):
        if content_type != const.VALUE_JSON:
            return JSONResponse(
                status_code=const.HTTP_UNSUPPORTED_MEDIA_TYPE,
                content={"error": "Unsupported Media Type"},
            )
    if accept != const.VALUE_JSON:
        return JSONResponse(
            status_code=const.HTTP_NOT_ACCEPTABLE,
            content={"error": "Not Acceptable"},
        )
    if accept_language != const.VALUE_LANGUAGE_RU:
        return JSONResponse(
            status_code=const.HTTP_NOT_ACCEPTABLE,
            content={"error": "Not Acceptable"},
        )
    return None


@app.post("/api/individual-save/{uid}")
async def individual_save(
    uid: int,
    request: Request,
    content_type: Optional[str] = Header(None),
    accept: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
) -> Any:
    """Save individual."""
    err = validate_headers(content_type, accept, accept_language, "POST")
    if err:
        return err
    body = await request.json()
    return storage.add_individual(uid, body)


@app.delete("/api/individual-discard/{uid}")
def individual_discard(
    uid: int,
    accept: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
) -> Any:
    """Discard individual."""
    err = validate_headers(None, accept, accept_language, "DELETE")
    if err:
        return err
    success = storage.pop_individual(uid)
    return {"success": success}


@app.post("/api/individual-fetch")
async def individual_fetch(
    request: Request,
    content_type: Optional[str] = Header(None),
    accept: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
) -> Any:
    """Fetch individuals."""
    err = validate_headers(content_type, accept, accept_language, "POST")
    if err:
        return err
    return storage.get_individuals()


@app.post("/api/message-save/{uid}")
async def message_save(
    uid: int,
    request: Request,
    content_type: Optional[str] = Header(None),
    accept: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
) -> Any:
    """Save message."""
    err = validate_headers(content_type, accept, accept_language, "POST")
    if err:
        return err
    body = await request.json()
    data = storage.add_message(uid, body)
    if not TEST_MODE:
        _run_cli(data)
    return data


@app.delete("/api/message-discard/{uid}")
def message_discard(
    uid: int,
    accept: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
) -> Any:
    """Discard message."""
    err = validate_headers(None, accept, accept_language, "DELETE")
    if err:
        return err
    success = storage.pop_message(uid)
    return {"success": success}


@app.post("/api/message-fetch/{individual_id}")
async def message_fetch(
    individual_id: int,
    request: Request,
    content_type: Optional[str] = Header(None),
    accept: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
) -> Any:
    """Fetch messages."""
    err = validate_headers(content_type, accept, accept_language, "POST")
    if err:
        return err
    return storage.get_messages(individual_id)


@app.post("/api/reply-fetch/{message_id}")
async def reply_fetch(
    message_id: int,
    request: Request,
    content_type: Optional[str] = Header(None),
    accept: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
) -> Any:
    """Fetch replies."""
    err = validate_headers(content_type, accept, accept_language, "POST")
    if err:
        return err
    return storage.get_replies(message_id)


@app.post("/api/report-fetch")
async def report_fetch(
    request: Request,
    content_type: Optional[str] = Header(None),
    accept: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
) -> Any:
    """Fetch report."""
    err = validate_headers(content_type, accept, accept_language, "POST")
    if err:
        return err
    return storage.get_report()


def _run_cli(message: dict) -> None:
    """Run CLI compression via subprocess."""
    payload = message.get("parameter", "")
    uid = message.get("uid", 0)
    output = f"examples/output_{uid}.gz"
    try:
        subprocess.run(
            [sys.executable, "-m", "src.cli", payload, output],
            check=True,
            capture_output=True,
        )
    except subprocess.CalledProcessError:
        pass


def run_server(port: int = const.DEFAULT_PORT) -> None:
    """Start the HTTP server."""
    uvicorn.run(app, host="0.0.0.0", port=port)


if __name__ == "__main__":
    run_server()
